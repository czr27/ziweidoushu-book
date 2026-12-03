# -*- coding: utf-8 -*-
"""杂曜目录按拼音排序（无特殊安星次序时便于查找）。"""
from __future__ import annotations

import json
from pathlib import Path

try:
    from pypinyin import lazy_pinyin
except ImportError:
    lazy_pinyin = None

ROOT = Path(__file__).resolve().parents[1]


def key_name(name: str):
    if lazy_pinyin:
        return "".join(lazy_pinyin(name))
    # 无 pypinyin 时退回 Unicode
    return name


def main():
    stars = {
        s["id"]: s
        for s in json.loads((ROOT / "data/stars.json").read_text(encoding="utf-8"))["stars"]
    }
    nav_path = ROOT / "data/nav.json"
    nav = json.loads(nav_path.read_text(encoding="utf-8"))
    for sec in nav["sections"]:
        if sec.get("id") != "zayao":
            continue
        ids = list(sec.get("starIds") or [])
        ids.sort(key=lambda sid: key_name(stars.get(sid, {}).get("name") or sid))
        sec["starIds"] = ids
        print("sorted:", "、".join(stars[i]["name"] for i in ids if i in stars))
        break
    nav_path.write_text(json.dumps(nav, ensure_ascii=False, indent=2), encoding="utf-8")

    # 同步 add_missing_zayao 常量说明：排序以 nav 为准
    print("nav.json zayao updated")


if __name__ == "__main__":
    main()
