#!/usr/bin/env python3
"""Codex draft-and-review loop for a Head of Social operating system.

Moves the heavy drafting, revision and repurpose reading to the OpenAI Codex CLI.
The coordinating agent still does all connector I/O (Buffer, X, LinkedIn, Reddit),
the overlap-pool export, delivery to the operator, and every approval or scheduling
step. Nothing here touches Buffer or posts.

Goal-first guardrail: hitting growth and content goals is priority #1 over saving
token usage. If Codex errors, hits quota, or regresses quality, the coordinator
falls back to direct drafting.

Modes
  draft      (default) One Codex drafting call (workspace-write) writes the LinkedIn, Substack,
             Threads and X drafts. Then two SEPARATE fresh read-only Codex reviewer calls per
             channel (skeptical CDO + creator-editor), each in its own empty temp dir, blind to
             each other and never the drafting session. Failed channels go back to a Codex fix
             call, up to --max-rounds fix rounds. Operator follow-up edits: add feedback.md and rerun.
  repurpose  Weekly repurpose pass: one Codex call (workspace-write) reads the large raw Buffer
             snapshots, articles, transcripts, ledger and overlap pool saved in the packet, screens
             candidates, drops duplicates, and writes candidate drafts + a compact summary.
             Then run draft mode on the chosen candidate's packet for the review gate.

Packet directory (draft mode), files the coordinating agent prepares:
  brief.md          required: the ask, angle, the operator's own words, constraints, proposed slot
  sources*          source text/snippets with IDs (e.g. sources.txt, sources/)
  your-voice/       your-voice skill + profile + references (or your-voice*.md)
  recent-posts*     ~10 of the operator's real published posts for the voice-match pass
  overlap*          overlap pool / nearest neighbours (last 50 posts, Buffer sent+drafts)
  feedback.md       optional: the operator's latest edit request, verbatim
  current/          optional: latest saved channel drafts to revise (li.txt, substack.txt,
                    threads.json, x.json); or pass --from-current to start from them unchanged
  asset.txt, first-comment.txt, links.txt   optional manifest fields
  hook-library-summary.md   optional: copy of playbook/hook-library-summary.md

Outputs (inside the packet):
  codex-loop/run-<timestamp>/...          prompts, logs, per-round drafts, reviews
  codex-loop/latest-summary.md           short human summary (read this, not the logs)
  codex-loop/latest-summary.json         machine summary: status, versions, manifest hashes,
                                         both reviewers' verdicts, deterministic check results
  drafts/li-vN.txt, substack-vN.txt, threads-vN.json, x-vN.json, manifest-<ver>.json

Manifest + sha256 use the same format as build_and_review.py, so hashes are comparable.
PASS = both reviewers return verdict PASS with an empty fails list, the review echoes the
manifest sha256, and the deterministic checks pass. Exit code 0 only when every channel PASSes.

Examples
  python3 codex_draft_loop.py PACKET --dry-run
  python3 codex_draft_loop.py PACKET --max-rounds 3
  python3 tools/codex_draft_loop.py PACKET --from-current
  python3 tools/codex_draft_loop.py REPURPOSE_PACKET --mode repurpose

Environment:
  CODEX_BIN                 path to the codex CLI (default: codex on PATH)
  CODEX_MODEL               model name (default: gpt-6.2-sol)
  CONTENT_CREATOR_ROOT      repo or workspace root (default: parent of tools/)
  CONTENT_CREATOR_METRICS   metrics directory (default: <root>/baseline)
  OPERATOR_NAME             name used in drafting prompts (default: the operator)
  OPERATOR_NICHE            audience line (default: the operator's niche)
"""
import argparse, concurrent.futures as cf, time, datetime as dt, hashlib, json, os, re, shutil
import subprocess, sys, tempfile

