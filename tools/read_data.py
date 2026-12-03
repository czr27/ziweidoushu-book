# -*- coding: utf-8 -*-
"""示例：与网页共用 data/ — 桌面或 Pyto 均可运行。

桌面::
    cd 项目根目录
    python tools/read_data.py

Pyto：把含 ziwei/ 与 data/ 的项目拷进 App，把项目根加入路径后::
    import sys
    sys.path.append("/path/to/ZiWeiDouShu-Book")  # Pyto 里改成实际路径
    import tools.read_data
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ziwei import get_star, list_patterns, load_all, palace_of


def main():
    data = load_all()
    print("已加载:", ", ".join(sorted(data.keys())))
    print("星曜数:", len(data["stars"]["stars"]))
    print("成格数:", len(data["patterns"]["patterns"]))

    zw = get_star("紫微")
    print("\n星:", zw["name"], "|", zw["role"])
    pe = palace_of("ziwei", "命宫")
    print("命宫总述:", pe.get("effect"))
    bright = (pe.get("brightnessByLevel") or {}).get("庙旺") or {}
    print("命宫庙旺:", bright.get("aspects"), bright.get("effect"))

    pats = [p["name"] for p in list_patterns(category="吉格")[:5]]
    print("吉格举例:", "、".join(pats))


if __name__ == "__main__":
    main()
