# -*- coding: utf-8 -*-
"""把 hand_conditions.py 的手工条件合并进 stars.json（只粘贴，不改写文意）。"""
import json
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_hand():
    path = ROOT / "tools" / "hand_conditions.py"
    spec = importlib.util.spec_from_file_location("hand_conditions", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.HAND


def main():
    hand = load_hand()
    stars_path = ROOT / "data" / "stars.json"
    data = json.loads(stars_path.read_text(encoding="utf-8"))
    patterns = json.loads((ROOT / "data" / "patterns.json").read_text(encoding="utf-8"))
    pat_ids = {p["id"] for p in patterns["patterns"]}

    for star in data["stars"]:
        # 清空脚本刷出来的条件
        for pe in star.get("palaceEffects") or []:
            pe["conditions"] = []
            pe.pop("affectsOther", None)
            pe.pop("condition", None)

        # 粘贴手工条件，并按 patternId 挂上 patterns.json 的 scoreHash/分数
        by_palace = hand.get(star["id"]) or {}
        pat_by_id = {p["id"]: p for p in patterns["patterns"]}
        for pe in star.get("palaceEffects") or []:
            conds = []
            for raw in by_palace.get(pe["palace"]) or []:
                c = json.loads(json.dumps(raw))  # 深拷贝，保留手写 scoreHash/scores
                pid = c.get("patternId")
                if pid and pid in pat_by_id:
                    pat = pat_by_id[pid]
                    c["scoreHash"] = pat.get("scoreHash") or f"{pid}-main"
                    if pat.get("scores"):
                        c["scores"] = json.loads(json.dumps(pat["scores"]))
                    if pat.get("scoreRole"):
                        c["scoreRole"] = pat["scoreRole"]
                    if pat.get("scoreMode"):
                        c["scoreMode"] = pat["scoreMode"]
                conds.append(c)
            pe["conditions"] = conds

        # relatedPatterns：从手工条件里的 patternId 汇总 + patterns 里 relatedStars
        related = set()
        for pe in star.get("palaceEffects") or []:
            for c in pe.get("conditions") or []:
                pid = c.get("patternId")
                if pid and pid in pat_ids:
                    related.add(pid)
        for p in patterns["patterns"]:
            if star["id"] in (p.get("relatedStars") or []):
                related.add(p["id"])
        star["relatedPatterns"] = sorted(related)
        star["conditionalEffectsNote"] = (
            "conditions 含 condition / aspects / effect；"
            "effect 写人生面向影响，不用「影响某宫：」前缀。成格总表见 patterns.json。"
        )
        # 不再保留脚本生成的 conditionalEffects 展开
        star.pop("conditionalEffects", None)

    data["fubiVerdict"] = patterns.get("verdictOnFubi")
    data["patternsRef"] = "data/patterns.json"
    stars_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    n = sum(len(p.get("conditions") or []) for s in data["stars"] for p in s["palaceEffects"])
    zw = next(s for s in data["stars"] if s["id"] == "ziwei")
    child = next(p for p in zw["palaceEffects"] if p["palace"] == "子女宫")
    print(f"merged hand conditions: {n}")
    print("子女宫样例:")
    for c in child["conditions"]:
        print("-", c["condition"][:70])
        print(" ", c["effect"][:50])


if __name__ == "__main__":
    main()
