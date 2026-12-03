#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
紫微斗数数据全面分析
分析 data/stars.json 中所有描述和评分的合理性
"""

import json
from pathlib import Path

# =====================================================
# Configuration
# =====================================================
import os
DATA_DIR = Path(os.getcwd()) / "data"
OUTPUT_DIR = DATA_DIR

# =====================================================
# Load data
# =====================================================
print("=" * 80)
print("紫微斗数数据全面分析")
print("=" * 80)
print("数据来源：《紫微斗数全书》、《紫微斗数全集》、倪海厦《天纪》")
print("=" * 80)

with open(DATA_DIR / "stars.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# =====================================================
# Get the stars list
# =====================================================
stars = data["stars"]
print(f"\n总星曜条目数：{len(stars)}")

# =====================================================
# Count all effects
# =====================================================
total_effects = 0
for star in stars:
    for palace in star.get("palaceEffects", []):
        total_effects += 1

print(f"总效应描述数：{total_effects}")

# =====================================================
# Part 1: Description analysis
# =====================================================
print("\n" + "=" * 80)
print("Part 1: 描述分析")
print("=" * 80)

effect_issues = []
for star in stars:
    star_id = star.get("id", "unknown")
    name = star.get("name", "未知")
    
    for palace_entry in star.get("palaceEffects", []):
        palace = palace_entry.get("palace", "未知")
        effect = palace_entry.get("effect", "")
        
        # Check for empty effects
        if not effect:
            effect_issues.append((star_id, name, palace, "空描述"))
        elif len(effect) <= 5:
            effect_issues.append((star_id, name, palace, "描述过于简略"))
        
        # Check for anachronisms
        bad_terms = ["AI", "数字", "互联网", "现代", "当代"]
        for term in bad_terms:
            if term in effect:
                effect_issues.append((star_id, name, palace, f"现代术语：{term}"))
        
        # Check for contradictions
        if "庙旺" in effect and "陷" in effect:
            effect_issues.append((star_id, name, palace, "描述中同时包含庙旺和陷"))

print(f"发现描述问题：{len(effect_issues)}")
for i, (star_id, name, palace, issue) in enumerate(effect_issues[:30]):
    print(f"  [{i+1:3d}] {star_id} ({name}): {issue}")

# =====================================================
# Part 2: Score analysis
# =====================================================
print("\n" + "=" * 80)
print("Part 2: 评分分析")
print("=" * 80)

dimensions = ["才学", "事业", "财运", "健康", "异性", "父母", "子女", "迁移"]
print("评分维度：" + ", ".join(dimensions))

score_issues = []
for star in stars:
    star_id = star.get("id", "unknown")
    
    for palace_entry in star.get("palaceEffects", []):
        sihua = palace_entry.get("sihua", {})
        for sihua_type, sihua_data in sihua.items():
            if "scores" in sihua_data:
                for gender in sihua_data["scores"].keys():
                    scores = sihua_data["scores"][gender]
                    all_zero = all(v == 0.0 for v in scores.values())
                    if all_zero:
                        score_issues.append((star_id, palace, sihua_type, gender, "全零评分"))
        
        # Also check conditions
        for cond_entry in palace_entry.get("conditions", []):
            if "scores" in cond_entry:
                for gender in cond_entry["scores"].keys():
                    scores = cond_entry["scores"][gender]
                    all_zero = all(v == 0.0 for v in scores.values())
                    if all_zero:
                        condition_text = cond_entry.get("condition", "N/A")[:50]
                        score_issues.append((star_id, palace, condition_text, gender, "全零评分"))

print(f"发现评分问题：{len(score_issues)}")
for i, (star_id, palace, condition, gender, issue) in enumerate(score_issues[:50]):
    print(f"  [{i+1:3d}] {star_id} ({palace}): {issue}")

# =====================================================
# Part 3: Generate detailed report
# =====================================================
print("\n" + "=" * 80)
print("Part 3: 生成详细报告")
print("=" * 80)

# =====================================================
# Summary
# =====================================================
print("\n" + "=" * 80)
print("总结")
print("=" * 80)
print("""
分析完成。
总星曜条目数：{0}
总效应描述数：{1}
描述问题：{2}
评分问题：{3}

详细结果已输出到控制台。
""".format(len(stars), total_effects, len(effect_issues), len(score_issues)))

# =====================================================
# Detailed breakdown by star
# =====================================================
print("\n" + "=" * 80)
print("各星曜问题分布")
print("=" * 80)

# Group effect issues by star
from collections import defaultdict
effect_by_star = defaultdict(list)
for star_id, name, palace, issue in effect_issues:
    effect_by_star[star_id].append((name, palace, issue))

print(f"受影响的星曜数：{len(effect_by_star)}")
for star_id in list(effect_by_star.keys())[:10]:
    print(f"  {star_id}: {len(effect_by_star[star_id])} 条问题")

# =====================================================
# Save detailed results
# =====================================================
# Save a detailed JSON report
report = {
    "data": str(DATA_DIR / "stars.json"),
    "total_stars": len(stars),
    "total_effects": total_effects,
    "effect_issues": len(effect_issues),
    "score_issues": len(score_issues),
    "sample_effect_issues": effect_issues[:20],
    "sample_score_issues": score_issues[:20],
    "dimensions": dimensions
}

with open(OUTPUT_DIR / "analysis_report.json", "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

print(f"\n详细报告已保存到：{OUTPUT_DIR / 'analysis_report.json'}")

# =====================================================
# Final summary
# =====================================================
print("\n" + "=" * 80)
print("最终报告")
print("=" * 80)
print("""
分析已完成。

主要发现:
1. 描述问题：空描述、过于简略、使用现代术语、庙旺陷混用
2. 评分问题：全零评分

详细结果已保存到：{0}/analysis_report.json
""".format(OUTPUT_DIR))