CODEX_CANDIDATES = [os.environ.get("CODEX_BIN"), "codex"]
OPERATOR_NAME = os.environ.get("OPERATOR_NAME", "the operator")
OPERATOR_NICHE = os.environ.get("OPERATOR_NICHE", "the operator's niche")
ROOT = os.environ.get("CONTENT_CREATOR_ROOT") or os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
METRICS = os.environ.get("CONTENT_CREATOR_METRICS") or os.path.join(ROOT, "baseline")
MIN_CODEX = (0, 177, 4)  # supports gpt-6.2-sol on the ChatGPT account; 0.163.0 does not
CHANNELS = ["linkedin", "substack", "threads", "x"]
PREFIX = {"linkedin": "li", "substack": "substack", "threads": "threads", "x": "x"}
EXT = {"linkedin": "txt", "substack": "txt", "threads": "json", "x": "json"}
LI_END_1 = "\u267b\ufe0f Repost if this would help someone on your team."
LI_END_2 = "\u2795 Follow me for weekly AI-and-data lessons from first-hand experience."

CHAN_RULES = {
 "linkedin": "Channel: LinkedIn. Do NOT add generic repost/follow boilerplate lines (no '♻️ Repost...' or '➕ Follow me...' lines on regular posts). End cleanly on the takeaway.",
 "substack": "Channel: Substack note. Write it natively for Substack readers; do not just paste the LinkedIn text minus its ending. No repost/follow lines.",
 "threads": "Channel: Threads, posted as a reply chain. Each segment must be 500 characters or fewer and read sensibly in order. No repost/follow lines.",
 "x": "Channel: X, posted as a thread. Each post must be 280 characters or fewer (X counts any URL as 23 characters). The first post must work as a strong standalone post that delivers the stance itself, never a teaser such as '10 things I noticed...' with the substance only in later posts. No repost/follow lines.",
}
ROLES = {
 "cdo": "ROLE: Skeptical Chief Data Officer reviewer. Cover claims, source fidelity (does each line say no more than the sources support?), causality, metrics and survey framing, business judgment, privacy, and whether a credible CDO would repost or comment. Would any line embarrass a credible data leader?",
 "cre": "ROLE: Excellent creator-editor reviewer. Cover audience relevance for the stated niche, distinct contribution vs what they've already seen (including the operator's recent posts in the packet), hook in the first two lines (broad and strong enough to stop a scroll), scannability, voice (plain, warm, practical, first person, no AI tells), clarity, length, fit for the stated channel, and the engagement mechanism (why someone would save, repost, comment, or follow).",
}
REVIEW_SCHEMA = {
 "type": "object", "additionalProperties": False,
 "properties": {
  "verdict": {"type": "string", "enum": ["PASS", "FAIL"]},
  "takeaway": {"type": "string"},
  "fails": {"type": "array", "items": {"type": "string"}},
  "notes": {"type": "array", "items": {"type": "string"}},
  "manifest_sha256": {"type": "string"},
 },
 "required": ["verdict", "takeaway", "fails", "notes", "manifest_sha256"],
}
DRAFT_RULES = """You are drafting social posts for %s (audience: %s). Work only inside the packet directory.
- Read every packet input: brief.md, sources, your-voice material, recent-posts, overlap material, feedback.md (the operator's latest edit request, verbatim; apply it exactly), current/ if present, and hook-library-summary.md if present.
- Follow your-voice: plain, warm, practical, first person, contractions fine, no em dashes, no engagement bait, no closing recap, no forced triplets. Match the length, sentence shape and rough edges of the recent posts (voice-match pass).
- Facts: every claim must trace to the sources in the packet. Never invent experiences, habits, stories or numbers. No employer or former-employer names, private names or internal figures. If a line rests on an inference about the operator's experience, keep it and list it in the summary as "check: inferred".
- Overlap: do not repeat an angle already posted or drafted (see the overlap material); note the nearest neighbour in the summary.
- One takeaway per post. Readability grade 6 or lower where possible, ceiling 8.
- Hooks: pick from the hook library when it is in the packet. Name the pattern. Do not copy a past hook word for word unless the brief lists that idea as proven and rested 30+ days.
- Channel rules:
""" % (OPERATOR_NAME, OPERATOR_NICHE) + "\n".join("  * " + CHAN_RULES[c] for c in CHANNELS) + """
- Channel-native versions: write each channel for its own readers. LinkedIn gets its own above-the-fold opening (first two lines) and its own ending; X, Threads and Substack are not the LinkedIn text trimmed to length or split into a chain unchanged. Keep the operator's claims and wording where they carry the point; change framing, opening and close per channel.
- Performance brief: if performance-brief.md is in the packet inputs (live winners/losers from our own metrics), read it. Prefer openings, topics and structures that match recent winners and avoid patterns behind recent misses, unless brief.md or feedback.md says otherwise. In the summary, name in one line which brief evidence shaped the opening. Never copy a past hook word for word unless the brief lists that idea as proven and rested 30+ days.
- Breakout follow-up: if brief.md marks this post as a breakout (a LinkedIn read >=2x the frozen baseline, or an X post far above its channel median), also write drafts/breakout-followup.md: one proposed LinkedIn first comment or follow-up post and one Substack note angle that point readers to a deeper piece, using only material already in the packet. These are proposals only and go through the same review and approval gates.
- Write plain text for LinkedIn and Substack (.txt). Write Threads and X as a JSON array of segment strings (.json).
- Do not contact any service, do not schedule or post anything, do not edit files outside the packet."""


