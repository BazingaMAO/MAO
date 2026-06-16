#!/usr/bin/env python3
"""
批量抓取B站视频数据并计算创作能力评分
"""

import requests
import re
import json
import time
import math
from collections import defaultdict

# BV号列表
bv_list = [
    "BV11mFLziEyP", "BV1zx6nB4EoD", "BV18APGzCEXC", "BV1eMrkBGEAA", "BV19KzXBiEZk",
    "BV1W1FiztEqN", "BV1sUcgzWEux", "BV12mP9z9Ec1", "BV1b7ZsBcEc6", "BV1CTApzoEVd",
    "BV1a9ZLByEJS", "BV1rKZYB6EQ7", "BV1jCZVBCE5G", "BV1im67B1EUm", "BV1aYZAB6Eaf",
    "BV1VKwSzJEhC", "BV1VbPMzgEqV", "BV1jGZMB8Et4", "BV1GcZEBmExG", "BV1aYrnB1EgL"
]

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://www.bilibili.com/'
}

def parse_count(text):
    """解析播放量/点赞等数字"""
    if not text:
        return 0
    text = str(text).strip()
    # 处理"万"、"亿"
    if '万' in text:
        return int(float(text.replace('万', '')) * 10000)
    if '亿' in text:
        return int(float(text.replace('亿', '')) * 100000000)
    # 处理纯数字
    match = re.search(r'(\d+(?:,\d+)*)', text.replace(',', ''))
    return int(match.group(1)) if match else 0

def parse_duration(duration_str):
    """解析时长，返回分钟数"""
    if not duration_str:
        return 0
    parts = duration_str.strip().split(':')
    if len(parts) == 2:
        return int(parts[0]) + int(parts[1]) / 60
    elif len(parts) == 3:
        return int(parts[0]) * 60 + int(parts[1]) + int(parts[2]) / 60
    return 0

def fetch_video_data(bvid):
    """抓取单个视频数据"""
    url = f"https://www.bilibili.com/video/{bvid}"
    try:
        resp = requests.get(url, headers=headers, timeout=15)
        html = resp.text
        
        # 提取__INITIAL_STATE__
        match = re.search(r'window\.__INITIAL_STATE__\s*=\s*({.+?});', html)
        if match:
            data = json.loads(match.group(1))
            
            video_info = data.get('videoData', {})
            stat = video_info.get('stat', {})
            
            # UP主信息
            owner = video_info.get('owner', {})
            up_name = owner.get('name', '')
            up_mid = owner.get('mid', '')
            
            # 视频数据
            title = video_info.get('title', '')
            play = stat.get('view', 0)
            like = stat.get('like', 0)
            coin = stat.get('coin', 0)
            fav = stat.get('favorite', 0)
            reply = stat.get('reply', 0)
            danmaku = stat.get('danmaku', 0)
            duration = video_info.get('duration', 0)  # 秒
            duration_min = duration / 60
            
            # 发布时间
            pubdate = video_info.get('pubdate', 0)
            days_ago = (time.time() - pubdate) / (24 * 3600)
            
            # 获取粉丝数（需要额外请求）
            fans = 0
            try:
                fans_url = f"https://api.bilibili.com/x/relation/stat?vmid={up_mid}"
                fans_resp = requests.get(fans_url, headers=headers, timeout=10)
                fans_data = fans_resp.json()
                if fans_data.get('data'):
                    fans = fans_data['data'].get('follower', 0)
            except:
                pass
            
            return {
                'bvid': bvid,
                'title': title[:50],
                'up_name': up_name,
                'up_mid': up_mid,
                'fans': fans,
                'play': play,
                'like': like,
                'coin': coin,
                'fav': fav,
                'reply': reply,
                'danmaku': danmaku,
                'duration_min': duration_min,
                'days_ago': days_ago
            }
        else:
            return {'bvid': bvid, 'error': '未找到INITIAL_STATE'}
    except Exception as e:
        return {'bvid': bvid, 'error': str(e)}

