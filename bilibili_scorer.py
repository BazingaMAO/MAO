#!/usr/bin/env python3
"""
B站UP主创作能力评分计算器
百分制，只看3分钟以上稿件
"""

import math

def calculate_single_score(play, like, coin, fav, reply, danmaku, duration_min, days_ago):
    """
    计算单个稿件的得分
    所有指标归一化到0-1
    """
    # 过滤：只统计3分钟以上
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
    
    # 单稿质量分 (0-1)
    q = p_norm * w1 + e_norm * w2 + i_norm * w3
    
    # 时效衰减 (半衰期约14个月)
    w_t = math.exp(-0.05 * (days_ago / 30))
    
    return q * w_t

def calculate_creator_score(videos):
    """
    计算UP主综合创作能力分
    videos: list of dict with keys: play, like, coin, fav, reply, danmaku, duration_min, days_ago
    """
    # 过滤合格稿件
    qualified = [v for v in videos if v['duration_min'] >= 3]
    
    if not qualified:
        return None, 0, "无3分钟以上稿件"
    
    # 计算单稿得分
    scores = []
    for v in qualified:
        s = calculate_single_score(**v)
        if s is not None:
            scores.append(s)
    
    if not scores:
        return None, 0, "无合格稿件"
    
    n = len(scores)
    avg_score = sum(scores) / n
    
    # 稳定性系数 (标准差/均值，越低越稳定)
    if n > 1:
        variance = sum((s - avg_score)**2 for s in scores) / n
        std = math.sqrt(variance)
        stability = max(0, 1 - std / (avg_score + 0.01))
    else:
        stability = 1.0  # 只有1个稿件视为完美稳定
    
    # 数量补偿 (对数压缩，20个封顶)
    quantity = math.log(1 + n) / math.log(21)
    
    # 最终得分 (0-100)
    final = avg_score * stability * quantity * 100
    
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
    
    return final, n, grade

# 示例数据
if __name__ == "__main__":
    # DiDi_OK - 【牌子】
    video1 = {
        'play': 17_644_000,
        'like': 1_274_000,
        'coin': 612_000,
        'fav': 587_000,
        'reply': 19_000,  # 评论
        'danmaku': 16_600,  # 弹幕
        'duration_min': 5,  # 估算
        'days_ago': 49
    }
    
    score = calculate_single_score(**video1)
    print(f"【牌子】单稿得分: {score:.4f} (归一化)")
    print(f"百分制换算: {score * 100:.1f}")
