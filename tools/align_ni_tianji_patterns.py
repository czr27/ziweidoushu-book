# -*- coding: utf-8 -*-
"""按古籍格局名为纲，倪海厦《天纪》紫微原话解歧，校准成格批词与影响分。

语料：Renhuai123/ziwei-doushu docs/tianji-ziwei（CC BY-NC-SA 4.0，仅学习研究引用）。
原则：命名/成格条件以全书等古籍为准；程度、动静、性别差异有歧义时依倪师。

影响分：原始分约 [-0.6,0.6]；静损动利写显式「迁*」；勿单靠「外出」aspect 把整条赶进迁移通道。
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
STARS = ROOT / "data" / "stars.json"
PATTERNS = ROOT / "data" / "patterns.json"

DIMS = ["才学", "事业", "财运", "健康", "异性", "父母", "子女"]
ALL = DIMS + [f"迁{d}" for d in DIMS]


def _z() -> Dict[str, float]:
    return {k: 0.0 for k in ALL}


def _scores(male: Dict[str, float], female: Optional[Dict[str, float]] = None) -> Dict[str, Dict[str, float]]:
    m = _z()
    m.update(male)
    f = _z()
    f.update(female if female is not None else male)
    return {"男": m, "女": f}


def _patch_cond(
    c: dict,
    *,
    effect: Optional[str] = None,
    aspects: Optional[List[str]] = None,
    scores: Optional[dict] = None,
) -> None:
    if effect is not None:
        c["effect"] = effect
    if aspects is not None:
        c["aspects"] = aspects
    if scores is not None:
        c["scores"] = scores


def _patch_pat(
    p: dict,
    *,
    effect: Optional[str] = None,
    classic: Optional[str] = None,
    scores: Optional[dict] = None,
    name: Optional[str] = None,
) -> None:
    if name is not None:
        p["name"] = name
    if effect is not None:
        p["effect"] = effect
    if classic is not None:
        p["classic"] = classic
    if scores is not None and p.get("scoreMode") != "subs_sum":
        p["scores"] = scores


# --- 各格：古籍名 + 倪师解歧批词与分 ---

SPEC: Dict[str, Dict[str, Any]] = {
    "yingxing-rumiao": {
        "name": "英星入庙",
        "effect": (
            "英星入庙（古籍）；倪师又称「英星入庙迁移／成格迁移」：宜军警、法官、外交等武官路，"
            "威震边疆之象。静守易忧、聚财不重；外出开创则发。女命易孤僻孤单，仍宜动中求成。"
        ),
        "classic": "英星入庙。倪师：英星入庙迁移／成格迁移；发武官；女命偏孤僻。",
        "aspects": ["事业", "性情"],
        "scores": _scores(
            {"事业": -0.12, "迁事业": 0.50, "财运": -0.08},
            {"事业": -0.08, "迁事业": 0.38, "异性": -0.32, "财运": -0.08},
        ),
    },
    "sha-po-lang": {
        "effect": (
            "杀破狼同局（古籍结构格）。倪师：七杀、破军主耗劳奔波；贪狼主财与酒色财气；"
            "三人同属武官气质，动多静少，宜武职开拓或风险事业。"
        ),
        "classic": "杀破狼。倪师：杀破主耗劳，贪狼主财与桃花。",
        "by_star": {
            "七杀": {
                "effect": "杀破狼·七杀：性急有魄力；主耗劳奔波，静守难安，动中求成。",
                "scores": _scores({"事业": -0.12, "财运": -0.18, "迁事业": 0.30}),
            },
            "破军": {
                "effect": "杀破狼·破军：破旧立新、奔波劳碌；聚财不易，外出闯荡较能打开局面。",
                "scores": _scores({"事业": -0.10, "财运": -0.15, "迁事业": 0.32}),
            },
            "贪狼": {
                "effect": "杀破狼·贪狼：主财与桃花；流年旺时赚钱也难离酒色应酬。",
                "scores": _scores({"财运": 0.32, "异性": 0.22, "迁财运": 0.18, "迁事业": 0.12}),
            },
        },
    },
    "riyue-fanbei": {
        "effect": (
            "日月反背（古籍）。倪师：多离祖、离乡发展；父母常替其担忧（所谓剋父母宜作「操心」解）；"
            "性情偏刚躁、披星戴月。离乡外出反而易打开事业财路。"
        ),
        "classic": "日月反背。倪师：离祖离乡；父母操心；外出反利。",
        "aspects": ["外出", "六亲", "性情", "健康"],
        "scores": _scores({"父母": -0.28, "健康": -0.15, "迁事业": 0.38, "迁财运": 0.16}),
    },
    "ziwei-gujun": {
        "name": "孤君在野",
        "effect": (
            "孤君在野（古籍孤君之象）。紫微坐命而无辅弼来会，如帝星成光杆司令；"
            "倪师：紫微独守主孤单、性本孤、厚道少往来；贵而少左右手。"
        ),
        "classic": "孤君在野。紫微喜辅弼；无辅弼则孤单性孤。",
        "aspects": ["性情", "事业", "六亲"],
        "scores": _scores(
            {"事业": -0.22, "异性": -0.12, "父母": -0.10},
            {"事业": -0.18, "异性": -0.28, "父母": -0.12},
        ),
    },
    "fubi-gongzhu": {
        "effect": (
            "辅弼拱主（全书：紫微守命二星来拱，夹之亦然）。倪师：紫微逢辅弼来会，方成君王诸侯之相；"
            "有班底、得人助，名位较稳。"
        ),
        "classic": "辅弼拱主，紫微守命二星来拱是也，夹之亦然。",
        "aspects": ["事业", "名位", "性情"],
        "scores": _scores({"事业": 0.55, "健康": 0.12}),
    },
    "junchen-qinghui": {
        "effect": "君臣庆会（全书）。材善经邦、得道多助；紫微坐命而辅弼同守或拱照，领导与团队兼备。",
        "classic": "君臣庆会，材善经邦。",
        "aspects": ["事业", "名位"],
        "scores": _scores({"事业": 0.58}),
    },
    "fuxiang-chaoyuan": {
        "effect": (
            "府相朝垣／府相会命（古籍）。倪师：天府天相会命主天生佐才，宜秘书、助理、副手、管家型管理；"
            "领薪辅佐胜于硬扛主权。"
        ),
        "classic": "府相朝垣。倪师：府相会命天生佐才。",
        "aspects": ["事业", "财禄"],
        "scores": _scores({"事业": 0.42, "财运": 0.28}),
    },
    "jiyue-tongliang": {
        "effect": (
            "机月同梁（古籍作吏人）。倪师：定为吏人——公家单位、学校、固定薪水路线；"
            "稳慎规划，不宜高风险创业。限逢半空折翅等仍须防中年凶灾。"
        ),
        "classic": "机月同梁作吏人。倪师：公职学校固定薪水。",
        "aspects": ["事业", "才学"],
        "scores": _scores({"事业": 0.40, "才学": 0.22, "财运": 0.12}),
    },
    "juri-tonggong": {
        "effect": (
            "巨日格（古籍）。倪师：须巨门太阳同宫或会且庙旺乃成格，主大富、腰缠万贯；"
            "落陷平常则不成正格，口才商贾象减弱，忌只见同宫不见亮度。"
        ),
        "classic": "巨日同宫。倪师：庙旺成格主大富。",
        "aspects": ["财禄", "事业", "名位"],
        "scores": _scores({"财运": 0.55, "事业": 0.28}),
    },
    "rizhao-leimen": {
        "effect": (
            "日照雷门（古籍，卯宫命）。倪师：白天行业大发大旺；宜正官、日班路线。"
            "女命若偏夜间声色场所则反不相宜。"
        ),
        "classic": "日照雷门。倪师：白天行业大发。",
        "aspects": ["事业", "名位"],
        "scores": _scores({"事业": 0.52}),
    },
    "yuelang-tianmen": {
        "effect": (
            "月朗天门（古籍，亥宫命）。倪师：女命太阴坐此最好，清秀骨碌大眼；"
            "富荫、置产、内务审美；男命则日照雷门更宜。"
        ),
        "classic": "月朗天门。倪师：女命太阴最佳。",
        "aspects": ["财禄", "事业", "异性"],
        "scores": _scores(
            {"事业": 0.35, "财运": 0.42},
            {"事业": 0.32, "财运": 0.45, "异性": 0.18},
        ),
    },
    "riyue-bingming": {
        "effect": "日月并明（古籍）。倪师：太阳太阴同会命宫，一辈子做事左右逢源、荣华之象。",
        "classic": "日月并明。倪师：左右逢源荣华。",
        "aspects": ["事业", "名位", "财禄"],
        "scores": _scores({"事业": 0.48, "财运": 0.22}),
    },
    "zisha-tonggong": {
        "effect": "紫微七杀同宫（古籍亦主权）。权威欲与决断力重，宜掌权军警开拓；压力竞争同步升高。",
        "classic": "紫杀同宫。倪师亦主权。",
        "aspects": ["事业", "名位", "性情"],
        "scores": _scores({"事业": 0.45, "健康": -0.12}),
    },
    "lian-po": {
        "effect": (
            "廉贞破军同宫（古籍联动）。倪师：廉破主横祸、意外灾；福德见之尤凶；"
            "亦主孤单、生离死别之象，须看解救。"
        ),
        "classic": "廉破。倪师：横祸意外；孤单。",
        "aspects": ["健康", "事业", "性情"],
        "scores": _scores({"健康": -0.42, "事业": -0.28, "异性": -0.22, "财运": -0.18}),
    },
    "lian-tan": {
        "effect": (
            "廉贪同宫（古籍）。倪师屡举廉贪落陷「半空折翅」，中年限（约三十前后）须防想不开、意外；"
            "二次桃花与酒色财气并显，是非机率升。"
        ),
        "classic": "廉贪。倪师：落陷半空折翅，中年限慎。",
        "aspects": ["异性", "财禄", "健康"],
        "scores": _scores({"异性": 0.28, "财运": 0.22, "健康": -0.25, "事业": -0.12}),
    },
    "lian-sha": {
        "effect": "廉贞七杀同宫。落陷主横祸警示；庙旺主积富魄力（视亮度与解救）。",
        "classic": "廉杀。倪师：杀加杀须慎。",
        "aspects": ["事业", "财禄", "健康"],
        "scores": _scores({"事业": -0.20, "财运": -0.22, "健康": -0.28}),
    },
    "yangtuo-jiaming": {
        "effect": (
            "羊陀夹命（古籍）。倪师：擎羊陀罗夹命，易受小人与亲近过度关心所累；"
            "个性易被人左右，悟后灾可减。"
        ),
        "classic": "羊陀夹命。倪师：小人牵绊；悟可解。",
        "aspects": ["事业", "六亲", "性情"],
        "scores": _scores({"事业": -0.32, "财运": -0.22, "健康": -0.15}),
    },
    "yangtuo-jiaji": {
        "effect": "羊陀夹忌：忌上加夹，牵绊更重，进退受制。",
        "classic": "羊陀夹忌。",
        "aspects": ["事业", "财禄"],
        "scores": _scores({"事业": -0.45, "财运": -0.28}),
    },
    "fubi-danshou": {
        "effect": (
            "辅弼独守不见紫微（倪师孤星）。自己常是别人的助手；命无正曜则孤单离宗感。"
            "视所坐宫：夫妻宫主二婚象，父母宫主单亲压力等；三方合紫府相可解。"
        ),
        "classic": "辅弼失君为无用。倪师：孤星。",
        "aspects": ["性情", "六亲", "事业"],
        "scores": _scores({"事业": -0.28, "异性": -0.18, "父母": -0.12}),
    },
    "qisha-chaodou": {
        "effect": "七杀朝斗（古籍将星）。魄力开拓、军警业务；难久坐闲职。须看辅佐与煞忌。",
        "classic": "七杀朝斗。",
        "aspects": ["事业", "性情"],
        "scores": _scores({"事业": 0.42, "健康": -0.10, "迁事业": 0.18}),
    },
    "jixiang-liming": {
        "effect": "极向离明（古籍帝星向明）。表现欲与曝光度高，利于台面事业；亦主面子与操劳。",
        "classic": "极向离明。",
        "aspects": ["事业", "名位"],
        "scores": _scores({"事业": 0.48}),
    },
    "huotan": {
        "effect": "火贪格：横发之象，亦主突发风波；须看制化。",
        "classic": "火贪。",
        "aspects": ["财禄", "事业"],
        "scores": _scores({"财运": 0.35, "事业": 0.18, "健康": -0.15}),
    },
    "lingtan": {
        "effect": "铃贪格：类火贪而偏阴火闷发，横财横祸并见。",
        "classic": "铃贪。",
        "aspects": ["财禄", "事业"],
        "scores": _scores({"财运": 0.32, "事业": 0.15, "健康": -0.18}),
    },
    # --- 其余古籍格：命名以全书为准；程度有歧义处依倪师 ---
    "zifu-tonggong": {
        "effect": "紫府同垣（古籍）。终身福厚之象；宜见辅弼魁钺，忌煞凑；甲年生人化吉尤美。倪师亦举紫府坐垣为总格之一，仍须看限。",
        "classic": "紫府同垣，终身福厚。",
        "aspects": ["事业", "财禄", "名位"],
        "scores": _scores({"事业": 0.52, "财运": 0.38}),
    },
    "zifu-chaoyuan": {
        "effect": "紫府朝垣／紫府坐垣（古籍）。君臣分镇、贵气外拱，宜公职管理。倪师：总格好仍须看大限流年，勿只凭格名断贵。",
        "classic": "紫府朝垣。",
        "aspects": ["事业", "名位"],
        "scores": _scores({"事业": 0.50}),
    },
    "zifu-jiaming": {
        "effect": "紫府夹命（古籍）。紫微天府夹拱，得内外护持；倪师亦言紫府夹权则掌权象更显。",
        "classic": "紫府夹命。",
        "aspects": ["事业", "名位"],
        "scores": _scores({"事业": 0.48, "财运": 0.18}),
    },
    "xiongsu-chaoyuan": {
        "effect": "雄宿朝元（古籍）。武职或商途有成格之象；商途须财禄相扶，不宜空谈武贵。",
        "classic": "雄宿朝元。",
        "aspects": ["事业", "财禄"],
        "scores": _scores({"事业": 0.45, "财运": 0.28}),
    },
    "shizhong-yinyu": {
        "effect": "石中隐玉（古籍）。暗中藏玉、专业深度后发。倪师：勿被过多格名绑死，成格仍须合限；命好限凶亦可折。",
        "classic": "石中隐玉。",
        "aspects": ["才学", "事业"],
        "scores": _scores({"才学": 0.28, "事业": 0.38}),
    },
    "jiju-tonglin": {
        "effect": "机巨同临（古籍）。谋略加口才，宜研究、策划、谈判；口舌是非亦须防。",
        "classic": "机巨同临。",
        "aspects": ["才学", "事业"],
        "scores": _scores({"才学": 0.32, "事业": 0.35}),
    },
    "tanwu-tongxing": {
        "effect": "贪武同行（古籍）。财欲与行动并强，宜金融、业务、实干求财；倪师：武曲为财星之王，贪狼兼酒色财气，须自律。",
        "classic": "贪武同行。",
        "aspects": ["财禄", "事业"],
        "scores": _scores({"财运": 0.42, "事业": 0.32, "异性": 0.12}),
    },
    "mingzhu-chuhai": {
        "effect": (
            "明珠出海（古籍）。倪师：命在未宫、三方会日照雷门与月朗天门，不论有无正曜亦作明珠出海；"
            "文章显达、事业格局大，仍须看限，勿只凭格名断终身。"
        ),
        "classic": "明珠出海。倪师：未宫命会日照月朗。",
        "aspects": ["才学", "事业", "名位"],
        "scores": _scores({"才学": 0.28, "事业": 0.48, "财运": 0.18}),
    },
    "riyue-jiaming": {
        "effect": (
            "日月夹命（古籍亦作日月夹财）。倪师：太阳太阴左右夹命，一世财禄大，"
            "含先天祖业与后天财禄；命无十四主星而逢吉星亦可成。"
        ),
        "classic": "日月夹命不坐空亡遇逢本宫有吉星是也。倪师：一世财禄很大。",
        "aspects": ["财禄", "事业"],
        "scores": _scores({"财运": 0.48, "事业": 0.28, "父母": 0.12}),
    },
    "jincan-guanghui": {
        "effect": "金灿光辉（古籍，日丽中天一类）。贵气外显，宜台面、公职或声名事业。",
        "classic": "金灿光辉。",
        "aspects": ["事业", "名位"],
        "scores": _scores({"事业": 0.50}),
    },
    "shuicheng-guie": {
        "effect": "水澄桂萼（古籍）。清富、内敛置产之象；女命太阴类更贴。",
        "classic": "水澄桂萼。",
        "aspects": ["财禄", "事业"],
        "scores": _scores({"财运": 0.38, "事业": 0.28}),
    },
    "yangliang-changlu": {
        "effect": "阳梁昌禄（古籍）。利考试文书、清贵之路；倪师：科甲星会照主专科专长与金榜象。",
        "classic": "阳梁昌禄。",
        "aspects": ["才学", "事业"],
        "scores": _scores({"才学": 0.40, "事业": 0.35}),
    },
    "shanyin-chaogang": {
        "effect": "善荫朝纲（古籍）。善荫清贵，宜公职、医教、荫庇之路。",
        "classic": "善荫朝纲。",
        "aspects": ["事业", "名位"],
        "scores": _scores({"事业": 0.48, "才学": 0.18}),
    },
    "shouxing-rumiao": {
        "effect": "寿星入庙（古籍）。天梁得地，解厄清名；倪师：天梁允文允武，坐命宜文宜武，解厄力视亮度与会照。",
        "classic": "寿星入庙。",
        "aspects": ["健康", "事业", "名位"],
        "scores": _scores({"健康": 0.28, "事业": 0.32}),
    },
    "zuoyou-tonggong": {
        "effect": "左右同宫（古籍）。披罗衣紫、双助并至；倪师：辅弼为紫微班底，同见则贵助显。",
        "classic": "左右同宫。",
        "aspects": ["事业", "名位"],
        "scores": _scores({"事业": 0.48}),
    },
    "zuoyou-jiaming": {
        "effect": "左右夹命（古籍）。贵格；不贵则富（全书）。倪师：辅弼夹拱得人助。",
        "classic": "左右夹命，贵格；不贵则富。",
        "aspects": ["事业", "财禄"],
        "scores": _scores({"事业": 0.45, "财运": 0.22}),
    },
    "wengui-wenhua": {
        "effect": (
            "文桂文华／文昌文曲会（古籍）。文名科第、专科专长之象。倪师：文昌文曲来会智慧高、有专长；"
            "男命尤宜；女命若再会太阴则偏桃花，宜分性别读。"
        ),
        "classic": "文桂文华。倪师：专科专长；女命加太阴主桃花。",
        "aspects": ["才学", "事业"],
        "scores": _scores(
            {"才学": 0.42, "事业": 0.28},
            {"才学": 0.35, "事业": 0.22, "异性": 0.18},
        ),
    },
    "zuogui-xianggui": {
        "effect": "坐贵向贵（古籍）。天魁天钺贵人往来，考试公职有助；倪师：魁钺亦主科甲读书星。",
        "classic": "坐贵向贵。",
        "aspects": ["事业", "才学", "名位"],
        "scores": _scores({"事业": 0.42, "才学": 0.22}),
    },
    "kuiyue-jiaming": {
        "effect": "魁钺夹命（古籍）。贵人夹拱，科甲公职助力显。",
        "classic": "魁钺夹命。",
        "aspects": ["事业", "才学"],
        "scores": _scores({"事业": 0.45, "才学": 0.25}),
    },
    "sanqi-jiahui": {
        "effect": "三奇加会（古籍）。科权禄会照，名利权并至。倪师：科权禄为最大加吉组合之一。",
        "classic": "三奇加会。",
        "aspects": ["事业", "财禄", "名位"],
        "scores": _scores({"事业": 0.52, "财运": 0.32, "才学": 0.18}),
    },
    "shuanglu-chaoyuan": {
        "effect": "双禄朝垣（古籍）。双禄重逢，财禄厚。倪师：巨门入庙再逢双禄禄马，生在豪门世家之象。",
        "classic": "双禄朝垣。",
        "aspects": ["财禄", "事业"],
        "scores": _scores({"财运": 0.48, "事业": 0.28}),
    },
    "luma-jiaochi": {
        "effect": (
            "禄马交驰（古籍）。倪师：化禄／禄存逢天马乃成，主大进财；"
            "财禄须奔波辛苦换得，宜外出求财、动中取禄。"
        ),
        "classic": "禄马交驰。倪师：进财大，辛苦赚来。",
        "aspects": ["财禄", "事业"],
        "scores": _scores({"财运": 0.22, "迁财运": 0.42, "迁事业": 0.28}),
    },
    "caiyin-jiayin": {
        "effect": "财荫夹印（古籍）。财荫夹印，衣禄稳，宜守成受荫。",
        "classic": "财荫夹印。",
        "aspects": ["财禄", "事业"],
        "scores": _scores({"财运": 0.40, "事业": 0.28}),
    },
    "xingji-jiayin": {
        "effect": "刑忌夹印（古籍）。印被刑忌所夹，名位受挫、进退两难。",
        "classic": "刑忌夹印。",
        "aspects": ["事业", "名位"],
        "scores": _scores({"事业": -0.42, "才学": -0.18, "健康": -0.12}),
    },
    "xingqiu-jiayin": {
        "effect": "刑囚夹印（古籍）。刑囚之象，是非官非须慎；宜守法低调。",
        "classic": "刑囚夹印。",
        "aspects": ["事业", "健康"],
        "scores": _scores({"事业": -0.38, "健康": -0.22, "异性": -0.12}),
    },
    "mingli-fengkong": {
        "effect": "命里逢空（古籍）。空虚、破耗、理想化；会贪狼可转玄学、学术、虚拟业。",
        "classic": "命里逢空。",
        "aspects": ["才学", "事业", "财禄"],
        "scores": _scores({"才学": -0.18, "事业": -0.32, "财运": -0.28}),
    },
    "lu-feng-chongpo": {
        "effect": "禄逢冲破（古籍）。有禄难享，冲破耗散；进财亦易漏。",
        "classic": "禄逢冲破。",
        "aspects": ["财禄", "事业"],
        "scores": _scores({"财运": -0.38, "事业": -0.28}),
    },
    "ju-huo-yang": {
        "effect": "巨火羊（古籍结构格）。口舌、火厄、刑伤并见；倪师：火铃主冲突拆伙，巨门主官司是非，羊主血光，须看庙陷。",
        "classic": "巨火羊。",
        "aspects": ["健康", "事业"],
        "scores": _scores({"事业": -0.32, "健康": -0.38, "异性": -0.15}),
    },
    "lingchang-tuowu": {
        "effect": "铃昌陀武（古籍）。金水火煞交战，压力是非重；宜化冲突、忌硬刚。",
        "classic": "铃昌陀武。",
        "aspects": ["事业", "健康"],
        "scores": _scores({"事业": -0.35, "健康": -0.28, "财运": -0.18}),
    },
    "fanshui-taohua": {
        "effect": "泛水桃花（古籍）。桃花泛滥，宜收敛；倪师：贪狼主桃花与酒色财气，泛滥则情感消耗事业。",
        "classic": "泛水桃花。",
        "aspects": ["异性", "性情"],
        "scores": _scores({"异性": 0.42, "事业": -0.18, "财运": -0.12}),
    },
    "fengliu-caizhang": {
        "effect": "风流彩杖（古籍）。风流纠缠、情感反复；宜自持，忌因情废事。",
        "classic": "风流彩杖。",
        "aspects": ["异性", "性情"],
        "scores": _scores({"异性": 0.38, "事业": -0.15}),
    },
    "matou-daijian": {
        "effect": "马头带剑（古籍）。刑伤冲动之象；须分吉凶读法——有制化可转威严决断，无制则血光争端。",
        "classic": "马头带剑。",
        "aspects": ["健康", "事业"],
        "scores": _scores({"健康": -0.32, "事业": -0.18, "迁事业": 0.12}),
    },
}


# 非成格命宫常见条：批词已偏负面／倪师口径，但分号曾写反或过量
SIGN_FIX_BY_CONDITION = {
    "天机化忌且坐命": {
        "effect": "本人多忧多虑，计划反复，职业选择常摇摆；宜固定节奏的工作，忌同时开太多线。（化忌）",
        "scores": _scores({"事业": -0.42, "才学": -0.18, "健康": -0.12}),
    },
    "天同化忌且坐命": {
        "effect": "想享福却常被事绊住；情绪起伏影响工作与人际关系。（化忌）",
        "scores": _scores({"事业": -0.28, "异性": -0.18, "健康": -0.22}),
    },
    "太阳化忌且坐命": {
        "effect": "本人多操劳、眼疾或心血管负荷倾向；名利来得辛苦，付出常大于即时回报。（化忌）",
        "scores": _scores({"事业": -0.18, "健康": -0.38, "父母": -0.12}),
    },
    "武曲化忌且坐命": {
        "effect": "钱成为人生主要焦虑：赚得辛苦或理财反复受挫。（化忌）",
        "scores": _scores({"财运": -0.42, "事业": -0.12}),
    },
    "廉贞化忌且坐命": {
        "effect": "官非、血光、人际纠葛缠身，须低调守法。（化忌）",
        "scores": _scores({"事业": -0.28, "健康": -0.32, "异性": -0.18}),
    },
    "太阴化忌且坐命": {
        "effect": "心情易郁、钱财或母荫不顺；女命更关自身内分泌与情绪。（化忌）",
        "scores": _scores(
            {"财运": -0.28, "健康": -0.32, "父母": -0.15},
            {"财运": -0.25, "健康": -0.38, "异性": -0.12, "父母": -0.15},
        ),
    },
    "贪狼化忌且坐命": {
        "effect": "欲望受挫，桃花是非缠人。（化忌）",
        "scores": _scores({"异性": -0.42, "财运": -0.22, "事业": -0.12}),
    },
    "巨门化忌且坐命": {
        "effect": "本人嘴上是非多，沟通成本高；名誉与人际关系易因话受伤；外出形象也被拖累。（化忌）",
        "scores": _scores({"事业": -0.38, "异性": -0.18, "迁事业": -0.12}),
    },
    "文昌化忌且坐命": {
        "effect": "考试文书不顺，签约易错。（化忌）",
        "scores": _scores({"才学": -0.42, "事业": -0.22}),
    },
    "文曲化忌且坐命": {
        "effect": "技艺证书受挫，或因才艺桃花惹非。（化忌）",
        "scores": _scores({"才学": -0.32, "事业": -0.18, "异性": -0.15}),
    },
    "擎羊坐命且落陷": {
        "effect": "急性子惹祸，金创车祸风险升高；落陷更须戒冲动。（六杀·羊）",
        "scores": _scores({"健康": -0.45, "事业": -0.22}),
    },
    "陀罗坐命且落陷": {
        "effect": "做事拖、人际缠，慢性消耗；亲近过度关心亦可能成绊。（六杀·陀）",
        "scores": _scores({"事业": -0.42, "财运": -0.18, "健康": -0.15}),
    },
}


def _flip_huaji_scores(scores: dict) -> tuple:
    """化忌批词为耗损象：正分一律改负，绝对值压到 0.55 内。返回 (new, changed)。"""
    if not isinstance(scores, dict):
        return scores, False
    out: Dict[str, Any] = {}
    changed = False
    for gender, dims in scores.items():
        if not isinstance(dims, dict):
            out[gender] = dims
            continue
        nd = dict(dims)
        for k, v in list(nd.items()):
            try:
                fv = float(v)
            except (TypeError, ValueError):
                continue
            if fv > 0:
                nd[k] = -min(fv, 0.55)
                changed = True
            elif fv < -0.55:
                nd[k] = -0.55
                changed = True
        out[gender] = nd
    return out, changed


def main() -> None:
    stars = json.loads(STARS.read_text(encoding="utf-8"))
    pats = json.loads(PATTERNS.read_text(encoding="utf-8"))
    n_pat = 0
    n_fix = 0
    n_huaji = 0

    for st in stars.get("stars") or []:
        sname = str(st.get("name") or "")
        for pe in st.get("palaceEffects") or []:
            for c in pe.get("conditions") or []:
                if not isinstance(c, dict):
                    continue
                pid = str(c.get("patternId") or "")
                if pid in SPEC:
                    spec = SPEC[pid]
                    by = (spec.get("by_star") or {}).get(sname)
                    if by:
                        _patch_cond(
                            c,
                            effect=by.get("effect"),
                            aspects=spec.get("aspects") or c.get("aspects"),
                            scores=by.get("scores"),
                        )
                    else:
                        _patch_cond(
                            c,
                            effect=spec.get("effect"),
                            aspects=spec.get("aspects"),
                            scores=spec.get("scores"),
                        )
                    n_pat += 1
                    continue
                cond = str(c.get("condition") or "")
                fix = SIGN_FIX_BY_CONDITION.get(cond)
                if fix:
                    _patch_cond(c, effect=fix.get("effect"), scores=fix.get("scores"))
                    n_fix += 1
                    continue
                if "化忌" in cond and c.get("scores"):
                    new_sc, ch = _flip_huaji_scores(c["scores"])
                    if ch:
                        c["scores"] = new_sc
                        n_huaji += 1
            # 本宫四化·化忌：耗损象，正分改负
            sh = pe.get("sihua")
            if isinstance(sh, dict):
                ji = sh.get("化忌")
                if isinstance(ji, dict) and ji.get("scores"):
                    new_sc, ch = _flip_huaji_scores(ji["scores"])
                    if ch:
                        ji["scores"] = new_sc
                        n_huaji += 1

    for p in pats.get("patterns") or []:
        if not isinstance(p, dict):
            continue
        pid = str(p.get("id") or "")
        if pid not in SPEC:
            continue
        spec = SPEC[pid]
        _patch_pat(
            p,
            name=spec.get("name"),
            effect=spec.get("effect"),
            classic=spec.get("classic"),
            scores=spec.get("scores"),
        )
        n_pat += 1

    STARS.write_text(json.dumps(stars, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    PATTERNS.write_text(json.dumps(pats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        "patched pattern entries",
        n_pat,
        "sign fixes",
        n_fix,
        "huaji flips",
        n_huaji,
        "patterns covered",
        len(SPEC),
    )


if __name__ == "__main__":
    main()