def sha256_text(s):
    return hashlib.sha256(s.encode()).hexdigest()


def find_codex(explicit=None):
    for c in ([explicit] if explicit else CODEX_CANDIDATES):
        p = shutil.which(c) if c else None
        if not p:
            continue
        try:
            v = subprocess.run([p, "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
        except Exception:
            continue
        m = re.search(r"(\d+)\.(\d+)\.(\d+)", v)
        return p, v, (tuple(int(x) for x in m.groups()) if m else (0, 0, 0))
    sys.exit("codex CLI not found")


PERF_BRIEF = os.path.join(METRICS, "performance-brief.md")
PERF_SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "performance_brief.py")


def ensure_performance_brief(packet, max_age_h=24):
    """Copy a fresh metrics/performance-brief.md into the packet (regenerate it if older than max_age_h).
    Never fails the loop: on any error the packet simply runs without the brief."""
    dst = os.path.join(packet, "performance-brief.md")
    try:
        stale = (not os.path.exists(PERF_BRIEF)) or (time.time() - os.path.getmtime(PERF_BRIEF) > max_age_h * 3600)
        if stale and os.path.exists(PERF_SCRIPT):
            subprocess.run([sys.executable, PERF_SCRIPT], capture_output=True, timeout=120)
        if os.path.exists(PERF_BRIEF):
            shutil.copy2(PERF_BRIEF, dst)
            return True
    except Exception as e:
        print("performance brief unavailable: %s" % e, file=sys.stderr)
    return os.path.exists(dst)


def packet_files(packet):
    out = []
    for root, dirs, files in os.walk(packet):
        dirs[:] = [d for d in dirs if d not in ("codex-loop", "drafts", "reviews", "__pycache__")]
        for f in files:
            out.append(os.path.relpath(os.path.join(root, f), packet))
    return sorted(out)


def input_report(packet):
    fs = packet_files(packet)
    def has(*prefixes):
        return any(os.path.basename(f).lower().startswith(p) or f.lower().startswith(p) for f in fs for p in prefixes)
    return fs, {
        "brief.md": os.path.exists(os.path.join(packet, "brief.md")),
        "sources": has("sources"),
        "your-voice": has("your-voice", "yv"),
        "recent-posts": has("recent-posts", "voice-match"),
        "overlap": has("overlap"),
        "feedback.md": os.path.exists(os.path.join(packet, "feedback.md")),
        "current/": os.path.isdir(os.path.join(packet, "current")),
    }


def run_codex(codex, args, cwd, log_path, timeout, dry):
    cmd = [codex, "exec", "--skip-git-repo-check"] + args
    if dry:
        print("DRY-RUN:", " ".join(cmd[:9]), "... (cwd=%s)" % cwd)
        return 0
    with open(log_path, "w") as log:
        try:
            r = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, timeout=timeout)
            return r.returncode
        except subprocess.TimeoutExpired:
            log.write("\nTIMEOUT after %ss\n" % timeout)
            return 124


def draft_name(ch, n):
    return "%s-v%d.%s" % (PREFIX[ch], n, EXT[ch])


