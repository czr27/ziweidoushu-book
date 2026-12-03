# -*- coding: utf-8 -*-
"""临时：拉取倪师天纪紫微语料中与英星/杀破狼/日月反背等相关原话。"""
from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/Renhuai123/ziwei-doushu/a600484a49255039d0725f1ba9e11ca81a948f97/docs/tianji-ziwei/"
FILES = [
    "10上.md",
    "4上.md",
    "6上.md",
    "13上.md",
    "3上.md",
]
KEYWORDS = [
    "英星",
    "破军在子",
    "破军在午",
    "破军居",
    "入庙",
    "杀破狼",
    "武官",
    "孤单",
    "迁移",
    "日月反背",
    "辅弼",
    "紫府",
    "巨日",
]


def fetch(name: str) -> str:
    url = BASE + urllib.request.quote(name)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=90) as resp:
        return resp.read().decode("utf-8")


def quotes_from(text: str, keys: list[str]) -> list[str]:
    out = []
    for line in text.splitlines():
        if not any(k in line for k in keys):
            continue
        m = re.search(r"「([^」]+)」", line)
        if m:
            out.append(m.group(1).strip())
    return out


def main() -> None:
    all_q: dict[str, list[str]] = {}
    for f in FILES:
        try:
            text = fetch(f)
        except Exception as e:
            print("FAIL", f, e)
            continue
        qs = quotes_from(text, KEYWORDS)
        all_q[f] = qs
        print("====", f, "matched lines quotes", len(qs))
        for q in qs[:30]:
            print("-", q)
        if len(qs) > 30:
            print("  ...", len(qs) - 30, "more")
    out = Path(__file__).resolve().parent / "tianji_quote_sample.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(all_q, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
