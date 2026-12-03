# -*- coding: utf-8 -*-
"""Normalize stars.json: strip nested conditions; add per-palace sihua lines; lift conditionals."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "data" / "stars.json"

PALACE_FOCUS = {
    "命宫": "自身性情、外貌气度与一生成败总纲",
    "兄弟宫": "手足缘、同辈助力与竞争",
    "夫妻宫": "配偶性情与婚姻相处",
    "子女宫": "子女缘、部属与桃花创作",
    "财帛宫": "财源、理财与进退",
    "疾厄宫": "身体强弱与病灾倾向（须再合地支脏腑）",
    "迁移宫": "外出发展、远方机遇与在外形象",
    "交友宫": "朋友、同事、下属圈子",
    "官禄宫": "事业职位与社会地位",
    "田宅宫": "祖产、置产与居住",
    "福德宫": "精神享受、心境与福力",
    "父母宫": "父母长辈、上司与文书学历",
}

SIHUA_TAIL = {
    "化禄": "得禄较顺，该宫事易有进益或钱财机遇",
    "化权": "易处主导，权柄与竞争压力同增",
    "化科": "利名声、文书、考试，并有贵人与化解力",
    "化忌": "易生阻滞、执着、是非或损耗牵绊",
}


def strip_hua_prefix(text):
    if not text:
        return ""
    # "乙干：天机化禄——智慧生财" -> "智慧生财，计划得利" keep after —— or ：
    t = re.sub(r"^[甲乙丙丁戊己庚辛壬癸]干：", "", text)
    t = re.sub(r"^[^—]*——", "", t)
    return t.strip("—：: ") or text


def build_palace_sihua(sihua, palace):
    if not isinstance(sihua, dict):
        return None
    focus = PALACE_FOCUS.get(palace, "该宫人事")
    out = {}
    for key in ("化禄", "化权", "化科", "化忌"):
        val = sihua.get(key)
        if not val or val is None:
            continue
        if key == "说明":
            continue
        base = strip_hua_prefix(str(val)).rstrip("。.;； ")
        out[key] = f"{base}。落{palace}：关{focus}，{SIHUA_TAIL[key]}。"
    return out or None


def extract_conditionals(star):
    conds = list(star.get("conditionalEffects") or [])
    clean_palaces = []
    for pe in star.get("palaceEffects") or []:
        palace = pe.get("palace", "")
        effect = pe.get("effect", "")
        # 正文里误写「条件：」开头的，拆出去
        if effect.startswith("条件："):
            conds.append(
                {
                    "condition": pe.get("condition") or effect.replace("条件：", "").split("——")[0],
                    "scope": palace,
                    "effect": effect.replace("条件：", ""),
                }
            )
            # 尽量留一句无条件正文
            if "——" in effect:
                effect = effect.split("——", 1)[1].strip()
            else:
                effect = f"坐守{palace}时，须结合同宫主星与会照细参。"

        if pe.get("condition"):
            # 宫条目自身的条件：若有 affectsOther 则条件配 others；否则条件修饰本宫加深断
            others = pe.get("affectsOther") or []
            if others:
                for o in others:
                    conds.append(
                        {
                            "condition": o.get("condition") or pe["condition"],
                            "scope": o.get("target") or palace,
                            "effect": o.get("effect", ""),
                        }
                    )
            else:
                conds.append(
                    {
                        "condition": pe["condition"],
                        "scope": palace,
                        "effect": effect if "条件" in (pe.get("effect") or "") else f"在此条件下，{palace}之象加重或转向：仍以本宫基础断语为底。",
                    }
                )
                # 保留基础 effect 作为无条件正文
        else:
            for o in pe.get("affectsOther") or []:
                conds.append(
                    {
                        "condition": o.get("condition") or "会照/组合成立",
                        "scope": o.get("target") or palace,
                        "effect": o.get("effect", ""),
                    }
                )

        item = {"palace": palace, "effect": effect}
        # 四化本体星：sihua 字段是说明，不按宫展开四化名
        if star.get("group") == "四化曜":
            pass
        else:
            psi = build_palace_sihua(star.get("sihua"), palace)
            if psi:
                item["sihua"] = psi
        clean_palaces.append(item)

    # 去重；纯四化单条件已由各宫 sihua 分行表述（「化忌或会煞」等组合条件保留）
    sihua_only = {"化禄", "化权", "化科", "化忌"}
    seen = set()
    uniq = []
    for c in conds:
        cond = (c.get("condition") or "").strip()
        if cond in sihua_only:
            continue
        key = (cond, c.get("scope"), c.get("effect"))
        if key in seen or not c.get("effect"):
            continue
        seen.add(key)
        uniq.append(c)

    star["palaceEffects"] = clean_palaces
    star["conditionalEffects"] = uniq
    return star


def main():
    data = json.loads(PATH.read_text(encoding="utf-8"))
    data["stars"] = [extract_conditionals(s) for s in data["stars"]]
    data["schemaNote"] = (
        "palaceEffects：十二宫基础影响；每宫 sihua 下按化禄/化权/化科/化忌分行。"
        "conditionalEffects：条件性影响，须先满足 condition 再论 effect，单独成条不嵌在某宫正文内。"
    )
    PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    n_cond = sum(len(s.get("conditionalEffects") or []) for s in data["stars"])
    n_sihua = sum(
        1
        for s in data["stars"]
        for p in s.get("palaceEffects") or []
        if p.get("sihua")
    )
    print(f"stars={len(data['stars'])} conditional={n_cond} palaces_with_sihua={n_sihua}")


if __name__ == "__main__":
    main()
