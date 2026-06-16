#!/usr/bin/env python3
"""
B站UP主创作能力评分 - 最终版 v5.0
"""

import math
import json

def calculate_score(play, like, coin, fav, reply, danmaku, duration_min, days_ago, fans):
    """计算单个稿件得分"""
    if duration_min < 3:
        return None
    
    # 核心指标归一化（更高封顶值，拉开差距）
    p_norm = min(math.log(play + 1) / math.log(10_000_000 + 1), 1.0)  # 1000万封顶
    e_norm = min((fav * 5 + like * 2 + coin * 3) / 500_000, 1.0)      # 50万封顶
    i_norm = min((reply * 3 + danmaku) / 20_000, 1.0)                 # 2万封顶
    
    # 基础分（播放30% + 认可50% + 互动20%）
    q = p_norm * 0.3 + e_norm * 0.5 + i_norm * 0.2
    
    # 时效衰减（平缓，保底75%）
    w_t = max(0.75, math.exp(-0.02 * days_ago / 30))
    
    # 粉丝播放比加成（以小博大）
    ratio = play / fans if fans > 0 else 0
    if ratio >= 200: ratio_bonus = 0.12
    elif ratio >= 100: ratio_bonus = 0.10
    elif ratio >= 50: ratio_bonus = 0.07
    elif ratio >= 20: ratio_bonus = 0.04
    elif ratio >= 10: ratio_bonus = 0.02
    else: ratio_bonus = 0
    
    return min(1.0, q * w_t + ratio_bonus)

def calculate_creator_score(videos, fans):
    """计算UP主综合得分"""
    scores = [calculate_score(**v, fans=fans) for v in videos if v['duration_min'] >= 3]
    scores = [s for s in scores if s is not None]
    
    if not scores:
        return None, 0, "N/A", 0
    
    n = len(scores)
    avg = sum(scores) / n
    
    # 稳定性
    if n > 1:
        std = math.sqrt(sum((s - avg)**2 for s in scores) / n)
        stability = max(0.5, 1 - std / (avg + 0.01))
    else:
        stability = 1.0
    
    # 数量奖励（边际递减）
    bonus = {1: 0, 2: 2, 3: 3, 4: 4, 5: 5}.get(n, 6)
    
    final = min(100, avg * 100 * stability + bonus)
    
    # 评级
    for threshold, grade in [(90, "S+"), (80, "S"), (70, "A"), (60, "B+"), (50, "B"), (40, "C+")]:
        if final >= threshold:
            return final, n, grade, stability
    return final, n, "C", stability

if __name__ == "__main__":
    # 示例
    video = {
        'play': 17_644_631,
        'like': 1_274_018,
        'coin': 612_204,
        'fav': 586_692,
        'reply': 21_736,
        'danmaku': 19_180,
        'duration_min': 7.75,
        'days_ago': 48
    }
    score = calculate_score(**video, fans=245_646)
    print(f"DiDi_OK《牌子》: {score * 100:.1f}分")
