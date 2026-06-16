#!/usr/bin/env python3
"""
B站UP主创作能力评分计算器 v4.0
- 百分制
- 只看3分钟以上稿件
- 粉丝播放比奖励（以小博大）
- 平缓时效衰减
"""

import math
import json

def calculate_single_score_v4(play, like, coin, fav, reply, danmaku, duration_min, days_ago, fans):
    """
    v4: 粉丝播放比加成 + 平缓衰减
    """
    if duration_min < 3:
        return None
    
    # 播放归一化 (100万=1.0)
    p_norm = min(math.log(play + 1) / math.log(1_000_000 + 1), 1.0)
    
    # 认可度归一化 (封顶10000分)
    engagement = fav * 5 + like * 2 + coin * 3
    e_norm = min(engagement / 10_000, 1.0)
    
    # 互动度归一化 (封顶3000分)  
    interaction = reply * 3 + danmaku
    i_norm = min(interaction / 3_000, 1.0)
    
    # 权重
    w1, w2, w3 = 0.3, 0.5, 0.2
    
    q = p_norm * w1 + e_norm * w2 + i_norm * w3
    
    # v4: 平缓时效衰减（半衰期24个月）
    months_ago = days_ago / 30
    w_t = math.exp(-0.03 * months_ago)
    w_t = max(0.7, w_t)  # 最低保底0.7
    
    base_score = q * w_t
    
    # v4: 粉丝播放比奖励
    # 播放/粉丝比值越高，奖励越多
    # 比值 = 播放/粉丝
    # 比值 > 100: +15分
    # 比值 50-100: +10分
    # 比值 20-50: +5分
    # 比值 10-20: +2分
    if fans > 0:
        ratio = play / fans
        if ratio >= 100:
            ratio_bonus = 0.15
        elif ratio >= 50:
            ratio_bonus = 0.10
        elif ratio >= 20:
            ratio_bonus = 0.05
        elif ratio >= 10:
            ratio_bonus = 0.02
        else:
            ratio_bonus = 0
    else:
        ratio_bonus = 0
    
    final_q = min(1.0, base_score + ratio_bonus)
    
    return final_q

def calculate_creator_score_v4(videos, fans):
    """
    v4: 质量为主，粉丝播放比加成
    """
    qualified = [v for v in videos if v['duration_min'] >= 3]
    
    if not qualified:
        return None, 0, "无3分钟以上稿件", 0, 0, 0, 0, 0
    
    scores = []
    ratios = []
    for v in qualified:
        ratio = v['play'] / fans if fans > 0 else 0
        ratios.append(ratio)
        s = calculate_single_score_v4(**v, fans=fans)
        if s is not None:
            scores.append(s)
    
    if not scores:
        return None, 0, "无合格稿件", 0, 0, 0, 0, 0
    
    n = len(scores)
    avg_score = sum(scores) / n
    avg_ratio = sum(ratios) / len(ratios) if ratios else 0
    
    # 稳定性
    if n > 1:
        variance = sum((s - avg_score)**2 for s in scores) / n
        std = math.sqrt(variance)
        stability = max(0.5, 1 - std / (avg_score + 0.01))
    else:
        stability = 1.0
    
    # 数量奖励
    if n == 1:
        quantity_bonus = 0
    elif n == 2:
        quantity_bonus = 2
    elif n == 3:
        quantity_bonus = 4
    elif n <= 5:
        quantity_bonus = 6
    else:
        quantity_bonus = 8
    
    final = avg_score * 100 * stability + quantity_bonus
    final = min(100, final)
    
    if final >= 90:
        grade = "S+"
    elif final >= 80:
        grade = "S"
    elif final >= 70:
        grade = "A"
    elif final >= 60:
        grade = "B+"
    elif final >= 50:
        grade = "B"
    elif final >= 40:
        grade = "C+"
    elif final >= 30:
        grade = "C"
    else:
        grade = "D"
    
    return final, n, grade, avg_score * 100, stability, quantity_bonus, avg_ratio

# 读取数据
with open('/Users/mao/.openclaw/workspace/bilibili_analysis_result.json', 'r') as f:
    data = json.load(f)

up_videos = {}
up_fans = {}
for v in data['videos']:
    up_name = v['up_name']
    if up_name not in up_videos:
        up_videos[up_name] = []
        up_fans[up_name] = v['fans']
    up_videos[up_name].append({
        'play': v['play'],
        'like': v['like'],
        'coin': v['coin'],
        'fav': v['fav'],
        'reply': v['reply'],
        'danmaku': v['danmaku'],
        'duration_min': v['duration_min'],
        'days_ago': v['days_ago']
    })

results = []
for up_name, videos in up_videos.items():
    fans = up_fans[up_name]
    final, n, grade, quality, stability, bonus, ratio = calculate_creator_score_v4(videos, fans)
    
    results.append({
        'up_name': up_name,
        'fans': fans,
        'qualified_count': n,
        'quality_score': round(quality, 1),
        'stability': round(stability, 2),
        'quantity_bonus': bonus,
        'play_fans_ratio': round(ratio, 1),
        'final_score': round(final, 1),
        'grade': grade
    })

results.sort(key=lambda x: x['final_score'], reverse=True)

print("=" * 95)
print("📊 B站UP主创作能力评分报告 (v4.0 - 粉丝播放比加成)")
print("=" * 95)
print(f"\n{'排名':<4} {'UP主':<20} {'粉丝':<9} {'播放/粉':<8} {'质量':<6} {'稳':<5} {'奖':<3} {'总分':<6} {'级':<3}")
print("-" * 95)

for i, r in enumerate(results, 1):
    print(f"{i:<4} {r['up_name']:<20} {r['fans']:<9} {r['play_fans_ratio']:<8} {r['quality_score']:<6} {r['stability']:<5} {r['quantity_bonus']:<3} {r['final_score']:<6} {r['grade']:<3}")

print("=" * 95)
print("\n🎯 重点推荐 (粉丝播放比高的潜力创作者):")
for r in results[:10]:
    if r['play_fans_ratio'] >= 50:
        print(f"  • {r['up_name']}: {r['final_score']}分, 播放/粉丝比={r['play_fans_ratio']}")
