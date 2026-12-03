# -*- coding: utf-8 -*-
"""Rewrite conditionalEffects with explicit host / meeting / affects fields."""
import json
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "data" / "stars.json"

GLOSSARY = {
    "会": "「会」默认指：与本星同宫，或出现在本星所坐宫的三方四正（本宫、对宫、三合两宫）。若仅同宫或仅三方，条目会写明。",
    "三方四正": "以某宫为基准：对宫 + 地支三合另两宫，合本宫共四宫。命宫三方四正即命、财帛、官禄、迁移。",
    "作用对象": "指受影响、用来批断的宫位人事，不等于「本星必须坐在这些宫才成立」；本星落宫看「本星落宫前提」。",
}

# star_id -> list of clarified conditionals
CLARIFIED = {
    "ziwei": [
        {
            "hostPalace": "命宫",
            "meeting": "同宫或三方四正",
            "meetWith": "左辅、右弼",
            "condition": "紫微坐命宫，且左辅、右弼出现在命宫本宫或命宫三方四正",
            "affects": "命宫及其三方四正（命、财帛、官禄、迁移）",
            "effect": "贵人辅佐，紫微不孤，名位较稳（倪师屡言紫微喜辅弼）。",
        },
        {
            "hostPalace": "命宫",
            "meeting": "同宫或三方四正",
            "meetWith": "七杀",
            "condition": "紫微坐命宫，且与七杀同宫，或七杀在命宫三方四正",
            "affects": "命宫及其三方四正",
            "effect": "权柄加重，主掌决断；责任与威势同增。",
        },
        {
            "hostPalace": "夫妻宫",
            "meeting": "同宫或三方四正",
            "meetWith": "煞星（羊陀火铃空劫等）",
            "brightness": "落陷，或会煞",
            "condition": "紫微坐夫妻宫，且紫微落陷，或夫妻宫/其三方四正见煞星",
            "affects": "夫妻宫所主婚姻配偶",
            "effect": "配偶压力大或个性过强，磨合费力。",
        },
        {
            "hostPalace": "财帛宫",
            "meeting": "同宫或三方四正",
            "meetWith": "禄存，或紫微化禄",
            "condition": "紫微坐财帛宫，且禄存或化禄出现在财帛本宫或其三方四正",
            "affects": "财帛宫及其三方四正",
            "effect": "财官双美，财禄有根。",
        },
        {
            "hostPalace": "疾厄宫",
            "meeting": None,
            "meetWith": None,
            "condition": "紫微坐疾厄宫（不论与何星会照，先依疾厄所落地支）",
            "affects": "疾厄宫所落地支对应之脏腑与体位",
            "effect": "先依子午流注看该地支器官，再参紫微操劳、脾胃血压等象。",
        },
        {
            "hostPalace": "迁移宫",
            "meeting": None,
            "meetWith": None,
            "brightness": "庙旺",
            "condition": "紫微坐迁移宫且入庙旺",
            "affects": "迁移宫与命宫对照（在外 vs 在家）",
            "effect": "在外比在家更易得贵气、遇贵人。",
        },
        {
            "hostPalace": "官禄宫",
            "meeting": "同宫或三方四正",
            "meetWith": "化权，或杀破狼",
            "condition": "紫微坐官禄宫，且化权或杀破狼出现在官禄本宫或其三方四正",
            "affects": "官禄宫及其三方四正",
            "effect": "权位更显，责任亦重。",
        },
    ],
    "tianji": [
        {
            "hostPalace": "命宫",
            "meeting": "同宫或三方四正",
            "meetWith": "天机化忌，或煞星",
            "condition": "天机坐命宫，且天机化忌，或煞星在命宫本宫/三方四正",
            "affects": "命宫及其三方四正",
            "effect": "心思不定、多忧多虑，决策反复。",
        },
    ],
    "taiyang": [
        {
            "hostPalace": "命宫",
            "meeting": None,
            "meetWith": None,
            "brightness": "落陷（酉戌亥子）",
            "condition": "太阳坐命宫且落陷（酉戌亥子）",
            "affects": "命宫（自身、早年、父缘）",
            "effect": "操劳、早年辛劳或父缘弱，须看三方有无解救。",
        },
        {
            "hostPalace": "命宫",
            "meeting": "反背",
            "meetWith": "太阴",
            "condition": "太阳坐命宫，且与太阴成日月反背（分居昼夜两端之典型结构）",
            "affects": "命宫、父母宫、田宅等相关宫",
            "effect": "倪师：多离祖、在外发展。",
        },
    ],
    "wuqu": [
        {
            "hostPalace": "命宫",
            "meeting": "同宫或三方四正",
            "meetWith": "擎羊、陀罗、火星、铃星",
            "condition": "武曲坐命宫，且羊陀火铃之一（或同会）出现在命宫本宫，或命宫的三方四正内",
            "affects": "命宫及其三方四正（命、财帛、官禄、迁移）所主人事——不是「武曲要同时坐满这些宫」",
            "effect": "武曲刚金再叠加刑煞火铃，刚上加煞，须防意外刑伤与人际冲撞。",
        },
        {
            "hostPalace": "财帛宫",
            "meeting": "同宫或三方四正",
            "meetWith": "武曲化禄，或禄存",
            "condition": "武曲坐财帛宫，且武曲化禄，或禄存在财帛本宫/其三方四正",
            "affects": "财帛宫及其三方四正所主财源",
            "effect": "财源稳、进财有术。",
        },
    ],
    "tiantong": [
        {
            "hostPalace": None,
            "meeting": None,
            "meetWith": "天同化忌",
            "condition": "天同化忌（天同落在何宫，即在何宫论）",
            "affects": "天同所坐之宫",
            "effect": "福转忧，情绪与健康牵绊加重。",
        },
    ],
    "lianzhen": [
        {
            "hostPalace": "命宫",
            "meeting": "同宫",
            "meetWith": "贪狼",
            "condition": "廉贞与贪狼同坐命宫",
            "affects": "命宫，并旁及子女、交友等桃花相关宫",
            "effect": "桃花与才艺并显，须防滥情与是非。",
        },
        {
            "hostPalace": None,
            "meeting": None,
            "meetWith": "廉贞化忌",
            "condition": "廉贞化忌（落何宫论何宫）",
            "affects": "廉贞所坐之宫",
            "effect": "官非、血光、人际纠葛机率升高。",
        },
    ],
    "tianfu": [
        {
            "hostPalace": "命宫",
            "meeting": "同宫或三方四正",
            "meetWith": "紫微",
            "condition": "天府坐命宫，且紫微与天府同宫，或在命宫三方四正相会",
            "affects": "命、财帛、官禄、迁移",
            "effect": "紫府朝垣，贵而能守。",
        },
    ],
    "taiyin": [
        {
            "hostPalace": "命宫",
            "meeting": None,
            "meetWith": "太阴化忌，或太阴落陷",
            "condition": "太阴坐命宫，且化忌或落陷",
            "affects": "命宫，并常波及田宅、父母（富荫、母缘）",
            "effect": "心情郁闷、房产母缘不顺。",
        },
    ],
    "tanlang": [
        {
            "hostPalace": "命宫",
            "meeting": "同宫或三方四正",
            "meetWith": "火星、铃星",
            "condition": "贪狼坐命宫，且火铃在命宫本宫或命宫三方四正",
            "affects": "命宫（亦常连看财帛、官禄之起伏）",
            "effect": "贪火蔡象：可主突发横财，亦主突发风波。",
        },
        {
            "hostPalace": "命宫",
            "meeting": "同宫",
            "meetWith": "地空、地劫",
            "condition": "贪狼坐命宫且与空劫同宫",
            "affects": "命宫",
            "effect": "欲望转向宗教哲学，可成清格。",
        },
    ],
    "jumen": [
        {
            "hostPalace": "命宫",
            "meeting": "同宫",
            "meetWith": "太阳",
            "brightness": "庙旺",
            "condition": "巨门与太阳同坐命宫，且组合庙旺",
            "affects": "命宫（口才、名望）",
            "effect": "巨日同宫，口才扬名。",
        },
        {
            "hostPalace": None,
            "meeting": "同宫及对宫波及",
            "meetWith": "巨门化忌",
            "condition": "巨门化忌（巨门落何宫，何宫是非显；对宫人事亦常被口舌波及）",
            "affects": "巨门所坐宫，以及对宫",
            "effect": "是非显著，沟通障碍；对宫人事亦受口舌波及。",
        },
    ],
    "tianliang": [
        {
            "hostPalace": None,
            "meeting": None,
            "meetWith": "天梁化禄",
            "condition": "天梁化禄（落何宫论何宫）",
            "affects": "天梁所坐之宫",
            "effect": "清贵得禄，荫中有财。",
        },
        {
            "hostPalace": None,
            "meeting": "同宫或三方四正",
            "meetWith": "煞星",
            "condition": "天梁所在宫或其三方四正见煞，仍先看天梁解厄之性",
            "affects": "天梁所坐宫及其三方四正",
            "effect": "天梁有解厄性，可减轻同会煞忌之力（非完全无事）。",
        },
    ],
    "qisha": [
        {
            "hostPalace": "命宫",
            "meeting": "同宫",
            "meetWith": "紫微",
            "condition": "七杀与紫微同坐命宫",
            "affects": "命宫、官禄宫（权柄）",
            "effect": "紫杀掌权，权威显著。",
        },
        {
            "hostPalace": "命宫",
            "meeting": None,
            "meetWith": None,
            "brightness": "独坐且庙旺",
            "condition": "七杀独坐命宫且入庙旺",
            "affects": "命宫",
            "effect": "将星得地，外权外成就可期（仍须看辅佐）。",
        },
    ],
    "pojun": [
        {
            "hostPalace": "财帛宫",
            "meeting": None,
            "meetWith": None,
            "condition": "破军坐财帛宫",
            "affects": "财帛宫",
            "effect": "倪师：宜专业技术走天下，非坐办公室死薪。",
        },
    ],
    "zuofu": [
        {
            "hostPalace": "命宫",
            "meeting": "同宫或三方四正",
            "meetWith": "紫微",
            "condition": "左辅坐命宫（或在命宫三方四正）会紫微，或紫微在命而辅来会",
            "affects": "命宫及其三方四正",
            "effect": "帝星得辅，名位稳。",
        },
    ],
    "tiankui": [
        {
            "hostPalace": None,
            "meeting": "夹或会",
            "meetWith": "天钺",
            "condition": "天魁与天钺夹命或三方四正相会",
            "affects": "所夹/所会之宫的三方四正人事（常以命盘贵人论）",
            "effect": "贵人完足，科甲机运增。",
        },
    ],
    "qingyang": [
        {
            "hostPalace": "命宫",
            "meeting": None,
            "meetWith": None,
            "brightness": "落陷",
            "condition": "擎羊坐命宫且落陷",
            "affects": "命宫，以及身体刑伤之象",
            "effect": "防金创、车祸、手术。",
        },
        {
            "hostPalace": "疾厄宫",
            "meeting": None,
            "meetWith": None,
            "condition": "擎羊坐疾厄宫（举例：疾厄在寅）",
            "affects": "疾厄所落地支之脏腑体位（寅则肺与右足等）",
            "effect": "倪师：煞入疾厄须合地支论器官。",
        },
    ],
    "tuoluo": [
        {
            "hostPalace": "疾厄宫",
            "meeting": None,
            "meetWith": None,
            "brightness": "落陷",
            "condition": "陀罗落陷且坐疾厄宫",
            "affects": "疾厄所落地支对应器官",
            "effect": "倪师：如寅宫论肺与右脚等。",
        },
    ],
    "huoxing": [
        {
            "hostPalace": "命宫",
            "meeting": "同宫",
            "meetWith": "贪狼",
            "brightness": "庙旺",
            "condition": "火星与贪狼同坐命宫且庙旺",
            "affects": "命宫，并常连看财帛、官禄起伏",
            "effect": "横发之象，亦须防横祸。",
        },
        {
            "hostPalace": "田宅宫",
            "meeting": None,
            "meetWith": None,
            "condition": "火星坐田宅宫",
            "affects": "田宅宫（住宅、产业）",
            "effect": "主火厄、电路火灾之象（作化解参考）。",
        },
    ],
    "dikong": [
        {
            "hostPalace": "命宫",
            "meeting": "同宫",
            "meetWith": "贪狼",
            "condition": "地空与贪狼同坐命宫",
            "affects": "命宫",
            "effect": "欲望转空门，可成清修格。",
        },
    ],
    "lucun": [
        {
            "hostPalace": "命宫",
            "meeting": "夹",
            "meetWith": "擎羊、陀罗（禄存两侧）",
            "condition": "禄存坐命宫（羊陀必夹禄，此为结构延伸）",
            "affects": "命宫及两侧夹宫压力",
            "effect": "财禄在身，亦须应对刑滞压力。",
        },
    ],
}


def main():
    data = json.loads(PATH.read_text(encoding="utf-8"))
    data["conditionalGlossary"] = GLOSSARY
    for star in data["stars"]:
        sid = star["id"]
        if sid in CLARIFIED:
            star["conditionalEffects"] = CLARIFIED[sid]
        else:
            # keep empty or existing but ensure fields if any leftover vague ones
            star["conditionalEffects"] = star.get("conditionalEffects") or []
    PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    n = sum(len(s.get("conditionalEffects") or []) for s in data["stars"])
    print(f"clarified conditionals={n}")


if __name__ == "__main__":
    main()
