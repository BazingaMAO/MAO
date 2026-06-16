#!/usr/bin/env python3
"""
B站UP主创作能力评分计算器 v2.0
- 百分制
- 只看3分钟以上稿件
- 质量为主，数量为辅（便于发现新创作者）
"""

import math
import json

def calculate_single_score(play, like, coin, fav, reply, danmaku, duration_min, days_ago):
    """
    计算单个稿件的得分 (0-1)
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
    
    # 时效衰减 (半衰期约14个月)
    w_t = math.exp(-0.05 * (days_ago / 30))
    
    return q * w_t

def calculate_creator_score_v2(videos):
    """
    v2: 质量为主，数量为辅
    """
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
    
    # 稳定性系数 (标准差/均值)
    if n > 1:
        variance = sum((s - avg_score)**2 for s in scores) / n
        std = math.sqrt(variance)
        stability = max(0.3, 1 - std / (avg_score + 0.01))  # 最低0.3保底
    else:
        stability = 1.0
    
    # v2: 数量奖励（边际递减，5个封顶）
    # 1个=0分, 2个=3分, 3个=5分, 5个=8分, 10个=10分封顶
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
        quantity_bonus = 12  # 10个以上封顶
    
    # 最终得分 = 质量分×100×稳定性 + 数量奖励
    final = avg_score * 100 * stability + quantity_bonus
    
    # 封顶100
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

if __name__ == "__main__":
    # 测试用例
    test_videos = [
        # 高质量单稿UP主
        {'play': 500000, 'like': 30000, 'coin': 15000, 'fav': 12000, 'reply': 2000, 'danmaku': 1500, 'duration_min': 5, 'days_ago': 30},
    ]
    
    score, n, grade, quality, stability, bonus = calculate_creator_score_v2(test_videos)
    print(f"单稿高质量UP主: {score:.1f}分 ({grade})")
    print(f"  - 质量分: {quality:.1f}, 稳定性: {stability:.2f}, 数量奖励: {bonus}")
    
    # 3个高质量稿件UP主
    test_videos3 = [
        {'play': 500000, 'like': 30000, 'coin': 15000, 'fav': 12000, 'reply': 2000, 'danmaku': 1500, 'duration_min': 5, 'days_ago': 30},
        {'play': 400000, 'like': 25000, 'coin': 12000, 'fav': 10000, 'reply': 1500, 'danmaku': 1200, 'duration_min': 4, 'days_ago': 60},
        {'play': 300000, 'like': 20000, 'coin': 10000, 'fav': 8000, 'reply': 1000, 'danmaku': 800, 'duration_min': 6, 'days_ago': 90},
    ]
    
    score, n, grade, quality, stability, bonus = calculate_creator_score_v2(test_videos3)
    print(f"\n3稿高质量UP主: {score:.1f}分 ({grade})")
    print(f"  - 质量分: {quality:.1f}, 稳定性: {stability:.2f}, 数量奖励: {bonus}")
