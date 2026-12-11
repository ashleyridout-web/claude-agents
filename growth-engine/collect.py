"""Growth Engine data collector.

Gathers the raw signals the weekly /growth-engine run turns into ideas:
  - your recent YouTube uploads: views, likes, comment counts and comments
  - newest comments on your all-time top videos (evergreen pain points)
  - subscriber count
  - outlier videos on similar channels (views well above that channel's norm)
  - notes files added or changed since the last run (calls, testimonials, replies)

Usage (from this folder):
    python collect.py              weekly collection -> data/YYYY-MM-DD/collected.json
    python collect.py --scan-top   one-off: find your 12 most viewed videos for config.json

No logins or API keys. Uses yt-dlp, which reads public YouTube pages.
"""
import concurrent.futures as cf
import datetime as dt
import io
import json
import os
import statistics
import sys

import yt_dlp

HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.environ.get("NOTES_DIR", os.path.dirname(HERE))  # folder holding call notes, testimonials, replies
CONFIG = os.path.join(HERE, "config.json")
STATE = os.path.join(HERE, "state.json")


def load(path, default):
    try:
        return json.load(io.open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save(path, data):
    io.open(path, "w", encoding="utf-8", newline="\n").write(json.dumps(data, indent=2, ensure_ascii=False))


BOT_BLOCKS = [0]


class _Log:
    """Quiet logger that counts YouTube's 'confirm you're not a bot' refusals."""
    def debug(self, msg): pass
    def info(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg):
        if "not a bot" in msg:
            BOT_BLOCKS[0] += 1


def ydl(extra=None):
    # Gentle pacing: YouTube starts refusing after a few hundred rapid requests.
    opts = {"quiet": True, "no_warnings": True, "skip_download": True, "ignoreerrors": True, "logger": _Log(),
            "sleep_interval_requests": 1, "sleep_interval": 2, "max_sleep_interval": 5}
    opts.update(extra or {})
    return yt_dlp.YoutubeDL(opts)


def list_uploads(channel_url, n):
    """Newest n uploads (ids + titles) and the channel's subscriber count."""
    with ydl({"extract_flat": True, "playlistend": n}) as y:
        info = y.extract_info(channel_url.rstrip("/") + "/videos", download=False) or {}
    entries = [e for e in (info.get("entries") or []) if e and e.get("id")]
    return info.get("channel_follower_count"), [{"id": e["id"], "title": e.get("title")} for e in entries[:n]]


def video(vid, comments=0, newest=False):
    extra = {}
    if comments:
        extra = {"getcomments": True, "extractor_args": {"youtube": {
            "max_comments": ["%d" % comments, "all", "10", "0"],
            "comment_sort": ["new" if newest else "top"]}}}
    with ydl(extra) as y:
        d = y.extract_info("https://www.youtube.com/watch?v=" + vid, download=False) or {}
    out = {"id": vid, "title": d.get("title"), "views": d.get("view_count"), "likes": d.get("like_count"),
           "comment_count": d.get("comment_count"), "upload_date": d.get("upload_date"),
           "duration_s": d.get("duration"), "url": "https://youtu.be/" + vid}
    if comments:
        out["comments"] = [{"cid": c.get("id"), "text": (c.get("text") or "").strip(), "likes": c.get("like_count") or 0,
                            "is_reply": c.get("parent") not in (None, "root"),
                            "by_channel": bool(c.get("author_is_uploader")), "when": c.get("timestamp")}
                           for c in (d.get("comments") or [])]
    return out


def days_since(yyyymmdd):
    try:
        return (dt.date.today() - dt.datetime.strptime(yyyymmdd, "%Y%m%d").date()).days
    except (TypeError, ValueError):
        return None


def scan_top(cfg):
    print("Scanning every upload once to find your most viewed videos (this takes a while)...")
    _, ups = list_uploads(cfg["own_channel"], 1000)
    with cf.ThreadPoolExecutor(6) as ex:
        vids = list(ex.map(lambda u: video(u["id"]), ups))
    vids = sorted([v for v in vids if v.get("views")], key=lambda v: v["views"], reverse=True)[:12]
    cfg["evergreen_videos"] = [{"id": v["id"], "title": v["title"], "views": v["views"]} for v in vids]
    save(CONFIG, cfg)
    for v in vids:
        print("%9s  %s" % (v["views"], v["title"]))


def notes_changes(cfg, since_ts):
    found = []
    for folder in cfg["notes_folders_to_watch"]:
        root = os.path.join(NOTES, folder)
        if not os.path.isdir(root):
            continue
        for dp, _, files in os.walk(root):
            for f in files:
                if not f.lower().endswith((".md", ".txt")):
                    continue
                p = os.path.join(dp, f)
                m = os.path.getmtime(p)
                if m > since_ts:
                    found.append({"path": os.path.relpath(p, NOTES).replace("\\", "/"),
                                  "modified": dt.datetime.fromtimestamp(m).isoformat(timespec="minutes")})
    return sorted(found, key=lambda x: x["modified"], reverse=True)


def main():
    cfg = load(CONFIG, None)
    if cfg is None:
        sys.exit("config.json missing or unreadable")
    if "--scan-top" in sys.argv:
        return scan_top(cfg)

    state = load(STATE, {"last_run": None, "seen_comments": []})
    seen = set(state.get("seen_comments", []))
    since_ts = (dt.datetime.fromisoformat(state["last_run"]).timestamp() if state.get("last_run")
                else (dt.datetime.now() - dt.timedelta(days=30)).timestamp())  # first run: last 30 days
    today = dt.date.today().isoformat()
    out = {"collected_at": dt.datetime.now().isoformat(timespec="minutes"),
           "previous_run": state.get("last_run"), "errors": []}

    # 1. Own channel: recent uploads with top comments
    subs, ups = list_uploads(cfg["own_channel"], cfg["recent_uploads_to_check"])
    out["subscribers"] = subs
    with cf.ThreadPoolExecutor(2) as ex:
        recent = list(ex.map(lambda u: video(u["id"], cfg["comments_per_video"]), ups))
    for v in recent:
        v["age_days"] = days_since(v.get("upload_date"))
    out["recent_uploads"] = recent

    # 2. Evergreen top videos: newest comments
    ever = cfg.get("evergreen_videos") or []
    with cf.ThreadPoolExecutor(2) as ex:
        out["evergreen"] = list(ex.map(lambda e: video(e["id"], cfg["comments_per_video"], newest=True), ever))
    if not ever:
        out["errors"].append("No evergreen videos yet: run 'python collect.py --scan-top' once.")

    # Mark which comments are new since last run
    new_count = 0
    for group in (out["recent_uploads"], out["evergreen"]):
        for v in group:
            for c in v.get("comments", []):
                c["new"] = bool(c["cid"]) and c["cid"] not in seen
                new_count += c["new"]
                if c["cid"]:
                    seen.add(c["cid"])
    out["new_comment_count"] = new_count

    # 3. Competitor outliers
    def channel_outliers(url):
        try:
            followers, cups = list_uploads(url, cfg["competitor_uploads_to_check"])
            vids = [video(u["id"]) for u in cups]
            views = [v["views"] for v in vids if v.get("views")]
            med = statistics.median(views) if views else 0
            rows = []
            for v in vids:
                if v.get("views") and med:
                    v["ratio_to_median"] = round(v["views"] / med, 1)
                    v["age_days"] = days_since(v.get("upload_date"))
                    if v["ratio_to_median"] >= cfg["outlier_ratio"]:
                        rows.append(v)
            return {"channel": url, "followers": followers, "median_views": med, "outliers": rows}
        except Exception as e:  # keep going if one channel fails
            return {"channel": url, "error": str(e)[:200]}

    with cf.ThreadPoolExecutor(2) as ex:
        out["competitors"] = list(ex.map(channel_outliers, cfg["competitor_channels"]))

    if BOT_BLOCKS[0]:
        out["errors"].append("YouTube refused %d requests as possible bot traffic; some videos have no data this week. It usually clears within a day." % BOT_BLOCKS[0])

    # 4. Notes changed since last run
    out["notes_changes"] = notes_changes(cfg, since_ts)

    folder = os.path.join(HERE, "data", today)
    os.makedirs(folder, exist_ok=True)
    save(os.path.join(folder, "collected.json"), out)
    state["last_run"] = dt.datetime.now().isoformat(timespec="seconds")
    state["seen_comments"] = sorted(seen)[-20000:]
    save(STATE, state)
    print("Saved data/%s/collected.json | subscribers %s | new comments %d | outliers %d | notes changes %d" % (
        today, subs, new_count, sum(len(c.get("outliers", [])) for c in out["competitors"]), len(out["notes_changes"])))


if __name__ == "__main__":
    main()