def read_body(path, ch):
    if ch in ("threads", "x"):
        b = json.load(open(path))
        if not isinstance(b, list) or not all(isinstance(x, str) for x in b):
            raise ValueError("expected JSON array of strings")
        return b
    return open(path).read().rstrip("\n")


def manifest_for(ch, body, version, packet):
    asset, fc, links = "no asset (text post)", None, []
    ap = os.path.join(packet, "asset.txt")
    if os.path.exists(ap):
        asset = open(ap).read().strip() or asset
    fp = os.path.join(packet, "first-comment.txt")
    if os.path.exists(fp) and ch == "linkedin":
        fc = open(fp).read().rstrip("\n") or None
    lp = os.path.join(packet, "links.txt")
    if os.path.exists(lp):
        links = [l.strip() for l in open(lp) if l.strip()]
    m = {"asset": asset, "body": body, "channel": ch, "first_comment": fc, "links": links,
         "version": version, "slot": "not scheduled; proposal only"}
    s = json.dumps(m, sort_keys=True, ensure_ascii=False, indent=1)
    return m, s, sha256_text(s)


def x_len(s):
    return len(re.sub(r"https?://\S+", "x" * 23, s))


def deterministic_checks(ch, body):
    issues = []
    text = "\n".join(body) if isinstance(body, list) else body
    if not text.strip():
        issues.append("empty body")
    if "\u2014" in text:
        issues.append("contains an em dash")
    if LI_END_1 in text or LI_END_2 in text or "Repost if this would help" in text:
        issues.append("Deprecated generic repost/follow boilerplate appears on " + ch)
    if ch == "threads":
        for i, seg in enumerate(body, 1):
            if len(seg) > 500:
                issues.append("Threads segment %d is %d chars (>500)" % (i, len(seg)))
    if ch == "x":
        for i, seg in enumerate(body, 1):
            if x_len(seg) > 280:
                issues.append("X post %d is %d chars (>280)" % (i, x_len(seg)))
    return issues


def review_prompt(role, ch, m, h, inputs):
    parts = [ROLES[role], "",
             "You are an independent reviewer in a fresh context. You did not write this draft. Judge only the manifest below and the packet inputs listed; do not modify files.",
             "Packet inputs (relative to your working directory): " + ", ".join("packet/" + f for f in inputs), "",
             "Rules for the operator's posts: every claim must trace to the sources given; no employer or former-employer names, no private names, no internal figures; no invented experiences, habits or numbers; your-voice style: plain, warm, practical, first person, no em dashes, no engagement bait, no closing recap, no forced triplets; readability grade <=8. A FAIL must be a real blocker (false or unsupported claim, privacy breach, misleading framing, rule break, voice violation that would embarrass the operator, or a broken hook), not a taste preference.", "",
             CHAN_RULES[ch], "Asset: " + str(m["asset"]), "First comment: " + (m["first_comment"] or "none"),
             "Links: " + (", ".join(m["links"]) if m["links"] else "none"), "",
             "MANIFEST sha256 " + h, json.dumps(m, ensure_ascii=False, indent=1), ""]
    if ch in ("threads", "x"):
        parts += ["Segment character counts (X counts URLs as 23): " + ", ".join(str(x_len(s) if ch == "x" else len(s)) for s in m["body"]), ""]
    parts += ["Restate the post's one takeaway from the draft alone.",
              "Reply with JSON matching the output schema: verdict (PASS or FAIL), takeaway, fails (blocking issues, each with the exact line and a concrete fix; empty list if none), notes (max 5 non-blocking suggestions), manifest_sha256 (copy the MANIFEST sha256 above exactly)."]
    return "\n".join(parts)


