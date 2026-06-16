#!/usr/bin/env python3
"""重新计算v2评分"""

import json
import math

def calculate_single_score(play, like, coin, fav, reply, danmaku, duration_min, days_ago):
    if duration_min < 3:
        return None
    
    p_norm = min(math.log(play + 1) / math.log(1_000_000 + 1), 1.0)
    engagement = fav * 5 + like * 2 + coin * 3
    e_norm = min(engagement / 10_000, 1.0)
    interaction = reply * 3 + danmaku
    i_norm = min(interaction / 3_000, 1.0)
    
    w1, w2, w3 = 0.3, 0.5, 0.2
    q = p_norm * w1 + e_norm * w2 + i_norm * w3
    w_t = math.exp(-0.05 * (days_ago / 30))
    
    return q * w_t

def calculate_creator_score_v2(videos):
    qualified = [v for v in videos if v['duration_min'] >= 3]
    
    if not qualified:
        return None, 0, "无3分钟以上稿件", 0, 0, 0
    
    scores = []
    for v in qualified:
        s = calculate_single_score(**v)
        if s is not None:
            scores.append(s)
    
    if not scores:
        return None, 0, "无合格稿件", 0, 0, 0
    
    n = len(scores)
    avg_score = sum(scores) / n
    
    if n > 1:
        variance = sum((s - avg_score)**2 for s in scores) / n
        std = math.sqrt(variance)
        stability = max(0.3, 1 - std / (avg_score + 0.01))
    else:
        stability = 1.0
    
    # v2: 数量奖励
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
    
    return final, n, grade, avg_score * 100, stability, quantity_bonus

# 读取数据
with open('/Users/mao/.openclaw/workspace/bilibili_analysis_result.json', 'r') as f:
    data = json.load(f)

# 按UP主分组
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

# 计算v2评分
results = []
for up_name, videos in up_videos.items():
    final, n, grade, quality, stability, bonus = calculate_creator_score_v2(videos)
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

# 按最终得分排序
results.sort(key=lambda x: x['final_score'], reverse=True)

# 打印报告
print("=" * 80)
print("📊 B站UP主创作能力评分报告 (v2.0 - 质量为主)")
print("=" * 80)
print(f"\n{'排名':<4} {'UP主':<20} {'粉丝':<8} {'稿件':<4} {'质量分':<7} {'稳定性':<6} {'奖励':<4} {'总分':<6} {'评级':<4}")
print("-" * 80)

for i, r in enumerate(results, 1):
    print(f"{i:<4} {r['up_name']:<20} {r['fans']:<8} {r['qualified_count']:<4} {r['quality_score']:<7} {r['stability']:<6} {r['quantity_bonus']:<4} {r['final_score']:<6} {r['grade']:<4}")

print("=" * 80)
print("\n📈 关键发现:")
print(f"- 共评估 {len(results)} 位UP主")
print(f"- 单稿最高质量分: {max(r['quality_score'] for r in results):.1f}")
print(f"- 新创作者(单稿)也能获得高分，质量为核心指标")