# 评分公式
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

def calculate_creator_score(videos):
    qualified = [v for v in videos if v['duration_min'] >= 3]
    
    if not qualified:
        return None, 0, 0, 0, "无3分钟以上稿件"
    
    scores = []
    for v in qualified:
        s = calculate_single_score(
            v['play'], v['like'], v['coin'], v['fav'],
            v['reply'], v['danmaku'], v['duration_min'], v['days_ago']
        )
        if s is not None:
            scores.append(s)
    
    if not scores:
        return None, 0, 0, 0, "无合格稿件"
    
    n = len(scores)
    avg_score = sum(scores) / n
    
    if n > 1:
        variance = sum((s - avg_score)**2 for s in scores) / n
        std = math.sqrt(variance)
        stability = max(0, 1 - std / (avg_score + 0.01))
    else:
        stability = 1.0
    
    quantity = math.log(1 + n) / math.log(21)
    final = avg_score * stability * quantity * 100
    
    if final >= 90: grade = "S+"
    elif final >= 80: grade = "S"
    elif final >= 70: grade = "A"
    elif final >= 60: grade = "B+"
    elif final >= 50: grade = "B"
    elif final >= 40: grade = "C+"
    elif final >= 30: grade = "C"
    else: grade = "D"
    
    return final, n, avg_score, stability, grade

# 主程序
print("开始抓取20个视频数据...\n")

all_videos = []
for i, bv in enumerate(bv_list, 1):
    print(f"[{i}/20] 抓取 {bv}...", end=" ")
    data = fetch_video_data(bv)
    if 'error' not in data:
        print(f"✓ {data['up_name'][:15]} - {data['title'][:30]}...")
        all_videos.append(data)
    else:
        print(f"✗ {data['error']}")
    time.sleep(0.5)

print(f"\n成功抓取 {len(all_videos)} 个视频\n")

# 按UP主分组
up_videos = defaultdict(list)
for v in all_videos:
    up_videos[v['up_name']].append(v)

# 计算每个UP主的评分
results = []
print("=" * 80)
print("UP主创作能力评分结果")
print("=" * 80)

for up_name, videos in up_videos.items():
    fans = videos[0]['fans']
    final, qualified_count, avg_score, stability, grade = calculate_creator_score(videos)
    
    results.append({
        'up_name': up_name,
        'fans': fans,
        'qualified_count': qualified_count,
        'avg_score': avg_score * 100 if avg_score else 0,
        'stability': stability,
        'final_score': final,
        'grade': grade
    })
    
    print(f"\nUP主: {up_name}")
    print(f"  粉丝数: {fans:,}")
    print(f"  合格稿件数: {qualified_count}")
    print(f"  平均得分: {avg_score * 100:.1f}" if avg_score else "  平均得分: N/A")
    print(f"  稳定性: {stability:.3f}")
    print(f"  最终评分: {final:.1f}")
    print(f"  评级: {grade}")

# 按评分排序
results.sort(key=lambda x: x['final_score'] if x['final_score'] else 0, reverse=True)

print("\n" + "=" * 80)
print("排行榜")
print("=" * 80)
print(f"{'排名':<4} {'UP主':<20} {'粉丝数':<12} {'合格稿':<6} {'平均分':<8} {'稳定性':<8} {'最终分':<8} {'评级':<4}")
print("-" * 80)

for i, r in enumerate(results, 1):
    print(f"{i:<4} {r['up_name'][:18]:<20} {r['fans']:<12,} {r['qualified_count']:<6} "
          f"{r['avg_score']:<8.1f} {r['stability']:<8.3f} {r['final_score']:<8.1f} {r['grade']:<4}")

# 保存详细数据
with open('/Users/mao/.openclaw/workspace/bilibili_analysis_result.json', 'w', encoding='utf-8') as f:
    json.dump({
        'videos': all_videos,
        'up_scores': results
    }, f, ensure_ascii=False, indent=2)

print("\n详细数据已保存到 bilibili_analysis_result.json")