def run_review(codex, model, packet, rundir, rnd, ch, role, info, inputs, timeout):
    base = os.path.join(rundir, "reviews", "r%d" % rnd)
    os.makedirs(base, exist_ok=True)
    ver, h = info["version"], info["sha256"]
    out = os.path.join(base, "%s-%s.json" % (role, ver))
    log = os.path.join(base, "%s-%s.err" % (role, ver))
    prompt = review_prompt(role, ch, info["manifest"], h, inputs)
    open(os.path.join(base, "%s-%s-prompt.txt" % (role, ver)), "w").write(prompt)
    schema = os.path.join(rundir, "review-schema.json")
    result = {"role": role, "channel": ch, "version": ver, "manifest_sha256": h}
    with tempfile.TemporaryDirectory(prefix="cx-review-") as td:
        os.symlink(packet, os.path.join(td, "packet"))  # read-only sandbox: reviewers can read, not write
        rc = run_codex(codex, ["-m", model, "-s", "read-only", "--output-schema", schema, "-o", out, prompt], td, log, timeout, False)
    result["exit"] = rc
    try:
        data = json.load(open(out))
        result.update(verdict=str(data.get("verdict", "")).upper(), fails=list(data.get("fails") or []),
                      notes=list(data.get("notes") or []), takeaway=data.get("takeaway", ""),
                      hash_echo_ok=(str(data.get("manifest_sha256", "")).strip() == h))
    except Exception as e:
        result.update(verdict="ERROR", fails=["review output unreadable: %s" % e], hash_echo_ok=False)
    result["passed"] = result["verdict"] == "PASS" and not result["fails"] and result.get("hash_echo_ok", False)
    return result


def drafting_call(codex, model, packet, rundir, rnd, channels, targets, fix_notes, timeout, dry, kind):
    rd = os.path.join(rundir, "draft-r%d" % rnd)
    os.makedirs(rd, exist_ok=True)
    inputs, present = input_report(packet)
    lines = [DRAFT_RULES, "", "Packet inputs present: " + ", ".join(inputs), ""]
    if kind == "copy":
        lines.append("Task: copy the latest saved drafts from current/ into these files unchanged unless brief.md or feedback.md asks for edits:")
    elif kind == "revise":
        lines.append("Task: revise the latest saved drafts in current/ per brief.md and feedback.md (keep what still works), and write:")
    elif kind == "new":
        lines.append("Task: write one new post for each channel below, and write:")
    else:
        lines.append("Task: fix round %d. Revise ONLY what the reviewer failures and deterministic checks below require, without trading facts, caveats or voice. Start from the files named as 'from'. Write:" % rnd)
    for ch in channels:
        src = targets[ch].get("from")
        lines.append("  * %s%s -> drafts/%s" % (ch, (" (from %s)" % src) if src else "", targets[ch]["to"]))
    if fix_notes:
        lines += ["", "REVIEWER FAILURES AND CHECKS TO FIX:"] + fix_notes
    lines += ["", "Finally reply with a short summary (max 15 lines): intended takeaway, files written, nearest overlap neighbour, any 'check: inferred' lines, open questions for the operator."]
    prompt = "\n".join(lines)
    open(os.path.join(rd, "prompt.txt"), "w").write(prompt)
    return run_codex(codex, ["-m", model, "-s", "workspace-write", "-C", packet, "-o", os.path.join(rd, "summary.txt"), prompt],
                     packet, os.path.join(rd, "codex.log"), timeout, dry)


def collect(packet, rundir, rnd, ch, n):
    version = "%s-v%d" % (PREFIX[ch], n)
    path = os.path.join(packet, "drafts", draft_name(ch, n))
    info = {"channel": ch, "version": version, "file": os.path.relpath(path, packet), "manifest": None}
    try:
        body = read_body(path, ch)
    except Exception as e:
        info.update(checks=["draft missing or unreadable: %s" % e])
        return info
    m, s, h = manifest_for(ch, body, version, packet)
    open(os.path.join(packet, "drafts", "manifest-%s.json" % version), "w").write(s)
    snap = os.path.join(rundir, "drafts-r%d" % rnd)
    os.makedirs(snap, exist_ok=True)
    shutil.copy2(path, snap)
    info.update(manifest=m, manifest_json=s, sha256=h, checks=deterministic_checks(ch, body))
    return info


def copy_current(packet, ch, n):
    cur = os.path.join(packet, "current")
    os.makedirs(os.path.join(packet, "drafts"), exist_ok=True)
    if not os.path.isdir(cur):
        return
    match = sorted(f for f in os.listdir(cur) if f == PREFIX[ch] + "." + EXT[ch] or f.startswith(PREFIX[ch] + "-") or f.startswith(PREFIX[ch] + "."))
    if match:
        shutil.copy2(os.path.join(cur, match[-1]), os.path.join(packet, "drafts", draft_name(ch, n)))


