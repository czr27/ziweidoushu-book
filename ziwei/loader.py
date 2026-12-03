# -*- coding: utf-8 -*-
"""加载与网页相同的 data/*.json，供脚本 / Pyto / 其他程序复用。"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

_CACHE: Optional[Dict[str, Any]] = None

FILES = {
    "meta": "meta.json",
    "nav": "nav.json",
    "stars": "stars.json",
    "palaces": "palaces.json",
    "calculation": "calculation.json",
    "sihua": "sihua.json",
    "patterns": "patterns.json",
    "sources": "sources.json",
}


def load_json(name: str, *, reload: bool = False) -> Any:
    """按逻辑名或文件名加载单个 JSON。

    例: load_json("stars") / load_json("stars.json")
    """
    key = name if name.endswith(".json") else FILES.get(name, name)
    if not str(key).endswith(".json"):
        key = str(key) + ".json"
    path = DATA_DIR / key
    if not path.is_file():
        raise FileNotFoundError("数据文件不存在: %s" % path)
    # 单文件不走全量缓存
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_all(*, reload: bool = False) -> Dict[str, Any]:
    """一次加载全部数据表，结果缓存。"""
    global _CACHE
    if _CACHE is not None and not reload:
        return _CACHE
    out: Dict[str, Any] = {}
    for logical, filename in FILES.items():
        path = DATA_DIR / filename
        if not path.is_file():
            continue
        with path.open("r", encoding="utf-8") as f:
            out[logical] = json.load(f)
    _CACHE = out
    return out


def list_stars(*, reload: bool = False) -> List[Dict[str, Any]]:
    data = load_all(reload=reload)
    return list(data.get("stars", {}).get("stars") or [])


def get_star(star_id: str, *, reload: bool = False) -> Dict[str, Any]:
    """按 id（如 ziwei）或中文名（紫微）取星。"""
    for star in list_stars(reload=reload):
        if star.get("id") == star_id or star.get("name") == star_id:
            return star
    raise KeyError("未找到星曜: %s" % star_id)


def palace_of(star_id: str, palace: str, *, reload: bool = False) -> Dict[str, Any]:
    """取某星某一宫的条目（含 effect / brightnessByLevel / conditions / sihua）。"""
    star = get_star(star_id, reload=reload)
    for pe in star.get("palaceEffects") or []:
        if pe.get("palace") == palace:
            return pe
    raise KeyError("%s 无宫位 %s" % (star_id, palace))


def list_patterns(*, category: Optional[str] = None, reload: bool = False) -> List[Dict[str, Any]]:
    data = load_all(reload=reload)
    patterns = list(data.get("patterns", {}).get("patterns") or [])
    if category:
        patterns = [p for p in patterns if p.get("category") == category]
    return patterns
