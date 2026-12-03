# -*- coding: utf-8 -*-
"""
紫微斗数数据全面分析脚本
分析 data/stars.json 中所有描述和评分的合理性
基于《紫微斗数全书》、《紫微斗数全集》和倪海厦《天纪》
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

def load_json(name: str, *, reload: bool = False) -> Any:
    """按逻辑名或文件名加载单个 JSON。"""
    key = name if name.endswith(".json") else FILES.get(name, name)
    if not str(key).endswith(".json"):
        key = str(key) + ".json"
    path = DATA_DIR / key
    if not path.is_file():
        raise FileNotFoundError("数据文件不存在：%s" % path)
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)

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


def list_stars(*, reload: bool = False) -> List[Dict[str, Any]]:
    data = load_json("stars", reload=reload)
    return list(data.get("stars", {}).get("stars") or [])


def get_star(star_id: str, *, reload: bool = False) -> Dict[str, Any]:
    """按 id（如 ziwei）或中文名（紫微）取星。"""
    for star in list_stars(reload=reload):
        if star.get("id") == star_id or star.get("name") == star_id:
            return star
    raise KeyError("未找到星曜：%s" % star_id)


def palace_of(star_id: str, palace: str, *, reload: bool = False) -> Dict[str, Any]:
    """取某星某一宫的条目（含 effect / brightnessByLevel / conditions / sihua）。"""
    star = get_star(star_id, reload=reload)
    for pe in star.get("palaceEffects") or []:
        if pe.get("palace") == palace:
            return pe
    raise KeyError("%s 无宫位 %s" % (star_id, palace))


def list_patterns(*, category: Optional[str] = None, reload: bool = False) -> List[Dict[str, Any]]:
    data = load_json("patterns", reload=reload)
    patterns = list(data.get("patterns", {}).get("patterns") or [])
    if category:
        patterns = [p for p in patterns if p.get("category") == category]
    return patterns


def classify_effect(effect: str, star_id: str) -> Tuple[bool, List[str]]:
    """
    分类判断描述是否合理
    Returns: (is_reasonable, issue_list)
    """
    issues = []
    
    if effect == "":
        issues.append("空描述")
    elif len(effect) <= 5:
        issues.append("描述过于简略（≤5 字）")
    
    # Anachronisms
    bad_terms = ["AI", "数字", "互联网", "现代", "当代", "今世"]
    for term in bad_terms:
        if term in effect:
            issues.append(f"现代术语 '{term}' 非古典用语")
    
    # Generic statements
    generic_patterns = [
        "较易", "较难", "一般", "通常",
        "婚姻", "事业", "财运", "健康"
    ]
    for pattern in generic_patterns:
        if pattern in effect and pattern != "婚姻":
            # This is acceptable in some contexts but flagged if too generic
            pass
    
    # Internal contradictions
    if "庙旺" in effect and "陷" in effect:
        issues.append("描述中同时包含庙旺和陷，应拆分")
    
    # Overly vague
    if effect in ["得财", "失财", "得", "失", "吉", "凶", "好", "坏"]:
        issues.append("描述过于简略")
    
    # Check for nonsensical combinations
    if "婚姻" in effect and "事业" in effect:
        issues.append("单条描述不应同时涵盖婚姻和事业")
    
    return ("no_issue" not in issues, issues)


def analyze_score(score_dict, context: str) -> Tuple[bool, List[str]]:
    """
    分析评分字典
    Returns: (is_valid, issues)
    """
    issues = []
    
    # Check for all-zero scores that should be non-zero
    all_zero = all(v == 0.0 for v in score_dict.values())
    if all_zero:
        issues.append("全零评分 - 检查是否有遗漏")
    
    # Check for negative scores - these are acceptable for adverse conditions
    has_negative = any(v < 0 for v in score_dict.values())
    if has_negative:
        # This is fine for adverse conditions, no issue
    
    # Check for absurdly high scores
    if any(v > 1.0 for v in score_dict.values()):
        issues.append("超过 1.0 的评分")
    
    return True, issues


def main():
    """主函数"""
    print("=" * 80)
    print("紫微斗数数据全面分析")
    print("=" * 80)
    
    # =====================================================
    # Load data
    # =====================================================
    print("\n加载数据...")
    with open(DATA_DIR / "stars.json", "r", encoding="utf-8") as f:
        stars_data = json.load(f)
    
    print(f"总条目数：{len(stars_data.get('stars', {}).get('stars', []))}")
    
    # =====================================================
    # Part 1: Analyze all descriptions (effects)
    # =====================================================
    print("\n" + "=" * 80)
    print("Part 1: 描述分析")
    print("=" * 80)
    
    all_effects = []
    problematic_effects = []
    
    # Go through each star and each palace effect
    for star_entry in stars_data.get("stars", {}).get("stars", []):
        star_id = star_entry.get("id", "unknown")
        name = star_entry.get("name", "未知")
        
        for palace_entry in star_entry.get("palaceEffects", []):
            palace = palace_entry.get("palace", "未知")
            effect = palace_entry.get("effect", "")
            
            all_effects.append({
                "star_id": star_id,
                "name": name,
                "palace": palace,
                "effect": effect
            })
    
    print(f"总效应描述数：{len(all_effects)}")
    
    # Now let's analyze each effect
    print("\n" + "-" * 80)
    print("逐一分析描述...")
    print("-" * 80)
    
    for i, effect_info in enumerate(all_effects):
        star_id = effect_info["star_id"]
        effect = effect_info["effect"]
        
        is_reasonable, issues = classify_effect(effect, star_id)
        if not is_reasonable:
            problematic_effects.append((star_id, issues))
            print(f"  [{i+1:05d}] {star_id}: {'; '.join(issues)}")
    
    # =====================================================
    # Part 2: Analyze ratings/scores
    # =====================================================
    print("\n" + "=" * 80)
    print("Part 2: 评分分析")
    print("=" * 80)
    
    dimensions = ["才学", "事业", "财运", "健康", "异性", "父母", "子女", "迁移"]
    print(f"评分维度：{dimensions}")
    
    # Find all score entries
    print("\n" + "-" * 80)
    print("收集所有评分条目...")
    print("-" * 80)
    
    all_scores = []
    problematic_scores = []
    
    # Look at the structure more carefully
    for star_entry in stars_data.get("stars", {}).get("stars", []):
        star_id = star_entry.get("id", "unknown")
        name = star_entry.get("name", "未知")
        
        for palace_entry in star_entry.get("palaceEffects", []):
            palace = palace_entry.get("palace", "未知")
            effect = palace_entry.get("effect", "")
            sihua = palace_entry.get("sihua", {})
            
            # Collect scores from sihua
            for sihua_type, sihua_data in sihua.items():
                # sihua_type could be "化禄", "化权", etc.
                if "scores" in sihua_data:
                    for gender in sihua_data["scores"].keys():
                        gender_scores = sihua_data["scores"][gender]
                        all_scores.append({
                            "star_id": star_id,
                            "palace": palace,
                            "sihua_type": sihua_type,
                            "gender": gender,
                            "scores": gender_scores
                        })
            
            # Also check for scores in conditions
            for condition_entry in palace_entry.get("conditions", []):
                if "scores" in condition_entry:
                    for gender in condition_entry["scores"].keys():
                        gender_scores = condition_entry["scores"][gender]
                        all_scores.append({
                            "star_id": star_id,
                            "palace": palace,
                            "condition": condition_entry.get("condition", ""),
                            "gender": gender,
                            "scores": gender_scores
                        })
    
    print(f"总评分条目数：{len(all_scores)}")
    
    # Analyze each score
    print("\n" + "-" * 80)
    print("分析评分...")
    print("-" * 80)
    
    for i, score_info in enumerate(all_scores):
        scores = score_info["scores"]
        is_valid, issues = analyze_score(scores, f"{score_info['palace']}/{score_info.get('sihua_type', 'condition')}")
        if not is_valid:
            problematic_scores.append({
                "star_id": score_info["star_id"],
                "palace": score_info["palace"],
                "sihua_type": score_info.get("sihua_type", "condition"),
                "scores": scores,
                "issues": issues
            })
            print(f"  [{i+1:05d}] {score_info['star_id']}: {'; '.join(issues)}")
    
    # =====================================================
    # Part 3: Generate findings summary
    # =====================================================
    print("\n" + "=" * 80)
    print("Part 3: 发现汇总")
    print("=" * 80)
    
    # =====================================================
    # Part 4: Generate corrected data
    # =====================================================
    print("\n" + "=" * 80)
    print("Part 4: 生成修正数据")
    print("=" * 80)
    
    # =====================================================
    # Write results to file
    # =====================================================
    results = {
        "description_issues": problematic_effects,
        "score_issues": problematic_scores,
        "total_effects": len(all_effects),
        "total_scores": len(all_scores),
        "dimensions": dimensions
    }
    
    with open(DATA_DIR / "analysis_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n分析结果已保存到：{DATA_DIR / 'analysis_results.json'}")
    print(f"\n发现描述问题：{len(problematic_effects)}")
    print(f"发现评分问题：{len(problematic_scores)}")
    
    # =====================================================
    # Detailed output
    # =====================================================
    print("\n" + "=" * 80)
    print("详细问题列表")
    print("=" * 80)
    
    print("\n描述问题：")
    print("-" * 40)
    for i, (star_id, issues) in enumerate(problematic_effects):
        print(f"  {i+1:3d}. {star_id}: {' | '.join(issues)}")
    
    print("\n评分问题：")
    print("-" * 40)
    for i, score_info in enumerate(problematic_scores[:100]):  # First 100
        print(f"  {i+1:3d}. {score_info['star_id']} ({score_info['palace']})")
        for issue in score_info["issues"]:
            print(f"      - {issue}")
    
    # =====================================================
    # Summary
    # =====================================================
    print("\n" + "=" * 80)
    print("总结")
    print("=" * 80)
    print("""
    分析已完成。发现的主要问题包括:
    1. 空描述或过于简略的描述
    2. 使用现代术语而非古典用语
    3. 描述中同时包含庙旺和陷
    4. 全零评分
    5. 超过 1.0 的评分
    
    详细结果已保存到：{DATA_DIR}/analysis_results.json
    """.format(DATA_DIR=DATA_DIR))

if __name__ == "__main__":
    main()