def next_version_number(packet):
    n = 0
    d = os.path.join(packet, "drafts")
    if os.path.isdir(d):
        for f in os.listdir(d):
            m = re.match(r"(li|substack|threads|x)-v(\d+)\.", f)
            if m:
                n = max(n, int(m.group(2)))
    return n + 1


def write_summaries(packet, rundir, summary):
    out = os.path.join(packet, "codex-loop")
    os.makedirs(out, exist_ok=True)
    for p in (os.path.join(rundir, "summary.json"), os.path.join(out, "latest-summary.json")):
        json.dump(summary, open(p, "w"), indent=1, ensure_ascii=False)
    md = ["# Codex loop summary (%s mode)" % summary["mode"], "",
          "Status: **%s**  " % summary["status"], "Run: %s  " % os.path.relpath(rundir, packet),
          "Codex: %s, model %s  " % (summary["codex_version"], summary["model"]),
          "Finished: %s" % summary["finished_pt"], ""]
    if summary["mode"] == "draft":
        md += ["| Channel | Version | Manifest sha256 | CDO | Creator-editor | Checks | Result |", "|---|---|---|---|---|---|---|"]
        for ch, c in summary["channels"].items():
            md.append("| %s | %s | %s | %s | %s | %s | %s |" % (
                ch, c.get("version"), c.get("sha256", "-"), c.get("cdo", "-"), c.get("cre", "-"),
                "ok" if not c.get("checks") else "; ".join(c["checks"]), "PASS" if c.get("passed") else "NOT PASSED"))
        md += ["", "Rounds run: %s" % summary.get("rounds_run")]
        if summary.get("open_fails"):
            md += ["", "Open failures:"] + ["- " + f for f in summary["open_fails"]]
    else:
        md.append("Codex summary file: %s  " % summary.get("codex_summary"))
        md.append("Candidate files: " + (", ".join(summary.get("candidates", [])) or "none"))
    md += ["", "Reminder: draft only. Delivery, Buffer and approvals stay with the coordinating agent; a PASS here never approves or schedules anything."]
    text = "\n".join(md) + "\n"
    for p in (os.path.join(rundir, "summary.md"), os.path.join(out, "latest-summary.md")):
        open(p, "w").write(text)
    return text


