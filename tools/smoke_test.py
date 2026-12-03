# -*- coding: utf-8 -*-
"""HTTP + JSON integrity check (no browser)."""
import json
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parents[1]
port = (root / ".dev-port").read_text(encoding="utf-8").strip()
base = f"http://127.0.0.1:{port}"
errors = []

paths = [
    "/",
    "/index.html",
    "/js/app.js",
    "/css/app.css",
    "/data/meta.json",
    "/data/nav.json",
    "/data/stars.json",
    "/data/palaces.json",
    "/data/calculation.json",
    "/data/sihua.json",
    "/data/patterns.json",
    "/data/sources.json",
    "/data/guides.json",
    "/data/star_initials.json",
]
for path in paths:
    try:
        with urllib.request.urlopen(base + path, timeout=5) as r:
            if r.status != 200:
                errors.append(f"HTTP {r.status} {path}")
    except Exception as e:
        errors.append(f"HTTP fail {path}: {e}")

files = {
    p.name: json.loads(p.read_text(encoding="utf-8"))
    for p in (root / "data").glob("*.json")
}
stars = {s["id"]: s for s in files["stars.json"]["stars"]}

missing = []
for sec in files["nav.json"]["sections"]:
    for sid in sec.get("starIds") or []:
        if sid not in stars:
            missing.append(sid)
    for ch in sec.get("children") or []:
        for sid in ch.get("starIds") or []:
            if sid not in stars:
                missing.append(sid)
if missing:
    errors.append("nav missing stars: " + ",".join(missing))

need = ["id", "name", "group", "nature", "palaceEffects", "sources"]
for s in files["stars.json"]["stars"]:
    for k in need:
        if k not in s:
            errors.append(f"star {s.get('id')} missing {k}")
    if len(s.get("palaceEffects") or []) < 1:
        errors.append(f"star {s['id']} empty palaceEffects")

tbl = files["calculation.json"].get("table")
if not tbl or len(tbl.get("rows", [])) < 6:
    errors.append("calculation.table rows < 6")

if (root / "Sheet_20261105.csv").exists():
    errors.append("CSV still exists")

js = (root / "js" / "app.js").read_text(encoding="utf-8")
if "renderAll" in js:
    errors.append("renderAll still referenced")
if "Sheet_20261105" in js or ".csv" in js.lower():
    errors.append("csv refs in app.js")

# every star should have 12 palace entries for main content quality (四化/杂曜 may reuse templates)
short = [s["id"] for s in files["stars.json"]["stars"] if len(s.get("palaceEffects") or []) < 12]
if short:
    errors.append("palaceEffects < 12: " + ",".join(short))

print("PORT", port)
print("STARS", len(stars))
print("TABLE_ROWS", len(tbl["rows"]) if tbl else 0)
print("PALACES_BRANCHES", len(files["palaces.json"]["branches"]))
print("SIHUA_ROWS", len(files["sihua.json"]["yearStemTable"]))
if errors:
    print("ERRORS")
    for e in errors:
        print("-", e)
    raise SystemExit(1)
print("OK")
