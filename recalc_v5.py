#!/usr/bin/env python3
"""
B站UP主创作能力评分计算器 v5.0
- 百分制
- 只看3分钟以上稿件
- 粉丝播放比加成
- 更高封顶值以拉开差距
"""

import math
import json

def calculate_single_score_v5(play, like, coin, fav, reply, danmaku, duration_min, days_ago, fans):
    if duration_min < 3:
        return None
    
    # v5: 提高封顶值，让数据拉开差距
    # 播放归一化 (1000万=1.0)
    p_norm = min(math.log(play + 1) / math.log(10_000_000 + 1), 1.0)
    
    # 认可度归一化 (封顶50万分)
    engagement = fav * 5 + like * 2 + coin * 3
    e_norm = min(engagement / 500_000, 1.0)
    
    # 互动度归一化 (封顶2万分)  
    interaction = reply * 3 + danmaku
    i_norm = min(interaction / 20_000, 1.0)
    
    # 权重
    w1, w2, w3 = 0.3, 0.5, 0.2
    
    q = p_norm * w1 + e_norm * w2 + i_norm * w3
    
    # 平缓时效衰减
    months_ago = days_ago / 30
    w_t = math.exp(-0.02 * months_ago)
    w_t = max(0.75, w_t)
    
    base_score = q * w_t
    
    # 粉丝播放比奖励（更细致的分档）
    if fans > 0:
        ratio = play / fans
        if ratio >= 200:
            ratio_bonus = 0.12
        elif ratio >= 100:
            ratio_bonus = 0.10
        elif ratio >= 50:
            ratio_bonus = 0.07
        elif ratio >= 20:
            ratio_bonus = 0.04
        elif ratio >= 10:
            ratio_bonus = 0.02
        else:
            ratio_bonus = 0
    else:
        ratio_bonus = 0
    
    final_q = min(1.0, base_score + ratio_bonus)
    
    return final_q, p_norm, e_norm, i_norm

def calculate_creator_score_v5(videos, fans):
    qualified = [v for v in videos if v['duration_min'] >= 3]
    
    if not qualified:
        return None, 0, "无3分钟以上稿件", 0, 0, 0, 0, 0, 0, 0
    
    scores = []
    p_norms = []
    e_norms = []
    i_norms = []
    
    for v in qualified:
        s, p, e, i = calculate_single_score_v5(**v, fans=fans)
        if s is not None:
            scores.append(s)
            p_norms.append(p)
            e_norms.append(e)
            i_norms.append(i)
    
    if not scores:
        return None, 0, "无合格稿件", 0, 0, 0, 0, 0, 0, 0
    
    n = len(scores)
    avg_score = sum(scores) / n
    avg_p = sum(p_norms) / n
    avg_e = sum(e_norms) / n
    avg_i = sum(i_norms) / n
    
    if n > 1:
        variance = sum((s - avg_score)**2 for s in scores) / n
        std = math.sqrt(variance)
        stability = max(0.5, 1 - std / (avg_score + 0.01))
    else:
        stability = 1.0
    
    if n == 1:
        quantity_bonus = 0
    elif n == 2:
        quantity_bonus = 2
    elif n <= 3:
        quantity_bonus = 3
    elif n <= 5:
        quantity_bonus = 5
    else:
        quantity_bonus = 6
    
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
    
    return final, n, grade, avg_score * 100, stability, quantity_bonus, avg_p, avg_e, avg_i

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
    final, n, grade, quality, stability, bonus, p, e, i = calculate_creator_score_v5(videos, fans)
    ratio = videos[0]['play'] / fans if fans > 0 else 0
    
    results.append({
        'up_name': up_name,
        'fans': fans,
        'qualified_count': n,
        'p_norm': round(p, 2),
        'e_norm': round(e, 2),
        'i_norm': round(i, 2),
        'quality_score': round(quality, 1),
        'stability': round(stability, 2),
        'play_fans_ratio': round(ratio, 0),
        'final_score': round(final, 1),
        'grade': grade
    })

results.sort(key=lambda x: x['final_score'], reverse=True)

print("=" * 110)
print("📊 B站UP主创作能力评分报告 (v5.0 - 高封顶值)")
print("=" * 110)
print(f"\n{'排名':<4} {'UP主':<18} {'粉丝':<8} {'播放/粉':<7} {'播放':<5} {'认可':<5} {'互动':<5} {'总分':<6} {'级':<3}")
print("-" * 110)

for i, r in enumerate(results, 1):
    print(f"{i:<4} {r['up_name']:<18} {r['fans']:<8} {r['play_fans_ratio']:<7} {r['p_norm']:<5} {r['e_norm']:<5} {r['i_norm']:<5} {r['final_score']:<6} {r['grade']:<3}")

print("=" * 110)
print("\n📈 评分构成说明:")
print("  • 播放: 归一化到1000万封顶")
print("  • 认可: (收藏×5+点赞×2+投币×3) 归一化到50万封顶")
print("  • 互动: (评论×3+弹幕) 归一化到2万封顶")
print("  • 粉丝播放比: 播放/粉丝，以小博大加分")
print("  • 时效衰减: 更平缓，最低保底75%")
