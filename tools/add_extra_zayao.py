# -*- coding: utf-8 -*-
"""补常见但原表未收之杂曜：破碎、旬空、大耗、蜚廉、天厨、天巫。

同步 stars.json / nav.json / calculation.json；已存在同 id 则跳过。
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# 复用既有工厂
from add_missing_zayao import (  # noqa: E402
    PALACES,
    base_map,
    levels_all,
    make_star,
)

STARS = []

# —— 破碎 ——
STARS.append(
    make_star(
        sid="posui",
        name="破碎",
        subgroup="破碎蜚廉",
        element="火",
        polarity="阴",
        role="破碎散失杂曜",
        nature="按五行局安：水二、土五在巳；木三在酉；金四在丑；火六在巳（传本亦有按年支三合安者）。主破碎、散失、器物损、计划中途拆散；力量轻，叠煞忌则显。",
        characteristics=["事易散拆", "器物易损", "须与煞忌同参"],
        brightness={"说明": "杂曜重有无；叠羊陀火铃空劫忌更显"},
        brightness_effects={"庙旺": "破而不尽，尚可收拾。", "落陷": "散失更黏。"},
        palace_base=base_map({
            "_default": "该宫事务易有散拆、半途而废或器物损耗（轻则象征）。",
            "命宫": "人生阶段易有「拆了重来」；处事忌虎头蛇尾。",
            "夫妻宫": "婚姻关系易吵散、分合。",
            "财帛宫": "钱财易散，不宜投机硬碰。",
            "田宅宫": "房产装修易反复拆改，或祖业分割。",
            "官禄宫": "事业项目易中辍、重组。",
            "疾厄宫": "外伤、手术、骨骼皮肉之象须合主星。",
            "子女宫": "子女缘分合或养育中断感。",
            "交友宫": "朋友聚散快，合作易散伙。",
        }),
        bright_levels=levels_all("破中可整。", "略有散意。", "散失明显。"),
        aspect_override={
            "财帛宫": ["财禄"],
            "田宅宫": ["田宅"],
            "官禄宫": ["事业"],
            "夫妻宫": ["婚姻"],
            "疾厄宫": ["健康"],
        },
        sources=["zhishu-quanji"],
    )
)

# —— 蜚廉 ——
STARS.append(
    make_star(
        sid="feilian",
        name="蜚廉",
        subgroup="破碎蜚廉",
        element="火",
        polarity="阳",
        role="是非波动杂曜",
        nature="按年支序安（iztro）：子申、丑酉、寅戌、卯巳、辰午、巳未、午寅、未卯、申辰、酉亥、戌子、亥丑（传本或与天马同位）。主是非、波动、口舌官非苗头；本身轻，叠煞刑忌则显。",
        characteristics=["是非口舌", "事多波动", "忌叠煞刑"],
        brightness={"说明": "杂曜重会照；与煞忌同参"},
        brightness_effects={"庙旺": "动中尚可控。", "落陷": "是非黏人。"},
        palace_base=base_map({
            "_default": "该宫易生是非波折、闲言或突发变动。",
            "命宫": "个性好动好辩，易招口舌。",
            "交友宫": "朋友圈是非多。",
            "官禄宫": "职场谣言、突发调动。",
            "夫妻宫": "婚姻口角、流言。",
            "迁移宫": "外出多生事端，宜慎言。",
            "财帛宫": "钱财因冲动或口舌损耗。",
        }),
        bright_levels=levels_all("波动可疏导。", "偶有是非。", "口舌牵连重。"),
        aspect_override={
            "交友宫": ["人际"],
            "官禄宫": ["事业", "人际"],
            "夫妻宫": ["婚姻"],
            "迁移宫": ["外出", "人际"],
        },
        sources=["zhishu-quanji"],
    )
)

# —— 大耗 ——
STARS.append(
    make_star(
        sid="dahao",
        name="大耗",
        subgroup="耗散",
        element="火",
        polarity="阴",
        role="破耗散财杂曜",
        nature="子午年在未，丑未年在午，寅申年在酉，卯酉年在申，辰戌年在亥，巳亥年在戌（冲太岁之对宫一类取法，传本略异）。主破耗、散财、有出无进；与天虚连论「虚耗」。财帛田宅见煞忌同度更慎。",
        characteristics=["破耗散财", "有出难进", "忌叠虚空煞忌"],
        brightness={"说明": "重宫位主题是否破耗"},
        brightness_effects={"庙旺": "耗而不竭，尚可周转。", "落陷": "破耗加重。"},
        palace_base=base_map({
            "_default": "该宫资源易耗散、维护成本高或「赚了又花」。",
            "命宫": "开销大、难存钱，宜节制冲动消费。",
            "财帛宫": "财来财去，账目易漏；忌投机。",
            "田宅宫": "房产维护、分割、买卖损耗大。",
            "官禄宫": "事业投入大、回报虚，或岗位耗神。",
            "福德宫": "精神内耗、欲望消耗心神。",
            "夫妻宫": "因配偶或婚姻开销大。",
            "交友宫": "因友破财、请客损耗。",
        }),
        bright_levels=levels_all("耗中能止损。", "略有破耗。", "散财明显。"),
        aspect_override={
            "财帛宫": ["财禄"],
            "田宅宫": ["田宅", "财禄"],
            "官禄宫": ["事业", "财禄"],
            "福德宫": ["心境", "财禄"],
        },
        sources=["zhishu-quanji"],
    )
)

# —— 旬空 ——
STARS.append(
    make_star(
        sid="xunkong",
        name="旬空",
        subgroup="空亡",
        element="空",
        polarity="阴",
        role="旬空落空杂曜",
        nature="与截空同属年干空亡双宫：甲己申酉、乙庚午未、丙辛辰巳、丁壬寅卯、戊癸子丑。诸本或分「截空 / 旬空」两星分守两宫（常见取前宫截空、后宫旬空，如甲己截申旬酉）。主落空、不落实、有名无实；忌再叠地空地劫。",
        characteristics=["事易落空", "名实不副", "忌叠空劫"],
        brightness={"说明": "空亡重宫位主题是否被废"},
        brightness_effects={"庙旺": "仍主虚，仅害稍轻。", "落陷": "落空无力重。"},
        palace_base=base_map({
            "_default": "该宫事务易空窗、推延或名存实亡。",
            "命宫": "人生阶段易有空档、志向虚。",
            "财帛宫": "财源不实、账面虚。",
            "官禄宫": "职位虚、计划难落地。",
            "夫妻宫": "婚姻名分在而心空，或婚期拖空。",
            "田宅宫": "房产名实不副。",
            "福德宫": "精神空茫、目标虚。",
        }),
        bright_levels=levels_all("空害较轻。", "略空。", "落空明显。"),
        aspect_override={
            "财帛宫": ["财禄"],
            "官禄宫": ["事业"],
            "夫妻宫": ["婚姻"],
            "福德宫": ["心境"],
        },
        sources=["zhishu-quanji"],
    )
)

# —— 天厨 ——
STARS.append(
    make_star(
        sid="tianchu",
        name="天厨",
        subgroup="天厨天巫",
        element="土",
        polarity="阳",
        role="食禄口福杂曜",
        nature="按年干安（常见表）：甲丁在巳，乙戊辛在午，丙在巳，己在申，庚在寅，壬在酉，癸在亥（传本略异）。主口福、食禄、饮食相关机遇；命财见之宜饮食业，疾厄见之防口腹、消化问题。",
        characteristics=["口福食禄", "饮食缘", "吉看食禄，凶防口腹"],
        brightness={"说明": "杂曜重有无与会禄存、天府"},
        brightness_effects={"庙旺": "食禄口福显。", "落陷": "口福虚或口腹负担。"},
        palace_base=base_map({
            "_default": "该宫带食禄、饮食或「靠嘴/靠餐」的意味。",
            "命宫": "口福好，或适合餐饮、品鉴相关。",
            "财帛宫": "财与饮食业、口碑相关。",
            "官禄宫": "宜餐饮、食品、宴宾、品控岗。",
            "疾厄宫": "注意肠胃、饮食卫生与代谢。",
            "福德宫": "精神享受偏口腹、品味。",
            "交友宫": "以食会友，应酬多。",
            "父母宫": "家中饮食条件或长辈口福。",
        }),
        bright_levels=levels_all("食禄有力。", "略有口福。", "口福虚或伤脾胃。"),
        aspect_override={
            "财帛宫": ["财禄"],
            "官禄宫": ["事业", "财禄"],
            "疾厄宫": ["健康"],
            "福德宫": ["心境"],
        },
        sources=["zhishu-quanji"],
    )
)

# —— 天巫 ——
STARS.append(
    make_star(
        sid="tianwu",
        name="天巫",
        subgroup="天厨天巫",
        element="水",
        polarity="阳",
        role="玄学感应杂曜",
        nature="按生月：正五九在巳，二六十月在申，三七十一在寅，四八十二在亥。主玄学、宗教、感应、非常规技艺；命福见之常对术数、信仰有缘，官禄见之宜研究、咨询、灵性相关业。",
        characteristics=["玄学信仰缘", "感应敏锐", "宜正不宜邪"],
        brightness={"说明": "会华盖、天空、昌曲更显宗教/学术向"},
        brightness_effects={"庙旺": "感应正用，可成专研。", "落陷": "易流于虚玄或迷信。"},
        palace_base=base_map({
            "_default": "该宫事务易带玄学、非常规路径或「第六感」成分。",
            "命宫": "人对神秘学、信仰、心理感应有兴趣。",
            "福德宫": "精神世界重信仰或玄思。",
            "官禄宫": "宜研究、咨询、宗教文化、心理相关。",
            "父母宫": "家学或长辈信仰影响。",
            "疾厄宫": "注意神经敏感、心身症；亦可有另类疗愈缘。",
            "交友宫": "交同道、教友、术业中人。",
        }),
        bright_levels=levels_all("玄缘正用。", "略有感应。", "虚玄或执迷。"),
        aspect_override={
            "命宫": ["性情", "学业"],
            "福德宫": ["心境", "学业"],
            "官禄宫": ["事业", "学业"],
            "疾厄宫": ["健康", "心境"],
        },
        sources=["zhishu-quanji"],
    )
)

CALC_ROW = {
    "星组": "破碎蜚廉大耗旬空天厨天巫",
    "含有的星星": "破碎、蜚廉、大耗、旬空、天厨、天巫",
    "核心输入参数": "五行局 / 年支三合 / 冲岁 / 年干空亡双宫 / 年干 / 年支三合",
}

CALC_GROUP = {
    "id": "破碎蜚廉大耗旬空天厨天巫",
    "stars": ["破碎", "蜚廉", "大耗", "旬空", "天厨", "天巫"],
    "coreInputs": "五行局、年支、年干",
    "method": [
        {
            "name": "安破碎",
            "detail": "按五行局：水二、土五在巳；木三在酉；金四在丑；火六在巳。",
        },
        {
            "name": "安蜚廉",
            "detail": "按年支序（iztro）：子申、丑酉、寅戌、卯巳、辰午、巳未、午寅、未卯、申辰、酉亥、戌子、亥丑。传本或与天马同位，本引擎从年支序表。",
        },
        {
            "name": "安大耗",
            "detail": "子午年未，丑未年午，寅申年酉，卯酉年申，辰戌年亥，巳亥年戌。",
        },
        {
            "name": "安旬空",
            "detail": "与截空同表之空亡双宫，取后一宫为旬空（甲己酉，乙庚未，丙辛巳，丁壬卯，戊癸丑）；前一宫为截空。",
        },
        {
            "name": "安天厨",
            "detail": "甲丁巳，乙戊辛午，丙子，己申，庚寅，壬酉，癸亥。",
        },
        {
            "name": "安天巫",
            "detail": "按生月：正五九巳，二六十月申，三七十一寅，四八十二亥。",
        },
    ],
    "sources": ["zhishu-quanji"],
}


def refine_jiekong(star: dict) -> bool:
    """截空文案与旬空分星对齐。"""
    if star.get("id") != "jiekong":
        return False
    star["nature"] = (
        "按年干取空亡双宫之前一宫：甲己申、乙庚午、丙辛辰、丁壬寅、戊癸子"
        "（后一宫见「旬空」）。主截断、拦路、计划中止；忌再叠空劫。"
    )
    star["characteristics"] = ["事易被截断", "空亡拦路", "忌再叠空劫", "与旬空成对"]
    return True


def main():
    stars_path = ROOT / "data" / "stars.json"
    nav_path = ROOT / "data" / "nav.json"
    calc_path = ROOT / "data" / "calculation.json"

    data = json.loads(stars_path.read_text(encoding="utf-8"))
    existing = {s["id"]: i for i, s in enumerate(data["stars"])}
    added = []
    for st in STARS:
        if st["id"] in existing:
            continue
        data["stars"].append(st)
        added.append(st["id"])
        existing[st["id"]] = len(data["stars"]) - 1

    touched = False
    for s in data["stars"]:
        if refine_jiekong(s):
            touched = True
            break

    data["count"] = len(data["stars"])
    data["orderNote"] = (
        "介绍次序：北斗紫微系 → 南斗天府系 → 六吉 → 六煞 → 禄存 → 四化 → "
        "杂曜（台座、才寿、哭虚、池阁、鸾喜、孤寡、华盖咸池、驿马、刑姚、台辅封诰、"
        "官福、恩贵、空亡阴煞解神伤使、破碎蜚廉耗散、天厨天巫）。"
        "推算分组见 calculation.json。"
    )
    stars_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    zayao_ids = [s["id"] for s in data["stars"] if s.get("group") == "杂曜"]
    try:
        from pypinyin import lazy_pinyin

        def _pk(sid):
            st = next((x for x in data["stars"] if x["id"] == sid), None)
            return "".join(lazy_pinyin(st["name"] if st else sid))

        zayao_ids = sorted(zayao_ids, key=_pk)
    except Exception:
        zayao_ids = sorted(zayao_ids)

    nav = json.loads(nav_path.read_text(encoding="utf-8"))
    for sec in nav["sections"]:
        if sec.get("id") == "zayao":
            sec["starIds"] = zayao_ids
            break
    nav_path.write_text(json.dumps(nav, ensure_ascii=False, indent=2), encoding="utf-8")

    calc = json.loads(calc_path.read_text(encoding="utf-8"))
    have_row = {r["星组"] for r in calc["table"]["rows"]}
    if CALC_ROW["星组"] not in have_row:
        calc["table"]["rows"].append(CALC_ROW)
    # 更新截空组文案，纳入旬空说明
    for row in calc["table"]["rows"]:
        if row.get("星组") == "截空阴煞解神伤使":
            row["含有的星星"] = "截空、旬空（另见下组）、阴煞、解神、天伤、天使"
            row["核心输入参数"] = "年干空亡双宫 / 年支阴煞 / 生月解神；伤使固定仆役与疾厄"
    have_g = {g["id"] for g in calc["groups"]}
    if CALC_GROUP["id"] not in have_g:
        calc["groups"].append(CALC_GROUP)
    for g in calc["groups"]:
        if g.get("id") == "截空阴煞解神伤使":
            for m in g.get("method") or []:
                if m.get("name") == "安截空":
                    m["detail"] = (
                        "甲己申、乙庚午、丙辛辰、丁壬寅、戊癸子（空亡双宫之前一宫；"
                        "后一宫见旬空）。"
                    )
    calc_path.write_text(json.dumps(calc, ensure_ascii=False, indent=2), encoding="utf-8")

    print("added", len(added), added)
    print("jiekong refined", touched)
    print("total stars", data["count"])
    print("nav zayao", len(zayao_ids))


if __name__ == "__main__":
    main()