def mode_draft(a, codex, cver, packet):
    channels = [c.strip() for c in a.channels.split(",") if c.strip()]
    for c in channels:
        if c not in CHANNELS:
            sys.exit("unknown channel: " + c)
    rundir = os.path.join(packet, "codex-loop", "run-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
    inputs, present = input_report(packet)
    if a.dry_run:
        print("Packet:", packet)
        print("Inputs:", json.dumps(present))
        print("Codex:", codex, cver)
        for ch in channels:
            print("DRY-RUN: review calls for", ch, "= 2 fresh read-only codex exec (cdo, cre) with --output-schema")
        drafting_call(codex, a.model, packet, rundir, 0, channels, {ch: {"to": draft_name(ch, 1)} for ch in channels}, [], a.timeout, True, "new")
        print("DRY-RUN: up to %d fix rounds for channels that fail" % a.max_rounds)
        return 0
    os.makedirs(os.path.join(packet, "drafts"), exist_ok=True)
    os.makedirs(rundir, exist_ok=True)
    json.dump(REVIEW_SCHEMA, open(os.path.join(rundir, "review-schema.json"), "w"), indent=1)
    n = next_version_number(packet)
    pending, final, fix_notes, rnd, rounds_run = list(channels), {}, [], 0, 0
    kind0 = "copy" if a.from_current else ("revise" if present["current/"] else "new")
    targets = {ch: {"to": draft_name(ch, n), "from": ("current/%s.%s" % (PREFIX[ch], EXT[ch])) if present["current/"] else None} for ch in channels}
    while True:
        if a.from_current and rnd == 0:
            for ch in pending:
                copy_current(packet, ch, n)
        else:
            drafting_call(codex, a.model, packet, rundir, rnd, pending, targets, fix_notes, a.timeout, False, kind0 if rnd == 0 else "fix")
        infos = {ch: collect(packet, rundir, rnd, ch, n) for ch in pending}
        results = {}
        jobs = [(ch, role) for ch in pending if infos[ch]["manifest"] is not None for role in ("cdo", "cre")]
        if jobs:
            with cf.ThreadPoolExecutor(max(1, a.parallel)) as ex:
                futs = {ex.submit(run_review, codex, a.model, packet, rundir, rnd, ch, role, infos[ch], inputs, a.timeout): (ch, role) for ch, role in jobs}
                for f in cf.as_completed(futs):
                    results[futs[f]] = f.result()
        rounds_run += 1
        fix_notes, still = [], []
        for ch in pending:
            info = infos[ch]
            cdo, cre = results.get((ch, "cdo"), {}), results.get((ch, "cre"), {})
            passed = not info.get("checks") and cdo.get("passed", False) and cre.get("passed", False)
            def rv(r):
                return "%s%s" % (r.get("verdict", "-"), "" if r.get("hash_echo_ok", True) else " (hash mismatch)")
            final[ch] = {"version": info["version"], "file": info.get("file"), "sha256": info.get("sha256"),
                         "checks": info.get("checks", []), "cdo": rv(cdo), "cre": rv(cre), "passed": passed, "round": rnd}
            if passed:
                continue
            still.append(ch)
            fix_notes += ["- [%s %s] deterministic check: %s" % (ch, info["version"], i) for i in info.get("checks", [])]
            for role, r in (("cdo", cdo), ("cre", cre)):
                fix_notes += ["- [%s %s] %s reviewer: %s" % (ch, info["version"], role, fl) for fl in (r.get("fails") or [])]
                if r and not r.get("passed") and not r.get("fails"):
                    fix_notes.append("- [%s %s] %s reviewer verdict %s%s; re-check rules" % (ch, info["version"], role, r.get("verdict"), "" if r.get("hash_echo_ok", True) else " with manifest hash mismatch"))
        if not still or rnd >= a.max_rounds:
            break
        rnd += 1
        n += 1
        pending = still
        targets = {ch: {"to": draft_name(ch, n), "from": final[ch]["file"]} for ch in pending}
    all_pass = all(final[ch]["passed"] for ch in channels)
    summary = {"mode": "draft", "status": "ALL PASS" if all_pass else "NOT PASSED (held)",
               "codex": codex, "codex_version": cver, "model": a.model, "rounds_run": rounds_run,
               "inputs_present": present, "channels": {ch: final[ch] for ch in channels},
               "open_fails": [] if all_pass else fix_notes,
               "finished_pt": dt.datetime.now().strftime("%Y-%m-%d %H:%M")}
    print(write_summaries(packet, rundir, summary))
    return 0 if all_pass else 2


def mode_repurpose(a, codex, cver, packet):
    rundir = os.path.join(packet, "codex-loop", "run-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
    inputs, present = input_report(packet)
    outdir = os.path.join(packet, "codex-repurpose")
    prompt = "\n".join([
        "You are doing the weekly repurpose/repackage reading for %s (audience: %s). Work only inside this packet directory." % (OPERATOR_NAME, OPERATOR_NICHE),
        "Read the large raw material saved here: Buffer snapshots/raw exports, articles, transcripts, idea ledger, overlap pool, recent posts, your-voice. Do the heavy reading yourself.",
        "If performance-brief.md is present, use it as the current winners/losers evidence (topics, openings, channels) when ranking candidates, and cite it in the screening table.",
        "Packet files: " + ", ".join(inputs), "",
        "Steps:",
        "1. Screen candidate ideas that performed well (use the ledger and metrics in the packet; state the baseline used).",
        "2. Reject anything too recent to recycle, already recycled, rejected by the operator before, or overlapping a posted, scheduled or drafted piece. Check full-text overlap against the overlap pool; name the nearest neighbour for each candidate.",
        "3. Pick at most 1 flagship and 1 alternate. If none survive, say so plainly.",
        "4. For each surviving candidate, draft a LinkedIn post plus Substack, Threads and X adaptations, following your-voice (plain, warm, practical, first person, no em dashes, no invented stories or numbers, no employer names). Do not add generic repost/follow boilerplate lines on any channel, including LinkedIn. Threads segments <=500 chars; X posts <=280 chars.",
        "5. Write: codex-repurpose/candidates.md (screening table: candidate | evidence | verdict | reason | nearest neighbour), and codex-repurpose/<candidate>-{li.txt,substack.txt,threads.json,x.json} for survivors.",
        "Do not contact any service, do not schedule or post, do not edit files outside this packet. Do not run reviews; the review gate runs separately.",
        "",
        "Finally reply with a compact summary (max 25 lines): candidates screened, survivors with evidence, rejected with one-line reasons, files written, anything that needs the operator."])
    if a.dry_run:
        print("Packet:", packet, "| files:", len(inputs), "| Codex:", codex, cver)
        run_codex(codex, ["-m", a.model, "-s", "workspace-write"], packet, "", a.timeout, True)
        return 0
    os.makedirs(rundir, exist_ok=True)
    os.makedirs(outdir, exist_ok=True)
    open(os.path.join(rundir, "prompt.txt"), "w").write(prompt)
    rc = run_codex(codex, ["-m", a.model, "-s", "workspace-write", "-C", packet, "-o", os.path.join(outdir, "summary.txt"), prompt],
                   packet, os.path.join(rundir, "codex.log"), a.timeout, False)
    cands = sorted(os.path.relpath(os.path.join(outdir, f), packet) for f in os.listdir(outdir))
    ok = rc == 0 and os.path.exists(os.path.join(outdir, "summary.txt"))
    summary = {"mode": "repurpose", "status": "DONE" if ok else "FAILED (codex exit %s)" % rc,
               "codex": codex, "codex_version": cver, "model": a.model, "codex_summary": "codex-repurpose/summary.txt",
               "candidates": cands, "finished_pt": dt.datetime.now().strftime("%Y-%m-%d %H:%M")}
    print(write_summaries(packet, rundir, summary))
    return 0 if ok else 2


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("packet", help="packet directory")
    ap.add_argument("--mode", choices=["draft", "repurpose"], default="draft")
    ap.add_argument("--channels", default="linkedin,substack,threads,x")
    ap.add_argument("--max-rounds", type=int, default=3, help="max Codex fix rounds after the first draft+review (default 3)")
    ap.add_argument("--from-current", action="store_true", help="start by reviewing current/ drafts unchanged")
    ap.add_argument("--model", default=os.environ.get("CODEX_MODEL", "gpt-6.2-sol"))
    ap.add_argument("--codex", default=None, help="codex binary (default: CODEX_BIN or codex on PATH)")
    ap.add_argument("--timeout", type=int, default=1500, help="seconds per Codex call")
    ap.add_argument("--parallel", type=int, default=4, help="parallel reviewer calls")
    ap.add_argument("--no-performance-brief", action="store_true", help="do not add the performance brief to the packet")
    ap.add_argument("--dry-run", action="store_true", help="check inputs and print planned Codex calls; no model calls")
    a = ap.parse_args()
    packet = os.path.abspath(a.packet)
    if not os.path.isdir(packet):
        sys.exit("packet directory not found: " + packet)
    codex, cver, vt = find_codex(a.codex)
    if vt < MIN_CODEX:
        sys.exit("%s is older than %s; gpt-6.2-sol fails on the old CLI." % (cver, ".".join(map(str, MIN_CODEX))))
    if not a.no_performance_brief and not a.dry_run:
        ensure_performance_brief(packet)
    elif not a.no_performance_brief:
        print("DRY-RUN: would refresh/copy the performance brief into the packet (exists: %s)" % os.path.exists(PERF_BRIEF))
    if a.mode == "draft" and not os.path.exists(os.path.join(packet, "brief.md")) and not a.from_current:
        print("warning: brief.md missing in packet", file=sys.stderr)
    sys.exit(mode_draft(a, codex, cver, packet) if a.mode == "draft" else mode_repurpose(a, codex, cver, packet))


if __name__ == "__main__":
    main()
