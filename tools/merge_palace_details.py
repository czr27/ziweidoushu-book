# -*- coding: utf-8 -*-
"""把 hand_palace_details 合并进 stars.json 各宫 brightnessByLevel / sihua。"""
import json
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_details():
    path = ROOT / "tools" / "hand_palace_details.py"
    spec = importlib.util.spec_from_file_location("hand_palace_details", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.DETAILS, mod.PALACES


def main():
    details, palaces = load_details()
    path = ROOT / "data" / "stars.json"
    data = json.loads(path.read_text(encoding="utf-8"))

    filled = 0
    missing = []
    for star in data["stars"]:
        sid = star["id"]
        dstar = details.get(sid) or {}
        for pe in star.get("palaceEffects") or []:
            p = pe["palace"]
            d = dstar.get(p)
            if not d:
                missing.append(f"{sid}:{p}")
                pe.pop("brightnessByLevel", None)
                # 清掉旧的模板四化字符串，避免继续展示错误同文
                if isinstance(pe.get("sihua"), dict):
                    # 若值是字符串，视为旧模板，删除
                    if pe["sihua"] and isinstance(next(iter(pe["sihua"].values()), None), str):
                        pe.pop("sihua", None)
                continue
            if d.get("brightness"):
                pe["brightnessByLevel"] = d["brightness"]
                filled += 1
            if d.get("sihua"):
                pe["sihua"] = d["sihua"]
            elif isinstance(pe.get("sihua"), dict) and pe["sihua"] and isinstance(
                next(iter(pe["sihua"].values()), None), str
            ):
                pe.pop("sihua", None)

        # 星级四化总述：只保留干支归属句，去掉「落X宫」模板感；若无则保留原文
        if star.get("sihua") and isinstance(star["sihua"], dict):
            star["sihuaNote"] = "分宫四化见各宫「本宫四化」；此处为该星参与四化的总性。"

        star["palaceDetailNote"] = (
            "各宫 brightnessByLevel 为无条件时庙/平/陷面向影响；"
            "sihua 为该星化入该宫时的面向影响（古籍/倪师按宫而异）。"
        )

    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("brightness slots filled", filled)
    print("missing palace slots", len(missing))
    if missing:
        # 四化本体缺十一宫属预期
        other = [m for m in missing if not m.startswith(("hualu", "huaquan", "huake", "huaji"))]
        print("non-sihua-body missing", other[:30])


if __name__ == "__main__":
    main()
