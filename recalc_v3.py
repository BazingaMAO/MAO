#!/usr/bin/env python3
"""
B站UP主创作能力评分计算器 v3.0
- 百分制
- 只看3分钟以上稿件
- 质量为核心，时效衰减更平缓
- 爆款额外加成
"""

import math
import json

def calculate_single_score_v3(play, like, coin, fav, reply, danmaku, duration_min, days_ago):
    """
    v3: 更平缓的时效衰减 + 爆款加成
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
    
    # 权重：播放30% + 认可50% + 互动20%
    w1, w2, w3 = 0.3, 0.5, 0.2
    
    q = p_norm * w1 + e_norm * w2 + i_norm * w3
    
    # v3: 更平缓的时效衰减（半衰期36个月）
    # 且前3个月衰减更少
    months_ago = days_ago / 30
    if months_ago <= 3:
        # 前3个月几乎不衰减
        w_t = 1.0 - 0.05 * months_ago
    else:
        # 3个月后缓慢衰减
        w_t = 0.85 * math.exp(-0.02 * (months_ago - 3))
    
    w_t = max(0.5, w_t)  # 最低保底0.5
    
    base_score = q * w_t
    
    # v3: 爆款加成
    # 100万播放+10分，500万+15分，1000万+20分，封顶+25分
    if play >= 10_000_000:
        viral_bonus = 0.20
    elif play >= 5_000_000:
        viral_bonus = 0.15
    elif play >= 1_000_000:
        viral_bonus = 0.10
    elif play >= 500_000:
        viral_bonus = 0.05
    else:
        viral_bonus = 0
    
    final_q = min(1.0, base_score + viral_bonus)
    
    return final_q

def calculate_creator_score_v3(videos):
    """
    v3: 质量为主，数量为辅
    """
    qualified = [v for v in videos if v['duration_min'] >= 3]
    
    if not qualified:
        return None, 0, "无3分钟以上稿件", 0, 0, 0, 0
    
    scores = []
    for v in qualified:
        s = calculate_single_score_v3(**v)
        if s is not None:
            scores.append(s)
    
    if not scores:
        return None, 0, "无合格稿件", 0, 0, 0, 0
    
    n = len(scores)
    avg_score = sum(scores) / n
    
    # 稳定性系数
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
        quantity_bonus = 3
    elif n == 3:
        quantity_bonus = 5
    elif n <= 5:
        quantity_bonus = 8
    elif n <= 10:
        quantity_bonus = 10
    else:
        quantity_bonus = 12
    
    # 最终得分
    final = avg_score * 100 * stability + quantity_bonus
    final = min(100, final)
    
    # 评级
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
    
    return final, n, grade, avg_score * 100, stability, quantity_bonus

# 读取数据重新计算
with open('/Users/mao/.openclaw/workspace/bilibili_analysis_result.json', 'r') as f:
    data = json.load(f)

up_videos = {}
for v in data['videos']:
    up_name = v['up_name']
    if up_name not in up_videos:
        up_videos[up_name] = []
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
    final, n, grade, quality, stability, bonus = calculate_creator_score_v3(videos)
    fans = data['videos'][[v['up_name'] for v in data['videos']].index(up_name)]['fans']
    
    results.append({
        'up_name': up_name,
        'fans': fans,
        'qualified_count': n,
        'quality_score': round(quality, 1),
        'stability': round(stability, 2),
        'quantity_bonus': bonus,
        'final_score': round(final, 1),
        'grade': grade
    })

results.sort(key=lambda x: x['final_score'], reverse=True)

print("=" * 85)
print("📊 B站UP主创作能力评分报告 (v3.0 - 爆款加成+平缓衰减)")
print("=" * 85)
print(f"\n{'排名':<4} {'UP主':<20} {'粉丝':<9} {'稿':<3} {'质量':<6} {'稳':<5} {'奖':<3} {'总分':<6} {'级':<3}")
print("-" * 85)

for i, r in enumerate(results, 1):
    print(f"{i:<4} {r['up_name']:<20} {r['fans']:<9} {r['qualified_count']:<3} {r['quality_score']:<6} {r['stability']:<5} {r['quantity_bonus']:<3} {r['final_score']:<6} {r['grade']:<3}")

print("=" * 85)
print("\n🎯 重点推荐 (爆款级创作者):")
for r in results[:5]:
    if r['final_score'] >= 95:
        print(f"  • {r['up_name']}: {r['final_score']}分 - {r['grade']}级")
