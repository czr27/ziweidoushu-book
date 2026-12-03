# -*- coding: utf-8 -*-
"""补齐缺失杂曜（天才、天哭等），结构对齐三台/八座。

写 stars.json，并同步 nav.json / calculation.json。
可重复执行：已存在同 id 则跳过。
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PALACES = [
    "命宫", "兄弟宫", "夫妻宫", "子女宫", "财帛宫", "疾厄宫",
    "迁移宫", "交友宫", "官禄宫", "田宅宫", "福德宫", "父母宫",
]

# 各宫默认面向（杂曜亮度条目用）
DEFAULT_ASPECTS = {
    "命宫": ["性情"],
    "兄弟宫": ["六亲"],
    "夫妻宫": ["婚姻"],
    "子女宫": ["子女"],
    "财帛宫": ["财禄"],
    "疾厄宫": ["健康"],
    "迁移宫": ["外出"],
    "交友宫": ["人际"],
    "官禄宫": ["事业"],
    "田宅宫": ["田宅"],
    "福德宫": ["心境"],
    "父母宫": ["六亲"],
}

NOTES = {
    "relatedPatterns": [],
    "conditionalEffectsNote": (
        "conditions 含 condition / aspects / effect；effect 写人生面向影响，"
        "不用「影响某宫：」前缀。成格总表见 patterns.json。"
    ),
    "sihuaNote": "分宫四化见各宫「本宫四化」；此处为该星参与四化的总性。",
    "palaceDetailNote": (
        "各宫 brightnessByLevel 为无条件时庙/平/陷面向影响；"
        "sihua 为该星化入该宫时的面向影响（古籍/倪师按宫而异）。"
    ),
}

EMPTY_SIHUA = {"化禄": None, "化权": None, "化科": None, "化忌": None}


def B(miao, ping, xian, aspects):
    a = list(aspects)
    return {
        "庙旺": {"aspects": a, "effect": miao},
        "平常": {"aspects": a, "effect": ping},
        "落陷": {"aspects": a, "effect": xian},
    }


def palace_block(palace, base_effect, brightness):
    return {
        "palace": palace,
        "effect": base_effect,
        "conditions": [],
        "brightnessByLevel": brightness,
    }


def make_star(
    *,
    sid,
    name,
    subgroup,
    element,
    polarity,
    role,
    nature,
    characteristics,
    brightness,
    brightness_effects,
    palace_base,  # dict palace -> base effect str
    bright_levels,  # dict palace -> B(...) or (miao,ping,xian) with DEFAULT_ASPECTS
    sources,
    aspect_override=None,
):
    pe = []
    for p in PALACES:
        asp = (aspect_override or {}).get(p) or DEFAULT_ASPECTS[p]
        bl = bright_levels.get(p)
        if isinstance(bl, tuple) and len(bl) == 3:
            bl = B(bl[0], bl[1], bl[2], asp)
        elif bl is None:
            # fallback：用全局三档文案
            g = bright_levels.get("_all")
            if isinstance(g, tuple):
                bl = B(g[0], g[1], g[2], asp)
            else:
                bl = g
        pe.append(palace_block(p, palace_base[p], bl))
    return {
        "id": sid,
        "name": name,
        "group": "杂曜",
        "subgroup": subgroup,
        "element": element,
        "polarity": polarity,
        "role": role,
        "nature": nature,
        "characteristics": list(characteristics),
        "brightness": brightness,
        "brightnessEffects": brightness_effects,
        "palaceEffects": pe,
        "sihua": dict(EMPTY_SIHUA),
        "sources": list(sources),
        **NOTES,
    }


def base_map(template: dict) -> dict:
    """template 可含 _default；各宫可覆盖。"""
    d = template.get("_default", "")
    return {p: template.get(p, d) for p in PALACES}


def levels_all(miao, ping, xian):
    return {"_all": (miao, ping, xian)}


# ---------------------------------------------------------------------------
# 星曜定义
# ---------------------------------------------------------------------------

STARS = []

# —— 天才 / 天寿 ——
STARS.append(
    make_star(
        sid="tiancai",
        name="天才",
        subgroup="才寿",
        element="木",
        polarity="阴",
        role="才艺聪慧杂曜",
        nature="由命宫起子顺数至生年地支安之。主聪明、领悟、才艺，象「小天机」；喜会天机、昌曲、龙池凤阁，忌流于轻薄。",
        characteristics=["领悟快、善学艺", "才气外显，偶带恃才", "喜与天机、昌曲同度"],
        brightness={"庙": ["寅", "卯", "巳"], "旺": ["子", "午", "亥"], "平和": ["丑", "未", "申", "酉"], "落陷": ["辰", "戌"]},
        brightness_effects={"庙旺": "才智外发，学艺易成。", "落陷": "小聪明多，专精不足或轻薄。"},
        palace_base=base_map({
            "_default": "增强该宫事务之才艺、领悟与机变意味。",
            "命宫": "人聪明、反应快，宜技术艺文；亦易自负。",
            "兄弟宫": "手足聪慧或多才，互助偏智谋。",
            "夫妻宫": "配偶机敏多才，沟通偏智性。",
            "子女宫": "子女领悟高，宜启发教育。",
            "财帛宫": "财来自技能、信息、创意。",
            "疾厄宫": "注意神经、思虑过劳。",
            "迁移宫": "外出靠才艺人脉，适合学习进修。",
            "交友宫": "交才艺、技术型朋友。",
            "官禄宫": "宜策划、技艺、教研、幕僚。",
            "田宅宫": "置产决策多思量，或爱弄设计装修。",
            "福德宫": "精神好学，内心话多。",
            "父母宫": "父母聪慧或学历缘；文书助力。",
        }),
        bright_levels=levels_all("才智得用，学艺成器。", "有小聪明。", "浮慧或才不落实。"),
        aspect_override={
            "命宫": ["性情", "学业"],
            "官禄宫": ["事业", "学业"],
            "福德宫": ["心境", "学业"],
            "父母宫": ["六亲", "学业"],
            "财帛宫": ["财禄", "学业"],
        },
        sources=["zhishu-quanshu", "zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="tianshou",
        name="天寿",
        subgroup="才寿",
        element="土",
        polarity="阳",
        role="寿元沉稳杂曜",
        nature="由身宫起子顺数至生年地支安之。主沉稳、耐性、寿元；喜躔辰戌丑未，命疾见之常主灾病可化。与天梁同度则多「九死一生而得救」之象。",
        characteristics=["沉稳、少大喜大怒", "寿元与体质韧性", "六亲宫见之主年龄差距感"],
        brightness={"庙": ["辰", "戌", "丑", "未"], "旺": ["寅", "申", "巳", "亥"], "平和": ["子", "午"], "落陷": ["卯", "酉"]},
        brightness_effects={"庙旺": "沉稳寿厚，灾可化。", "落陷": "寿力减弱，仍看主星。"},
        palace_base=base_map({
            "_default": "该宫人事多一份沉稳、耐耗与「可拖得住」的意味。",
            "命宫": "性格沉、心态稳，宜细水长流。",
            "兄弟宫": "手足年龄差大或缘分细水长流。",
            "夫妻宫": "配偶年龄差常见，婚姻偏耐久。",
            "子女宫": "子女缘晚或年龄跨度大。",
            "财帛宫": "财来得慢而稳，不宜投机。",
            "疾厄宫": "体质耐，大病常有转机；仍须看地支脏腑。",
            "迁移宫": "外出发展宜长期布局。",
            "交友宫": "交稳重、年长友。",
            "官禄宫": "事业耐久，适合长线岗位。",
            "田宅宫": "祖产或房产宜长期持有。",
            "福德宫": "精神安定，少情绪大起大落。",
            "父母宫": "与长辈年龄感、代际跨度明显。",
        }),
        bright_levels=levels_all("沉稳寿厚，事可扛。", "耐力平常。", "韧性不足，易躁或早衰感。"),
        aspect_override={
            "命宫": ["性情", "健康"],
            "疾厄宫": ["健康"],
            "夫妻宫": ["婚姻", "六亲"],
            "福德宫": ["心境", "健康"],
        },
        sources=["zhishu-quanshu", "zhishu-quanji"],
    )
)

# —— 天哭 / 天虚 ——
STARS.append(
    make_star(
        sid="tianku",
        name="天哭",
        subgroup="哭虚",
        element="金",
        polarity="阳",
        role="悲情情绪杂曜",
        nature="午宫起子，逆数至生年地支安之。主悲情、感伤、苦情气质；与天虚为对。六亲宫见之多主伤心流泪，福德见之易悲观。全书：丑卯申较吉，遇禄可显名。",
        characteristics=["苦情、感伤气质", "情绪易下沉", "与天虚对拱/夹加强"],
        brightness={"庙": ["丑", "卯", "申"], "旺": ["巳", "酉", "亥"], "平和": ["寅", "辰", "戌"], "落陷": ["子", "午", "未"]},
        brightness_effects={"庙旺": "悲情可化为艺术敏感或雪中送炭。", "落陷": "情绪拖累更显，须看主星。"},
        palace_base=base_map({
            "_default": "该宫人事易带感伤、不如意或「哭过一场」的体验。",
            "命宫": "气质偏悲情，心思重；吉则艺术敏感，凶则消极。",
            "兄弟宫": "手足缘中易有离合伤感。",
            "夫妻宫": "婚姻易有委屈感、苦情戏成分。",
            "子女宫": "子女缘牵挂多、操心落泪。",
            "财帛宫": "钱上易因情绪或人情破耗。",
            "疾厄宫": "注意情绪病、抑郁倾向与金系呼吸道。",
            "迁移宫": "外出易遇伤感事，或异乡孤寂。",
            "交友宫": "交苦情友，或为友垂泪。",
            "官禄宫": "事业中挫折感强，宜化作动力而非沉溺。",
            "田宅宫": "祖业、家宅变动易牵动情绪。",
            "福德宫": "内心悲观念头多，须主动调心。",
            "父母宫": "父母宫见哭，易因长辈事伤心；全书亦言父母破荡须合全局。",
        }),
        bright_levels=levels_all("悲情有出口，可成敏感与同理。", "偶有伤感。", "情绪下沉，事易哭闹收场。"),
        aspect_override={
            "命宫": ["性情", "心境"],
            "福德宫": ["心境"],
            "疾厄宫": ["健康", "心境"],
            "夫妻宫": ["婚姻", "心境"],
            "父母宫": ["六亲", "心境"],
            "财帛宫": ["财禄", "心境"],
        },
        sources=["zhishu-quanshu", "zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="tianxu",
        name="天虚",
        subgroup="哭虚",
        element="土",
        polarity="阴",
        role="虚耗内耗杂曜",
        nature="午宫起子，顺数至生年地支安之。主虚耗、落空、精神内耗；与天哭为对，与大耗亦有「虚耗」连论。不喜财帛田宅官禄见煞忌同度。",
        characteristics=["计划易落空", "精神内耗、纠结", "吉则大度，凶则消散"],
        brightness={"庙": ["丑", "卯", "申"], "旺": ["巳", "酉", "亥"], "平和": ["寅", "辰", "戌"], "落陷": ["子", "午", "未"]},
        brightness_effects={"庙旺": "虚中有实，可转大度。", "落陷": "落空、内耗加重。"},
        palace_base=base_map({
            "_default": "该宫事务易有「看起来有、落实不足」或精神空耗。",
            "命宫": "外表豁达或内心空虚；吉则大度，凶则悲观消沉。",
            "兄弟宫": "手足助力虚、聚少或名存实亡。",
            "夫妻宫": "婚姻名分在而心累，期待易落空。",
            "子女宫": "子女缘虚、操心多实效少。",
            "财帛宫": "财来财去，账目易虚；忌再加煞忌。",
            "疾厄宫": "虚症、精力不济、慢性消耗。",
            "迁移宫": "外出计划多变卦。",
            "交友宫": "朋友缘虚，或被空头人情拖累。",
            "官禄宫": "职位虚、事倍功半；忌与煞同度。",
            "田宅宫": "房产名实不副，或维护耗神。",
            "福德宫": "精神内耗、想得多成得少。",
            "父母宫": "长辈荫虚，或文书学历名实落差。",
        }),
        bright_levels=levels_all("虚中能转，心态放宽。", "略有落空感。", "内耗落空明显。"),
        aspect_override={
            "命宫": ["性情", "心境"],
            "财帛宫": ["财禄"],
            "官禄宫": ["事业", "名位"],
            "田宅宫": ["田宅", "财禄"],
            "福德宫": ["心境"],
            "疾厄宫": ["健康"],
        },
        sources=["zhishu-quanshu", "zhishu-quanji"],
    )
)

# —— 龙池 / 凤阁 ——
STARS.append(
    make_star(
        sid="longchi",
        name="龙池",
        subgroup="池阁",
        element="水",
        polarity="阳",
        role="才艺文秀杂曜",
        nature="子宫起子顺数至生年地支安之。主文秀、才艺、审美；与凤阁为对，并见昌曲更美。",
        characteristics=["文艺、审美、才情", "与凤阁并见更显"],
        brightness={"说明": "杂曜重有无与会主星、昌曲"},
        brightness_effects={"庙旺": "才艺文秀有力。", "落陷": "才情虚浮。"},
        palace_base=base_map({
            "_default": "该宫带文秀、才艺或审美品味。",
            "命宫": "人有才情品味，宜艺文设计。",
            "官禄宫": "宜文化、设计、礼仪、公关岗。",
            "福德宫": "精神生活重美感。",
            "夫妻宫": "配偶有才艺或重仪式感。",
        }),
        bright_levels=levels_all("才艺文秀显。", "略有品味。", "才情不落实。"),
        aspect_override={"命宫": ["性情", "学业"], "官禄宫": ["事业", "学业"], "福德宫": ["心境", "学业"]},
        sources=["zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="fengge",
        name="凤阁",
        subgroup="池阁",
        element="土",
        polarity="阴",
        role="才艺文秀杂曜",
        nature="戌宫起子逆数至生年地支安之。主风雅、气度、才艺门面；与龙池为对。",
        characteristics=["风雅气度", "与龙池同为增才艺之杂曜"],
        brightness={"说明": "同龙池"},
        brightness_effects={"庙旺": "气度才艺显。", "落陷": "虚雅。"},
        palace_base=base_map({
            "_default": "该宫带风雅、体面与才艺门面。",
            "命宫": "气质文雅，重面子与品味。",
            "官禄宫": "宜形象、礼仪、文化岗。",
            "田宅宫": "宅第重布置门面。",
        }),
        bright_levels=levels_all("风雅门面有力。", "略有气度。", "虚雅不实。"),
        sources=["zhishu-quanji"],
    )
)

# —— 红鸾 / 天喜 ——
STARS.append(
    make_star(
        sid="hongluan",
        name="红鸾",
        subgroup="鸾喜",
        element="水",
        polarity="阴",
        role="喜庆桃花杂曜",
        nature="卯宫起子逆数至生年地支安之。主喜庆、婚恋、热闹；与天喜相对。流年逢之常主喜事，亦主桃花。",
        characteristics=["喜庆、婚姻机会", "桃花、应酬热闹"],
        brightness={"说明": "重流年与三方主星"},
        brightness_effects={"庙旺": "喜事、桃花显。", "落陷": "虚喜或桃花是非。"},
        palace_base=base_map({
            "_default": "该宫易有喜庆、应酬或情感波动。",
            "命宫": "人缘好、喜热闹，婚恋机会多。",
            "夫妻宫": "婚姻缘显，易有婚礼喜事象。",
            "交友宫": "交际广，异性缘或应酬多。",
            "福德宫": "精神好热闹，情感戏多。",
        }),
        bright_levels=levels_all("喜庆桃花有成。", "偶有应酬喜事。", "虚喜或情扰。"),
        aspect_override={
            "命宫": ["性情", "婚姻"],
            "夫妻宫": ["婚姻"],
            "交友宫": ["人际", "婚姻"],
            "福德宫": ["心境", "婚姻"],
        },
        sources=["zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="tianxi",
        name="天喜",
        subgroup="鸾喜",
        element="水",
        polarity="阳",
        role="喜庆对星杂曜",
        nature="与红鸾相对安之（红鸾对宫即天喜）。主喜庆、开朗、人缘；婚喜、开业、得子之象常看鸾喜。",
        characteristics=["开朗喜庆", "与红鸾为对"],
        brightness={"说明": "同红鸾"},
        brightness_effects={"庙旺": "喜气人缘显。", "落陷": "空喜。"},
        palace_base=base_map({
            "_default": "该宫带喜气、开心事或公开庆祝意味。",
            "命宫": "性格开朗，人缘佳。",
            "子女宫": "得子、子女喜事机会。",
            "官禄宫": "升迁开业等公开喜讯象。",
        }),
        bright_levels=levels_all("喜气落实。", "略有喜象。", "空喜不实。"),
        aspect_override={"命宫": ["性情", "人际"], "夫妻宫": ["婚姻"], "子女宫": ["子女"], "官禄宫": ["事业", "名位"]},
        sources=["zhishu-quanji"],
    )
)

# —— 孤辰 / 寡宿 ——
STARS.append(
    make_star(
        sid="guchen",
        name="孤辰",
        subgroup="孤寡",
        element="火",
        polarity="阳",
        role="孤独隔阂杂曜",
        nature="寅卯辰年在巳，巳午未年在申，申酉戌年在亥，亥子丑年在寅。主孤独、不合群；男命尤重，与寡宿为对。",
        characteristics=["孤独、自主", "六亲缘淡", "宜修行艺术单干"],
        brightness={"说明": "重宫位与主星，忌再叠煞忌"},
        brightness_effects={"庙旺": "能独处成事。", "落陷": "孤寂隔阂加重。"},
        palace_base=base_map({
            "_default": "该宫人事易有隔阂、少伴、自立色彩。",
            "命宫": "性喜独处，不善凑热闹；吉则独立，凶则孤僻。",
            "夫妻宫": "婚姻聚少、晚婚或精神隔阂。",
            "兄弟宫": "手足缘薄。",
            "交友宫": "朋友少而精，或难深交。",
            "福德宫": "精神世界自我，少依赖。",
        }),
        bright_levels=levels_all("独处有成。", "略孤。", "隔阂孤寂显。"),
        aspect_override={"命宫": ["性情"], "夫妻宫": ["婚姻"], "交友宫": ["人际"], "福德宫": ["心境"]},
        sources=["zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="guasu",
        name="寡宿",
        subgroup="孤寡",
        element="火",
        polarity="阴",
        role="寡合清冷杂曜",
        nature="寅卯辰年在丑，巳午未年在辰，申酉戌年在未，亥子丑年在戌。主寡合、清冷；女命尤重，与孤辰为对。",
        characteristics=["寡合、清冷", "女命婚姻宜细看", "宜清贵自律"],
        brightness={"说明": "同孤辰"},
        brightness_effects={"庙旺": "清冷自律。", "落陷": "寡合加重。"},
        palace_base=base_map({
            "_default": "该宫易清冷、少热闹、关系淡。",
            "命宫": "气质清冷，圈子小。",
            "夫妻宫": "婚姻冷淡或分居象，须合主星。",
            "子女宫": "子女缘薄或管教疏离。",
            "福德宫": "精神清苦自律。",
        }),
        bright_levels=levels_all("清冷有守。", "略寡合。", "关系冷清。"),
        sources=["zhishu-quanji"],
    )
)

# —— 华盖 / 咸池 / 天空 / 天马 ——
STARS.append(
    make_star(
        sid="huagai",
        name="华盖",
        subgroup="华盖咸池",
        element="辰土",
        polarity="阴",
        role="艺术宗教杂曜",
        nature="寅午戌年在戌，亥卯未年在未，申子辰年在辰，巳酉丑年在丑。主宗教、艺术、孤高；命逢华盖宜艺文玄学。",
        characteristics=["艺文宗教缘", "孤高清奇", "思想非常人"],
        brightness={"说明": "重会主星；文昌曲会更美"},
        brightness_effects={"庙旺": "艺文宗教有成。", "落陷": "孤僻玄虚。"},
        palace_base=base_map({
            "_default": "该宫带艺术、信仰或清高色彩。",
            "命宫": "思想独特，宜艺文、设计、宗教哲学。",
            "福德宫": "精神世界丰富，好玄好艺。",
            "官禄宫": "宜文化、宗教、艺术职。",
        }),
        bright_levels=levels_all("艺文信仰有成。", "略带清奇。", "玄虚不落地。"),
        aspect_override={"命宫": ["性情", "学业"], "福德宫": ["心境", "学业"], "官禄宫": ["事业", "学业"]},
        sources=["zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="xianchi",
        name="咸池",
        subgroup="华盖咸池",
        element="水",
        polarity="阳",
        role="桃花欲望杂曜",
        nature="寅午戌年在卯，亥卯未年在子，申子辰年在酉，巳酉丑年在午。主桃花、欲望、魅力；亦称「浴盆」，情感纠葛须慎。",
        characteristics=["异性缘、魅力", "欲望与应酬", "忌再叠煞忌桃花"],
        brightness={"说明": "重宫位；夫妻福德交友尤显"},
        brightness_effects={"庙旺": "魅力桃花可用。", "落陷": "情欲是非。"},
        palace_base=base_map({
            "_default": "该宫易涉情感魅力、欲望或应酬场合。",
            "命宫": "个人魅力强，异性缘显。",
            "夫妻宫": "婚姻桃花多，须防纠缠。",
            "交友宫": "社交场异性缘、应酬酒色。",
            "福德宫": "精神重感官享受。",
        }),
        bright_levels=levels_all("魅力得体。", "略有桃花。", "情欲是非。"),
        aspect_override={"命宫": ["性情", "婚姻"], "夫妻宫": ["婚姻"], "交友宫": ["人际", "婚姻"], "福德宫": ["心境"]},
        sources=["zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="tiankong",
        name="天空",
        subgroup="空耗",
        element="火",
        polarity="阳",
        role="空虚落空杂曜",
        nature="生年支起亥顺数至生年支对宫安之（诸本或从亥起子顺至年支）。主空虚、理想化、计划落空；与地空不同，偏「想得多、落实少」。",
        characteristics=["理想化", "事易落空", "宜哲学艺术不宜投机"],
        brightness={"说明": "忌财官田宅叠煞忌"},
        brightness_effects={"庙旺": "理想可成空灵艺术。", "落陷": "落空更显。"},
        palace_base=base_map({
            "_default": "该宫事务易落空、名实不副或理想过高。",
            "命宫": "想得多，实践要盯落地。",
            "财帛宫": "财上易空，忌投机。",
            "官禄宫": "职位理想化，成果虚。",
            "福德宫": "精神空想多。",
        }),
        bright_levels=levels_all("空灵有意境。", "略虚。", "落空明显。"),
        aspect_override={"财帛宫": ["财禄"], "官禄宫": ["事业", "名位"], "福德宫": ["心境"]},
        sources=["zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="tianma",
        name="天马",
        subgroup="驿马",
        element="火",
        polarity="阳",
        role="驿马变动杂曜",
        nature="寅午戌马在申，申子辰马在寅，巳酉丑马在亥，亥卯未马在巳。主走动、迁移、事业活动力；喜会禄（禄马交驰），忌叠煞空。",
        characteristics=["好动、外出", "事业活动力", "禄马交驰为美"],
        brightness={"说明": "重与禄存/化禄会照"},
        brightness_effects={"庙旺": "动中得利。", "落陷": "奔波无功。"},
        palace_base=base_map({
            "_default": "该宫事务多走动、变迁、外勤色彩。",
            "命宫": "人好动，不宜死守一地。",
            "迁移宫": "外出频繁，适合外派差旅。",
            "财帛宫": "财在动中求，忌守株。",
            "官禄宫": "事业多跑动、外勤、变动。",
            "交友宫": "朋友缘在活动交际中。",
        }),
        bright_levels=levels_all("动中有获。", "常走动。", "奔波劳碌。"),
        aspect_override={
            "命宫": ["性情", "外出"],
            "迁移宫": ["外出"],
            "财帛宫": ["财禄", "外出"],
            "官禄宫": ["事业", "外出"],
        },
        sources=["zhishu-quanji", "ni-tianji"],
    )
)

# —— 天姚 / 天刑 ——
STARS.append(
    make_star(
        sid="tianyao",
        name="天姚",
        subgroup="刑姚",
        element="水",
        polarity="阴",
        role="风流媚好杂曜",
        nature="丑宫起正月顺数至生月安之。主风流、魅丽、酒色娱乐；命逢天姚人缘媚，亦主应酬场合。",
        characteristics=["魅力、风流", "酒色娱乐缘", "忌叠咸池红鸾过重"],
        brightness={"说明": "重宫位与桃花组合"},
        brightness_effects={"庙旺": "魅力得用。", "落陷": "酒色是非。"},
        palace_base=base_map({
            "_default": "该宫易带魅力、应酬或感情戏。",
            "命宫": "容仪佳、擅交际。",
            "夫妻宫": "配偶有魅力，婚姻风流戏多。",
            "交友宫": "应酬场、异性缘。",
            "福德宫": "精神好娱乐享受。",
        }),
        bright_levels=levels_all("魅力得体。", "略风流。", "酒色纠缠。"),
        aspect_override={"命宫": ["性情", "人际"], "夫妻宫": ["婚姻"], "交友宫": ["人际", "婚姻"]},
        sources=["zhishu-quanshu", "zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="tianxing",
        name="天刑",
        subgroup="刑姚",
        element="火",
        polarity="阳",
        role="刑伤规矩杂曜",
        nature="酉宫起正月顺数至生月安之。主刑伤、手术、法律规矩、严肃刚烈；亦主军警司法缘。",
        characteristics=["刚肃、讲规矩", "刑伤手术象", "宜公职纪律岗"],
        brightness={"说明": "忌再叠煞忌刑"},
        brightness_effects={"庙旺": "纪律成事。", "落陷": "刑伤官非风险。"},
        palace_base=base_map({
            "_default": "该宫事务带规矩、压力、刑伤或纪律色彩。",
            "命宫": "性格刚、自律或好争理。",
            "疾厄宫": "注意手术、外伤、炎症。",
            "官禄宫": "宜军警司法、纪检、技术规范岗。",
            "夫妻宫": "婚姻严肃、争执或分合干脆。",
        }),
        bright_levels=levels_all("纪律成器。", "略严。", "刑伤官非忧。"),
        aspect_override={"命宫": ["性情"], "疾厄宫": ["健康"], "官禄宫": ["事业"], "夫妻宫": ["婚姻"]},
        sources=["zhishu-quanshu", "zhishu-quanji"],
    )
)

# —— 台辅 / 封诰 ——
STARS.append(
    make_star(
        sid="taifu",
        name="台辅",
        subgroup="台辅封诰",
        element="土",
        polarity="阳",
        role="辅佐名位杂曜",
        nature="午宫起子顺数至生时安之。主辅佐、幕僚、名位助力；与封诰常并参。",
        characteristics=["辅佐贵人", "幕僚参谋象"],
        brightness={"说明": "杂曜重有无与会官禄主星"},
        brightness_effects={"庙旺": "辅佐有力。", "落陷": "虚名辅助。"},
        palace_base=base_map({
            "_default": "该宫易得辅助、名位旁衬。",
            "命宫": "人宜做副手、参谋亦可得名。",
            "官禄宫": "事业上易得上司提携或任副职要津。",
            "交友宫": "贵人型朋友。",
        }),
        bright_levels=levels_all("辅佐得力。", "略有助力。", "虚辅。"),
        aspect_override={"命宫": ["名位", "事业"], "官禄宫": ["事业", "名位"], "交友宫": ["人际", "名位"]},
        sources=["zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="fenggao",
        name="封诰",
        subgroup="台辅封诰",
        element="土",
        polarity="阴",
        role="封赠名诰杂曜",
        nature="寅宫起子顺数至生时安之。主封赠、名誉文书、女性封诰之象；与台辅为类。",
        characteristics=["名誉封赠", "文书名诰"],
        brightness={"说明": "同台辅"},
        brightness_effects={"庙旺": "名诰有实。", "落陷": "虚名。"},
        palace_base=base_map({
            "_default": "该宫带名誉、文书封赠意味。",
            "命宫": "重名誉体面。",
            "父母宫": "父母或长辈名誉文书缘。",
            "官禄宫": "职衔、证书、封赠象。",
        }),
        bright_levels=levels_all("名诰落实。", "略有名。", "虚名。"),
        sources=["zhishu-quanji"],
    )
)

# —— 天官 / 天福 ——
STARS.append(
    make_star(
        sid="tianguan",
        name="天官",
        subgroup="官福",
        element="土",
        polarity="阳",
        role="官贵杂曜",
        nature="按生年干安：甲年未，乙年辰，丙年巳，丁年寅，戊年卯，己年酉，庚年亥，辛年酉，壬年戌，癸年午（诸本略异，宜与所用传本一致）。主官贵、考试公职缘；喜会太阳。",
        characteristics=["官贵、考试", "公职缘", "喜会太阳"],
        brightness={"说明": "重与官禄主星、太阳会照"},
        brightness_effects={"庙旺": "官贵显。", "落陷": "官贵虚。"},
        palace_base=base_map({
            "_default": "该宫带官贵、公职或考试名分。",
            "命宫": "宜公职、管理、考试晋身。",
            "官禄宫": "事业偏官方、体制内。",
            "父母宫": "父母贵或学历公职荫。",
        }),
        bright_levels=levels_all("官贵有力。", "略有官缘。", "官贵不实。"),
        aspect_override={"命宫": ["名位", "事业"], "官禄宫": ["事业", "名位"], "父母宫": ["六亲", "学业"]},
        sources=["zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="tianfuza",
        name="天福",
        subgroup="官福",
        element="土",
        polarity="阳",
        role="福泽杂曜",
        nature="按生年干安：甲年酉，乙年申，丙年子，丁年亥，戊年卯，己年寅，庚年午，辛年巳，壬年午，癸年巳（传本或异）。主福泽、享福、衣食；喜会天同。非南斗「天府」。",
        characteristics=["福泽衣食", "享福气质", "喜会天同"],
        brightness={"说明": "重福德命宫"},
        brightness_effects={"庙旺": "福泽显。", "落陷": "福薄须自强。"},
        palace_base=base_map({
            "_default": "该宫带福气、享托或衣食无忧意味。",
            "命宫": "人较有福相，衣食不缺。",
            "福德宫": "精神享福，生活情趣。",
            "财帛宫": "财禄有福托。",
            "田宅宫": "住得舒适。",
        }),
        bright_levels=levels_all("福泽落实。", "略有福。", "福力弱。"),
        aspect_override={"命宫": ["性情", "财禄"], "福德宫": ["心境"], "财帛宫": ["财禄"], "田宅宫": ["田宅"]},
        sources=["zhishu-quanji"],
    )
)

# —— 恩光 / 天贵 ——
STARS.append(
    make_star(
        sid="enguang",
        name="恩光",
        subgroup="恩贵",
        element="火",
        polarity="阳",
        role="恩荫贵人杂曜",
        nature="由文昌宫起，顺数农历生日再退一步安之。主贵人提拔、恩荫、考试文书之光。",
        characteristics=["贵人提携", "考试文书光"],
        brightness={"说明": "会昌曲更美"},
        brightness_effects={"庙旺": "恩光显。", "落陷": "恩迟。"},
        palace_base=base_map({
            "_default": "该宫易得提携、表彰或文书之光。",
            "命宫": "易得长辈上司赏识。",
            "官禄宫": "升迁表彰机会。",
            "父母宫": "长辈荫、学历光。",
        }),
        bright_levels=levels_all("恩提有力。", "偶有赏识。", "恩光虚。"),
        aspect_override={"命宫": ["人际", "名位"], "官禄宫": ["事业", "名位"], "父母宫": ["六亲", "学业"]},
        sources=["zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="tiangui",
        name="天贵",
        subgroup="恩贵",
        element="土",
        polarity="阳",
        role="贵人杂曜",
        nature="由文曲宫起，顺数农历生日再退一步安之。主贵人、体面、考试；与恩光为类。",
        characteristics=["贵人缘", "体面考试"],
        brightness={"说明": "同恩光"},
        brightness_effects={"庙旺": "贵气显。", "落陷": "贵人迟。"},
        palace_base=base_map({
            "_default": "该宫带贵人、体面意味。",
            "命宫": "人缘贵气，考试较顺。",
            "交友宫": "交贵友。",
            "官禄宫": "事业贵人提携。",
        }),
        bright_levels=levels_all("贵人有力。", "略有贵缘。", "贵虚。"),
        sources=["zhishu-quanji"],
    )
)

# —— 截空 / 阴煞 / 解神 / 天伤 / 天使 ——
STARS.append(
    make_star(
        sid="jiekong",
        name="截空",
        subgroup="空亡",
        element="空",
        polarity="阴",
        role="截路空亡杂曜",
        nature="按年干取空亡：甲己申酉，乙庚午未，丙辛辰巳，丁壬寅卯，戊癸子丑（一说双星分截空/旬空）。主截断、落空、计划中止。",
        characteristics=["事易被截断", "空亡无力", "忌再叠空劫"],
        brightness={"说明": "空亡重宫位主题是否被废"},
        brightness_effects={"庙旺": "仍主虚，仅害稍轻。", "落陷": "截断落空重。"},
        palace_base=base_map({
            "_default": "该宫事务易中止、推延或有力使不出。",
            "命宫": "关键阶段易空窗、转向。",
            "财帛宫": "财路易断。",
            "官禄宫": "事业计划易腰斩。",
            "夫妻宫": "婚姻进程易拖空。",
        }),
        bright_levels=levels_all("空害较轻。", "略空。", "截断明显。"),
        aspect_override={"财帛宫": ["财禄"], "官禄宫": ["事业"], "夫妻宫": ["婚姻"]},
        sources=["zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="yinsha",
        name="阴煞",
        subgroup="阴煞",
        element="金",
        polarity="阴",
        role="阴暗小人杂曜",
        nature="只坐寅午戌、申子辰六宫（按年支安）。午庙，申子辰多陷。本身力量轻，与煞曜同度则放大阴暗面：暗斗、暗拖、阴损。",
        characteristics=["暗中阻碍", "小人阴损", "须与煞忌同参"],
        brightness={"庙": ["午"], "旺": ["寅", "戌"], "落陷": ["申", "子", "辰"], "说明": "其余宫位不坐"},
        brightness_effects={"庙旺": "阴暗面仍在，略可控。", "落陷": "暗害更黏。"},
        palace_base=base_map({
            "_default": "该宫易有暗耗、小人或不明不白的阻力（须叠煞方显）。",
            "命宫": "性格多疑或易遇暗箭，须光明处事。",
            "交友宫": "防损友、背后中伤。",
            "官禄宫": "职场暗斗、谣言。",
            "夫妻宫": "婚姻暗潮、第三者流言。",
            "财帛宫": "暗耗、不明账。",
        }),
        bright_levels=levels_all("暗面可控。", "略有阴气。", "暗损黏人。"),
        aspect_override={"交友宫": ["人际"], "官禄宫": ["事业", "人际"], "夫妻宫": ["婚姻"], "财帛宫": ["财禄"]},
        sources=["zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="jieshen",
        name="解神",
        subgroup="解神",
        element="木",
        polarity="阳",
        role="化解救应杂曜",
        nature="月解：正二申、三四戌、五六子、七八寅、九十辰、十一十二午（年解属流耀，另参）。主化解、救应、官司调解。",
        characteristics=["化解凶事", "调解救应"],
        brightness={"说明": "会吉则解力强"},
        brightness_effects={"庙旺": "化解有力。", "落陷": "解迟。"},
        palace_base=base_map({
            "_default": "该宫逢凶较易有转机、和解。",
            "命宫": "人善解围，或一生逢凶化缓。",
            "疾厄宫": "病有救、医疗缘。",
            "官禄宫": "事业危机易被圆场。",
            "交友宫": "朋友能劝和。",
        }),
        bright_levels=levels_all("化解得力。", "略可解。", "解救迟缓。"),
        aspect_override={"疾厄宫": ["健康"], "官禄宫": ["事业"], "交友宫": ["人际"]},
        sources=["zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="tianshang",
        name="天伤",
        subgroup="伤使",
        element="水",
        polarity="阳",
        role="仆役离伤杂曜",
        nature="固定在交友宫（奴仆宫）。主离别、朋友聚散、部属损伤；天下无不散之筵席之象。",
        characteristics=["朋友聚散", "部属离伤", "固定交友宫"],
        brightness={"说明": "恒在交友宫，重该宫主星"},
        brightness_effects={"庙旺": "散中仍有义。", "落陷": "离散伤感重。"},
        palace_base=base_map({
            "_default": "本题星恒落交友宫；他宫不论本星。",
            "交友宫": "朋友部属有聚有散，分离伤神；合作须签约防散。",
            "命宫": "（天伤不坐命；若论会照则主社交离合感。）",
        }),
        bright_levels=levels_all("散而有义。", "平常聚散。", "离散伤感。"),
        aspect_override={p: ["人际"] for p in PALACES},
        sources=["zhishu-quanshu", "zhishu-quanji"],
    )
)

STARS.append(
    make_star(
        sid="tianshi",
        name="天使",
        subgroup="伤使",
        element="水",
        polarity="阴",
        role="疾厄忧伤杂曜",
        nature="固定在疾厄宫。主病痛忧伤、健康牵挂；生老病死之忧。身命夹在伤使之间更慎。",
        characteristics=["健康忧伤", "固定疾厄宫", "须合地支脏腑"],
        brightness={"说明": "恒在疾厄宫"},
        brightness_effects={"庙旺": "忧中有解。", "落陷": "病忧加重。"},
        palace_base=base_map({
            "_default": "本题星恒落疾厄宫；他宫不论本星。",
            "疾厄宫": "健康议题敏感，易为病痛操心；细参地支脏腑与主星。",
            "福德宫": "（会照时）精神为健康事担忧。",
        }),
        bright_levels=levels_all("病忧可解。", "平常牵挂。", "病忧沉。"),
        aspect_override={p: ["健康"] for p in PALACES},
        sources=["zhishu-quanshu", "zhishu-quanji"],
    )
)

# —— 天月 / 天德 / 月德 ——
STARS.append(
    make_star(
        sid="tianyueza",
        name="天月",
        subgroup="德月",
        element="土",
        polarity="阴",
        role="暗疾忧思杂曜",
        nature=(
            "按生月安：一犬二蛇三龙、四虎五羊六兔、七猪八羊九虎、十马冬犬腊寅"
            "（戌巳辰寅未卯亥未寅午戌寅）。主暗病、忧郁、慢性隐疾；与疾厄、阴煞同参。"
            "注意：此为杂曜「天月」，非六吉「天钺」。"
        ),
        characteristics=["暗疾忧郁", "慢性隐忧", "依生月安星"],
        brightness={"说明": "杂曜重宫位主题与会星"},
        brightness_effects={"庙旺": "忧郁可解、暗疾较轻。", "落陷": "暗忧黏人、隐疾缠。"},
        palace_base=base_map({
            "_default": "该宫事务易带隐忧、拖延或慢性困扰。",
            "命宫": "性情多思虑，偶有无名郁闷；宜疏导情绪。",
            "疾厄宫": "防慢性暗疾、情志伤身；合地支脏腑细看。",
            "福德宫": "精神易闷、兴趣难持久。",
            "夫妻宫": "感情暗潮、心结难言。",
            "官禄宫": "事业隐忧、压力内耗。",
        }),
        bright_levels=levels_all("暗忧可化。", "略有隐忧。", "暗疾郁闷重。"),
        aspect_override={
            "疾厄宫": ["健康"],
            "福德宫": ["心境"],
            "夫妻宫": ["婚姻"],
            "官禄宫": ["事业"],
        },
        sources=["zhishu-quanji", "zhishu-quanshu"],
    )
)

STARS.append(
    make_star(
        sid="tiande",
        name="天德",
        subgroup="德月",
        element="土",
        polarity="阳",
        role="德庇转圜杂曜",
        nature=(
            "《全书》：天德从酉起子，顺数至生年地支。主德性、贵人庇佑、逢凶有转圜；"
            "与月德合称二德，喜会解神。力量轻，须叠吉方显。"
        ),
        characteristics=["逢凶有转圜", "德性贵人", "偏父执男长辈"],
        brightness={"说明": "二德重有无与会吉"},
        brightness_effects={"庙旺": "转圜有力。", "落陷": "德庇迟缓。"},
        palace_base=base_map({
            "_default": "该宫卡住时较易有贵人、台阶或和解空间。",
            "命宫": "人厚道，遇难常有人拉一把。",
            "父母宫": "父执、男长辈缘；文书上司易得照顾。",
            "官禄宫": "职场卡关常有人圆场。",
            "疾厄宫": "病灾有救应之象。",
            "财帛宫": "财运暂阻时易找到周转。",
        }),
        bright_levels=levels_all("德庇得力。", "略有转圜。", "转圜迟。"),
        aspect_override={
            "父母宫": ["六亲"],
            "官禄宫": ["事业"],
            "疾厄宫": ["健康"],
            "财帛宫": ["财禄"],
        },
        sources=["zhishu-quanshu", "ni-tianji"],
    )
)

STARS.append(
    make_star(
        sid="yuede",
        name="月德",
        subgroup="德月",
        element="土",
        polarity="阴",
        role="仁慈转圜杂曜",
        nature=(
            "通行排盘多「巳起子年」顺至生年地支（子巳、丑午…酉寅）；"
            "《全书》作子起子＝年支本宫，二者有出入。本库从通行巳起。"
            "主仁慈、和解、事有退路；偏母执女长辈。勿与八字「月德贵人」混读。"
        ),
        characteristics=["仁慈和解", "事有退路", "偏母执女长辈"],
        brightness={"说明": "二德重有无与会吉"},
        brightness_effects={"庙旺": "和解转好快。", "落陷": "转机慢。"},
        palace_base=base_map({
            "_default": "该宫僵局较易松动，宜沟通、勿硬顶。",
            "命宫": "心地宽厚，卡关常有转机。",
            "夫妻宫": "吵过也能和好，把话说开更有用。",
            "父母宫": "与母执、女长辈心结易解。",
            "福德宫": "心结可自化，给时间即缓。",
            "官禄宫": "课业事业卡关有人说话、有台阶下。",
        }),
        bright_levels=levels_all("转圜顺。", "略可和解。", "转机迟。"),
        aspect_override={
            "夫妻宫": ["婚姻"],
            "父母宫": ["六亲"],
            "福德宫": ["心境"],
            "官禄宫": ["事业"],
        },
        sources=["zhishu-quanshu", "ni-tianji"],
    )
)


# 仅用于增量合并进 nav；勿整表覆盖已有杂曜列表
NAV_ZAYAO_IDS = [
    "tianyueza",
    "tiande",
    "yuede",
]

CALC_EXTRA_ROWS = [
    {
        "星组": "天月",
        "含有的星星": "天月",
        "核心输入参数": "生月（一戌二巳三辰四寅五未六卯七亥八未九寅十午十一戌十二寅）",
    },
    {
        "星组": "天德月德",
        "含有的星星": "天德、月德",
        "核心输入参数": "生年地支（《全书》：天德酉起子顺；月德子起子顺＝年支本宫）",
    },
    {
        "星组": "天才天寿",
        "含有的星星": "天才、天寿",
        "核心输入参数": "命宫/身宫 + 生年地支",
    },
    {
        "星组": "天哭天虚",
        "含有的星星": "天哭、天虚",
        "核心输入参数": "生年地支（午起子，哭逆虚顺）",
    },
    {
        "星组": "龙池凤阁",
        "含有的星星": "龙池、凤阁",
        "核心输入参数": "生年地支（龙池子顺辰；凤阁子戌逆）",
    },
    {
        "星组": "红鸾天喜",
        "含有的星星": "红鸾、天喜",
        "核心输入参数": "生年地支（卯起子逆为鸾，对宫为喜）",
    },
    {
        "星组": "孤辰寡宿",
        "含有的星星": "孤辰、寡宿",
        "核心输入参数": "生年地支（四时定位）",
    },
    {
        "星组": "华盖咸池天空天马",
        "含有的星星": "华盖、咸池、天空、天马",
        "核心输入参数": "生年地支（三合定位；天空另参年支）",
    },
    {
        "星组": "天刑天姚",
        "含有的星星": "天刑、天姚",
        "核心输入参数": "生月（刑酉起正月顺；姚丑起正月顺）",
    },
    {
        "星组": "台辅封诰",
        "含有的星星": "台辅、封诰",
        "核心输入参数": "生时（辅午起子顺；诰寅起子顺）",
    },
    {
        "星组": "天官天福",
        "含有的星星": "天官、天福",
        "核心输入参数": "生年天干",
    },
    {
        "星组": "恩光天贵",
        "含有的星星": "恩光、天贵",
        "核心输入参数": "文昌/文曲宫 + 农历生日（顺数后退一步）",
    },
    {
        "星组": "截空阴煞解神伤使",
        "含有的星星": "截空、阴煞、解神、天伤、天使",
        "核心输入参数": "年干空亡 / 年支阴煞 / 生月解神；伤使固定仆役与疾厄",
    },
]

CALC_EXTRA_GROUPS = [
    {
        "id": "天月",
        "stars": ["天月"],
        "coreInputs": "生月",
        "method": [
            {
                "name": "安天月",
                "detail": "口诀：一犬二蛇三在龙，四虎五羊六兔宫，七猪八羊九在虎，十马冬犬腊寅中。即正戌、二巳、三辰、四寅、五未、六卯、七亥、八未、九寅、十午、十一戌、十二寅。非六吉「天钺」。",
            }
        ],
        "sources": ["zhishu-quanji"],
    },
    {
        "id": "天德月德",
        "stars": ["天德", "月德"],
        "coreInputs": "生年地支",
        "method": [
            {
                "name": "安天德",
                "detail": "《全书》：从酉宫起子，顺数至生年地支落宫。",
            },
            {
                "name": "安月德",
                "detail": "通行：巳宫起子年顺至生年地支。《全书》子起子＝年支本宫；本库从通行。",
            },
        ],
        "sources": ["zhishu-quanshu"],
    },
    {
        "id": "天才天寿",
        "stars": ["天才", "天寿"],
        "coreInputs": "命宫/身宫 + 生年地支",
        "method": [
            {"name": "安天才", "detail": "命宫起子，顺数至生年地支落宫。"},
            {"name": "安天寿", "detail": "身宫起子，顺数至生年地支落宫。"},
        ],
        "sources": ["zhishu-quanshu", "zhishu-quanji"],
    },
    {
        "id": "天哭天虚",
        "stars": ["天哭", "天虚"],
        "coreInputs": "生年地支",
        "method": [
            {
                "name": "安天哭 · 天虚",
                "detail": "午宫起子：天哭逆时针数至生年支，天虚顺时针数至生年支。子年、午年两星同宫。",
            }
        ],
        "sources": ["zhishu-quanshu", "zhishu-quanji"],
    },
    {
        "id": "龙池凤阁",
        "stars": ["龙池", "凤阁"],
        "coreInputs": "生年地支",
        "method": [
            {"name": "安龙池", "detail": "辰宫起子，顺数至生年地支。"},
            {"name": "安凤阁", "detail": "戌宫起子，逆数至生年地支。"},
        ],
        "sources": ["zhishu-quanji"],
    },
    {
        "id": "红鸾天喜",
        "stars": ["红鸾", "天喜"],
        "coreInputs": "生年地支",
        "method": [
            {
                "name": "安红鸾 · 天喜",
                "detail": "卯宫起子，逆数至生年地支为红鸾；其对宫为天喜。",
            }
        ],
        "sources": ["zhishu-quanji"],
    },
    {
        "id": "孤辰寡宿",
        "stars": ["孤辰", "寡宿"],
        "coreInputs": "生年地支",
        "method": [
            {
                "name": "安孤辰 · 寡宿",
                "detail": "寅卯辰年：孤巳寡丑；巳午未年：孤申寡辰；申酉戌年：孤亥寡未；亥子丑年：孤寅寡戌。",
            }
        ],
        "sources": ["zhishu-quanji"],
    },
    {
        "id": "华盖咸池天空天马",
        "stars": ["华盖", "咸池", "天空", "天马"],
        "coreInputs": "生年地支",
        "method": [
            {
                "name": "安华盖",
                "detail": "寅午戌在戌，亥卯未在未，申子辰在辰，巳酉丑在丑。",
            },
            {
                "name": "安咸池",
                "detail": "寅午戌在卯，亥卯未在子，申子辰在酉，巳酉丑在午。",
            },
            {
                "name": "安天马",
                "detail": "寅午戌马在申，申子辰马在寅，巳酉丑马在亥，亥卯未马在巳。",
            },
            {
                "name": "安天空",
                "detail": "诸本多以生年支起亥顺行至对宫等方法安之，宜与所用传本一致。",
            },
        ],
        "sources": ["zhishu-quanji"],
    },
    {
        "id": "天刑天姚",
        "stars": ["天刑", "天姚"],
        "coreInputs": "生月",
        "method": [
            {"name": "安天刑", "detail": "酉宫起正月，顺数至生月。"},
            {"name": "安天姚", "detail": "丑宫起正月，顺数至生月。"},
        ],
        "sources": ["zhishu-quanshu", "zhishu-quanji"],
    },
    {
        "id": "台辅封诰",
        "stars": ["台辅", "封诰"],
        "coreInputs": "生时",
        "method": [
            {"name": "安台辅", "detail": "午宫起子，顺数至生时。"},
            {"name": "安封诰", "detail": "寅宫起子，顺数至生时。"},
        ],
        "sources": ["zhishu-quanji"],
    },
    {
        "id": "天官天福",
        "stars": ["天官", "天福"],
        "coreInputs": "生年天干",
        "method": [
            {
                "name": "安天官 · 天福",
                "detail": "按年干查表（传本略异）。天官喜会太阳，天福喜会天同。注意：杂曜「天福」不同于南斗「天府」。",
            }
        ],
        "sources": ["zhishu-quanji"],
    },
    {
        "id": "恩光天贵",
        "stars": ["恩光", "天贵"],
        "coreInputs": "文昌/文曲 + 农历生日",
        "method": [
            {"name": "安恩光", "detail": "文昌宫起，顺数生日，再退一步。"},
            {"name": "安天贵", "detail": "文曲宫起，顺数生日，再退一步。"},
        ],
        "sources": ["zhishu-quanji"],
    },
    {
        "id": "截空阴煞解神伤使",
        "stars": ["截空", "阴煞", "解神", "天伤", "天使"],
        "coreInputs": "年干 / 年支 / 生月；伤使固定宫位",
        "method": [
            {
                "name": "安截空",
                "detail": "甲己空申酉，乙庚午未，丙辛辰巳，丁壬寅卯，戊癸子丑。",
            },
            {
                "name": "安阴煞",
                "detail": "按年支安于寅午戌、申子辰六宫之一（详查所用年表）。",
            },
            {
                "name": "安解神（月解）",
                "detail": "正二申、三四戌、五六子、七八寅、九十辰、十一十二午。",
            },
            {
                "name": "安天伤 · 天使",
                "detail": "天伤恒在交友（奴仆）宫，天使恒在疾厄宫。",
            },
        ],
        "sources": ["zhishu-quanshu", "zhishu-quanji"],
    },
]


def main():
    stars_path = ROOT / "data" / "stars.json"
    nav_path = ROOT / "data" / "nav.json"
    calc_path = ROOT / "data" / "calculation.json"

    data = json.loads(stars_path.read_text(encoding="utf-8"))
    existing = {s["id"] for s in data["stars"]}
    added = []
    for st in STARS:
        if st["id"] in existing:
            continue
        data["stars"].append(st)
        added.append(st["id"])
        existing.add(st["id"])

    data["count"] = len(data["stars"])
    data["orderNote"] = (
        "介绍次序：北斗紫微系 → 南斗天府系 → 六吉 → 六煞 → 禄存 → 四化 → "
        "杂曜（台座、才寿、哭虚、池阁、鸾喜、孤寡、华盖咸池、驿马、刑姚、台辅封诰、官福、恩贵、空亡阴煞解神伤使）。"
        "推算分组见 calculation.json。"
    )
    stars_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    nav = json.loads(nav_path.read_text(encoding="utf-8"))
    # 增量合并杂曜 id，避免覆盖已有列表；再按星名拼音排序
    try:
        from pypinyin import lazy_pinyin

        def _pk(sid):
            st = next((x for x in data["stars"] if x["id"] == sid), None)
            return "".join(lazy_pinyin(st["name"] if st else sid))

    except Exception:
        def _pk(sid):
            return sid

    for sec in nav["sections"]:
        if sec.get("id") == "zayao":
            cur = list(sec.get("starIds") or [])
            for sid in NAV_ZAYAO_IDS:
                if sid not in cur:
                    cur.append(sid)
            sec["starIds"] = sorted(cur, key=_pk)
            break
    nav_path.write_text(json.dumps(nav, ensure_ascii=False, indent=2), encoding="utf-8")

    calc = json.loads(calc_path.read_text(encoding="utf-8"))
    have_row = {r["星组"] for r in calc["table"]["rows"]}
    for row in CALC_EXTRA_ROWS:
        if row["星组"] not in have_row:
            calc["table"]["rows"].append(row)
            have_row.add(row["星组"])
    have_g = {g["id"] for g in calc["groups"]}
    for g in CALC_EXTRA_GROUPS:
        if g["id"] not in have_g:
            calc["groups"].append(g)
            have_g.add(g["id"])
    calc_path.write_text(json.dumps(calc, ensure_ascii=False, indent=2), encoding="utf-8")

    zayao_n = next(
        (len(sec.get("starIds") or []) for sec in nav["sections"] if sec.get("id") == "zayao"),
        0,
    )
    print("added", len(added), added)
    print("total stars", data["count"])
    print("nav zayao", zayao_n)
    print("calc table rows", len(calc["table"]["rows"]))


if __name__ == "__main__":
    main()
