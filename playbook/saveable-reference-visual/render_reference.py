#!/usr/bin/env python3
"""Render a saveable one-screen reference visual (1080x1350 PNG) from a JSON content file.

Usage: python3 render_reference.py content.json out.png
Layouts: checklist | levels | comparison | decision
Also writes out-360w.png (phone check) and prints simple QA results.
Static only: copy first, animation last (and only if the operator asks).

Set CHROME_PATH to a Chromium or Chrome binary. Otherwise the script looks on PATH.
"""
import json, sys, os, html, shutil
from playwright.sync_api import sync_playwright

W, H = 1080, 1350

def esc(s):
    return html.escape(str(s or ""))

def body_checklist(c):
    rows = []
    for i, it in enumerate(c["items"], 1):
        rows.append(f'<div class="row"><div class="num">{i}</div><div class="txt"><div class="label">{esc(it["label"])}</div><div class="desc">{esc(it["text"])}</div></div></div>')
    return '<div class="stack">' + "".join(rows) + "</div>"

def body_levels(c):
    rows = []
    n = len(c["items"])
    for i, it in enumerate(c["items"]):
        width = 62 + (38 * i / max(1, n - 1))
        rows.append(f'<div class="level" style="width:{width:.1f}%"><div class="lvl">Level {i+1}</div><div class="label">{esc(it["label"])}</div><div class="desc">{esc(it["text"])}</div></div>')
    return '<div class="stack levels">' + "".join(rows) + "</div>"

def body_comparison(c):
    cols = []
    for col in c["columns"]:
        lis = "".join(f'<li>{esc(x)}</li>' for x in col["points"])
        cols.append(f'<div class="col"><div class="label">{esc(col["label"])}</div><ul>{lis}</ul></div>')
    return '<div class="cols">' + "".join(cols) + "</div>"

def body_decision(c):
    rows = []
    for it in enumerate(c["items"]):
        it = it[1]
        rows.append(f'<div class="dec"><div class="q">{esc(it["label"])}</div><div class="branches"><div class="b yes"><span>Yes</span>{esc(it.get("yes"))}</div><div class="b no"><span>No</span>{esc(it.get("no"))}</div></div></div>')
    return '<div class="stack">' + "".join(rows) + "</div>"

LAYOUTS = {"checklist": body_checklist, "levels": body_levels, "comparison": body_comparison, "decision": body_decision}

CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 1080px; height: 1350px; }
body { font-family: 'Noto Sans', 'DejaVu Sans', sans-serif; background: #F7F5EF; color: #141414; padding: 72px 72px 56px; display: flex; flex-direction: column; }
.kicker { font-size: 26px; letter-spacing: 2px; text-transform: uppercase; color: #B3261E; font-weight: 700; margin-bottom: 18px; }
.title { font-size: 72px; line-height: 1.05; font-weight: 800; }
.subtitle { font-size: 34px; color: #444; margin-top: 16px; }
.stack { display: flex; flex-direction: column; gap: 26px; margin-top: 48px; flex: 1; justify-content: center; }
.row { display: flex; gap: 28px; align-items: flex-start; background: #fff; border: 3px solid #141414; border-radius: 22px; padding: 30px 34px; }
.num { flex: 0 0 72px; height: 72px; border-radius: 50%; background: #141414; color: #fff; font-size: 38px; font-weight: 800; display: flex; align-items: center; justify-content: center; }
.label { font-size: 42px; font-weight: 800; line-height: 1.15; }
.desc { font-size: 34px; line-height: 1.3; margin-top: 8px; color: #222; }
.levels { align-items: center; }
.level { background: #fff; border: 3px solid #141414; border-radius: 22px; padding: 24px 30px; text-align: center; }
.lvl { font-size: 26px; font-weight: 700; color: #B3261E; text-transform: uppercase; letter-spacing: 2px; }
.cols { display: flex; gap: 28px; margin-top: 48px; flex: 1; }
.col { flex: 1; background: #fff; border: 3px solid #141414; border-radius: 22px; padding: 30px; }
.col ul { margin: 18px 0 0 30px; }
.col li { font-size: 32px; line-height: 1.35; margin-bottom: 14px; }
.dec { background: #fff; border: 3px solid #141414; border-radius: 22px; padding: 26px 30px; }
.q { font-size: 38px; font-weight: 800; }
.branches { display: flex; gap: 20px; margin-top: 16px; }
.b { flex: 1; font-size: 30px; line-height: 1.3; background: #F1EEE6; border-radius: 14px; padding: 16px 18px; }
.b span { display: block; font-weight: 800; font-size: 24px; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 4px; }
.footer { margin-top: 36px; font-size: 36px; font-weight: 700; }
.source { margin-top: 14px; font-size: 26px; color: #555; }
"""

def main():
    src, out = sys.argv[1], sys.argv[2]
    c = json.load(open(src))
    layout = c.get("layout", "checklist")
    if layout not in LAYOUTS:
        sys.exit(f"unknown layout {layout}")
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="kicker">{esc(c.get("kicker"))}</div>
<div class="title">{esc(c["title"])}</div>
<div class="subtitle">{esc(c.get("subtitle"))}</div>
{LAYOUTS[layout](c)}
<div class="footer">{esc(c.get("footer"))}</div>
<div class="source">{esc(c.get("source"))}</div>
</body></html>"""
    hp = os.path.splitext(out)[0] + ".html"
    open(hp, "w").write(doc)
    chrome = os.environ.get("CHROME_PATH") or shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    launch = {"executable_path": chrome} if chrome else {}
    with sync_playwright() as p:
        b = p.chromium.launch(**launch)
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto("file://" + os.path.abspath(hp))
        overflow = pg.evaluate("() => document.body.scrollHeight > 1350 || document.documentElement.scrollWidth > 1080")
        pg.screenshot(path=out)
        b.close()
    from PIL import Image
    im = Image.open(out)
    small = im.resize((360, 450), Image.LANCZOS)
    sp = os.path.splitext(out)[0] + "-360w.png"
    small.save(sp)
    print(json.dumps({"out": out, "size": im.size, "phone_preview": sp, "content_overflow": bool(overflow), "alt": c.get("alt", "")}))
    if overflow:
        sys.exit("QA FAIL: content overflows the 1080x1350 frame; shorten text or cut items")

if __name__ == "__main__":
    main()
