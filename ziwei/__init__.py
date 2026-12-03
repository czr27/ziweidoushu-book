# -*- coding: utf-8 -*-
"""紫微斗数快查 — 与网页共用 data/*.json 的 Python 接口。

用法::

    from ziwei import load_all, get_star, list_patterns

    data = load_all()
    star = get_star("ziwei")
    print(star["name"], star["nature"])

Pyto / 其他环境：把整个项目目录（至少含 ziwei/ 与 data/）放进可 import 路径即可。
"""
from .loader import (
    DATA_DIR,
    ROOT,
    get_star,
    list_patterns,
    list_stars,
    load_all,
    load_json,
    palace_of,
)

__all__ = [
    "ROOT",
    "DATA_DIR",
    "load_json",
    "load_all",
    "get_star",
    "list_stars",
    "list_patterns",
    "palace_of",
]

__version__ = "1.0.0"
