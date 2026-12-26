#!/usr/bin/env python3
"""Build a compact, data-grounded performance brief for the drafting loop.

Reads (never writes) the metrics directory:
  snapshots.csv       fixed-age reads (public schema) or snapshots-72h.csv
  idea-ledger.csv     idea scores vs the frozen baseline
  followers.csv       optional dated follower snapshots
  baseline-frozen.md  optional frozen medians (never recomputed)

Optional: a saved Buffer sent snapshot (JSON) for post text and openings.

Writes: <metrics>/performance-brief.md (default) or --out PATH.
No network, no Buffer calls.

Paths default to CONTENT_CREATOR_ROOT (or the repo root) / baseline.
Override with --metrics or CONTENT_CREATOR_METRICS.

Usage:
  python3 tools/performance_brief.py
  python3 tools/performance_brief.py --metrics ./baseline --buffer-json ./metrics/buffer-sent.json
"""
import argparse, csv, datetime as dt, json, os, re, statistics as st

ROOT = os.environ.get("CONTENT_CREATOR_ROOT") or os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_METRICS = os.environ.get("CONTENT_CREATOR_METRICS") or os.path.join(ROOT, "baseline")
FROZEN_IMPR = float(os.environ.get("FROZEN_IMPRESSIONS", "2327"))
FROZEN_RC = float(os.environ.get("FROZEN_RC", "16"))
TARGET = int(os.environ.get("FOLLOWER_GOAL", "25000"))
TARGET_DATE = dt.date.fromisoformat(os.environ.get("FOLLOWER_GOAL_DATE", "2027-03-31"))


def num(x):
    try:
        return float(str(x).replace(",", ""))
    except Exception:
        return None


def fmt(x):
    if x is None:
        return "n/a"
    return "{:,}".format(int(round(x)))


def load_csv(path):
    if not path or not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def snapshots_path(metrics):
    for name in ("snapshots-72h.csv", "snapshots.csv"):
        path = os.path.join(metrics, name)
        if os.path.exists(path):
            return path
    return os.path.join(metrics, "snapshots.csv")


def row_channel(row):
    return (row.get("channel") or "linkedin").strip().lower()


def row_sent(row):
    return row.get("sent_time_pt") or row.get("sent_at") or ""


def row_id(row):
    return row.get("post_url") or row.get("post_id") or ""


def row_age(row):
    return row.get("age_at_metrics_hours") or row.get("age_hours") or "n/a"


def load_buffer(path):
    """Return {post_id: {channel, sent, text, metrics}} from a saved Buffer snapshot, any nesting."""
    if not path or not os.path.exists(path):
        return {}
    raw = open(path, encoding="utf-8", errors="ignore").read()
    objs = []
    try:
        objs.append(json.loads(raw))
    except Exception:
        dec = json.JSONDecoder()
        for m in re.finditer(r"[\[{]", raw):
            try:
                o, _ = dec.raw_decode(raw[m.start():])
                objs.append(o)
                break
            except Exception:
                continue
    posts = {}

    def walk(o):
        if isinstance(o, str):
            i = o.find('{"ed')
            if i < 0:
                i = o.find("{")
            if i >= 0 and '"sentAt"' in o:
                try:
                    walk(dec_safe(o[i:]))
                except Exception:
                    pass
            return
        if isinstance(o, dict):
            if o.get("id") and "sentAt" in o and "text" in o:
                ch = {"twitter": "x"}.get(o.get("channelService"), o.get("channelService"))
                mets = {x.get("type"): x.get("value") for x in (o.get("metrics") or []) if isinstance(x, dict)}
                posts[o["id"]] = {"channel": ch, "sent": o.get("sentAt"), "text": o.get("text") or "", "metrics": mets}
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(objs)
    return posts


def dec_safe(s):
    try:
        return json.loads(s)
    except Exception:
        return json.JSONDecoder().raw_decode(s)[0]


def opening(text, n=90):
    t = " ".join((text or "").split())
    return (t[:n] + "...") if len(t) > n else t


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--metrics", default=DEFAULT_METRICS)
    ap.add_argument("--buffer-json", default=None, help="optional saved Buffer sent snapshot for post text")
    ap.add_argument("--out", default=None)
    ap.add_argument("--recent", type=int, default=12, help="recent LinkedIn posts to tabulate")
    a = ap.parse_args()
    if not a.buffer_json:
        snap = os.path.join(a.metrics, "buffer-sent-latest.json")
        a.buffer_json = snap if os.path.exists(snap) else None
    out = a.out or os.path.join(a.metrics, "performance-brief.md")
    now = dt.datetime.now()

    snaps = load_csv(snapshots_path(a.metrics))
    ledger = load_csv(os.path.join(a.metrics, "idea-ledger.csv"))
    followers = load_csv(os.path.join(a.metrics, "followers.csv"))
    posts = load_buffer(a.buffer_json)

    L = []
    L.append("# Performance brief (auto-generated %s by tools/performance_brief.py)" % now.strftime("%Y-%m-%d %H:%M"))
    L.append("")
    L.append("Evidence for drafting only. Patterns below are hypotheses from small samples, not rules. "
             "Firm rules (facts, privacy, voice, exact-approval gates) always win over anything here.")
    L.append("")

    li = [r for r in snaps if row_channel(r) in ("linkedin", "") and num(r.get("impressions")) is not None]
    if any(r.get("band") for r in li):
        scored = [r for r in li if (r.get("band") or "") in ("72h", "7d", "")]
        if scored:
            li = scored
    li.sort(key=row_sent)
    last10 = li[-10:]
    L.append("## LinkedIn (fixed-age reads; frozen baseline %s impressions / %s RC)" % (fmt(FROZEN_IMPR), fmt(FROZEN_RC)))
    if last10:
        mi = st.median(num(r["impressions"]) for r in last10)
        rc_vals = [num(r.get("rc")) for r in last10 if num(r.get("rc")) is not None]
        mrc = st.median(rc_vals) if rc_vals else None
        L.append("- Rolling last-%d recorded reads (%s to %s): median %s impressions (%+.1f%% vs frozen)%s." % (
            len(last10), row_sent(last10[0])[:10], row_sent(last10[-1])[:10], fmt(mi),
            (mi / FROZEN_IMPR - 1) * 100,
            (", median RC %s (%+.1f%% vs frozen)" % (fmt(mrc), (mrc / FROZEN_RC - 1) * 100)) if mrc is not None else ""))
        if mrc is not None and mrc < 0.7 * FROZEN_RC:
            L.append("- RC slide flag: rolling RC median is more than 30%% below the frozen %s." % fmt(FROZEN_RC))
    elif not snaps:
        L.append("- No snapshot rows yet. Freeze a baseline and start Routine 19 before using this brief for ranking.")
    L.append("")
    L.append("| Sent | Post | Impr | x frozen | RC | Read age | Opening |")
    L.append("|---|---|---:|---:|---:|---:|---|")
    for r in li[-a.recent:]:
        imp = num(r["impressions"])
        pid = row_id(r)
        op = opening(posts.get(r.get("post_id"), {}).get("text", "")) if posts else ""
        L.append("| %s | %s | %s | %.2fx | %s | %sh | %s |" % (
            row_sent(r).replace(" PT", "")[:19], pid, fmt(imp), imp / FROZEN_IMPR, r.get("rc") or "n/a",
            row_age(r), op.replace("|", "/")))
    L.append("")

    ranked = sorted(li[-a.recent:], key=lambda r: num(r["impressions"]), reverse=True)
    if ranked:
        L.append("Top recent LinkedIn reads: " + "; ".join("%s %s (%.2fx, RC %s)" % (row_sent(r)[:10], row_id(r), num(r["impressions"]) / FROZEN_IMPR, r.get("rc") or "n/a") for r in ranked[:3]))
        L.append("Bottom recent LinkedIn reads: " + "; ".join("%s %s (%.2fx, RC %s)" % (row_sent(r)[:10], row_id(r), num(r["impressions"]) / FROZEN_IMPR, r.get("rc") or "n/a") for r in ranked[-3:]))
        L.append("")

    L.append("## Cross-channel (fixed-age reads; Threads = views)")
    for ch in ("x", "threads", "substack"):
        rs = [r for r in snaps if row_channel(r) == ch and num(r.get("impressions")) is not None]
        rs.sort(key=row_sent)
        if not rs:
            continue
        med = st.median(num(r["impressions"]) for r in rs[-10:])
        top = sorted(rs, key=lambda r: num(r["impressions"]), reverse=True)[:2]
        L.append("- %s: %d recorded reads; median of last %d = %s. Top: %s. Recent: %s" % (
            ch, len(rs), min(10, len(rs)), fmt(med),
            "; ".join("%s %s" % (row_sent(r)[:10], fmt(num(r["impressions"]))) for r in top),
            "; ".join("%s %s" % (row_sent(r)[5:10], fmt(num(r["impressions"]))) for r in rs[-6:])))
    L.append("")

    lf = [r for r in followers if (r.get("platform") or "linkedin").strip().lower() == "linkedin" and num(r.get("followers")) is not None]
    if lf:
        def day(r):
            stamp = r.get("captured_at_pt") or r.get("captured_at") or r.get("date") or ""
            return dt.date.fromisoformat(stamp[:10])
        last = lf[-1]
        base = None
        for r in reversed(lf[:-1]):
            if (day(last) - day(r)).days >= 7:
                base = r
                break
        stamp = last.get("captured_at_pt") or last.get("captured_at") or last.get("date")
        L.append("## Followers (latest LinkedIn row %s = %s)" % (stamp, fmt(num(last["followers"]))))
        if base:
            d = (day(last) - day(base)).days
            pace = (num(last["followers"]) - num(base["followers"])) / d
            left = (TARGET_DATE - day(last)).days
            need = (TARGET - num(last["followers"])) / left if left > 0 else None
            L.append("- Pace: %s to %s = %+.0f over %d days = %.1f/day. Needed for %s by %s: %.1f/day." % (
                (base.get("captured_at_pt") or base.get("captured_at") or base.get("date") or "")[:10],
                fmt(num(base["followers"])),
                (last.get("captured_at_pt") or last.get("captured_at") or last.get("date") or "")[:10],
                fmt(num(last["followers"])),
                num(last["followers"]) - num(base["followers"]), d, pace, fmt(TARGET), TARGET_DATE.isoformat(), need or 0))
        L.append("- Follower counts are net and lag posts; never attribute follows to one post without native data.")
        L.append("")

    L.append("## Idea ledger (idea-ledger.csv)")
    recent_ideas = ledger[-12:]
    for r in recent_ideas:
        L.append("- %s %s: %s | %s" % (r.get("idea_id", ""), r.get("dates", ""), (r.get("status") or "")[:70], (r.get("idea") or "")[:110]))
    proven = [r.get("idea_id") for r in ledger if (r.get("status") or "").lower().startswith("proven")]
    L.append("- Proven ideas (recycle only after 30+ days rest, winning hook kept): " + (", ".join(x for x in proven if x) or "none"))
    L.append("")

    text = "\n".join(L) + "\n"
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    open(out, "w").write(text)
    print(out)


if __name__ == "__main__":
    main()
