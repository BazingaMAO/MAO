#!/usr/bin/env python3
"""
B站稿件数据查询工具
支持获取稿件基础数据和增量统计
"""

import sys
import json
import re
import os
from datetime import datetime, timedelta
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

# 数据存储目录
DATA_DIR = os.path.expanduser("~/.openclaw/workspace/skills/bilibili-video-stats/data")
os.makedirs(DATA_DIR, exist_ok=True)


def get_video_data(bvid):
    """获取B站视频基础数据"""
    url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.bilibili.com",
    }
    
    try:
        req = Request(url, headers=headers)
        with urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))
            
            if data.get('code') != 0:
                return None, f"API错误: {data.get('message', '未知错误')}"
            
            return data['data'], None
    except HTTPError as e:
        return None, f"HTTP错误: {e.code}"
    except URLError as e:
        return None, f"请求失败: {e.reason}"
    except json.JSONDecodeError:
        return None, "解析JSON失败"
    except Exception as e:
        return None, f"错误: {str(e)}"


def extract_bvid(url_or_bvid):
    """从URL或BV号中提取BV号"""
    if url_or_bvid.startswith('BV'):
        return url_or_bvid
    
    # 从URL中提取BV号
    match = re.search(r'BV[a-zA-Z0-9]+', url_or_bvid)
    if match:
        return match.group(0)
    
    return None


def format_number(num):
    """格式化数字显示"""
    if num >= 10000:
        return f"{num/10000:.1f}万"
    return str(num)


def format_duration(seconds):
    """格式化时长"""
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    
    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def save_snapshot(bvid, data):
    """保存数据快照用于计算增量"""
    snapshot_file = os.path.join(DATA_DIR, f"{bvid}.json")
    
    # 读取现有历史数据
    history = []
    if os.path.exists(snapshot_file):
        try:
            with open(snapshot_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
        except:
            history = []
    
    # 添加当前快照
    snapshot = {
        "timestamp": datetime.now().isoformat(),
        "view": data['stat']['view'],
        "like": data['stat']['like'],
        "coin": data['stat']['coin'],
        "favorite": data['stat']['favorite'],
        "share": data['stat']['share'],
        "reply": data['stat']['reply'],
        "danmaku": data['stat']['danmaku'],
    }
    
    history.append(snapshot)
    
    # 只保留最近30天的数据
    cutoff = datetime.now() - timedelta(days=30)
    history = [h for h in history if datetime.fromisoformat(h['timestamp']) > cutoff]
    
    with open(snapshot_file, 'w', encoding='utf-8') as f:
        json.dump(history, f, ensure_ascii=False, indent=2)
    
    return history


def calculate_increments(history, data):
    """计算增量数据"""
    now = datetime.now()
    
    def get_increment(hours):
        cutoff = now - timedelta(hours=hours)
        old_records = [h for h in history if datetime.fromisoformat(h['timestamp']) < cutoff]
        
        if not old_records:
            return None
        
        # 取最接近截止时间的记录
        old_record = max(old_records, key=lambda x: datetime.fromisoformat(x['timestamp']))
        
        return {
            "view": data['stat']['view'] - old_record['view'],
            "like": data['stat']['like'] - old_record['like'],
            "coin": data['stat']['coin'] - old_record['coin'],
            "favorite": data['stat']['favorite'] - old_record['favorite'],
            "share": data['stat']['share'] - old_record['share'],
            "reply": data['stat']['reply'] - old_record['reply'],
            "danmaku": data['stat']['danmaku'] - old_record['danmaku'],
        }
    
    return {
        "1d": get_increment(24),
        "3d": get_increment(72)
    }


def print_results(data, increments):
    """打印结果"""
    stat = data['stat']
    
    print("\n" + "="*60)
    print(f"📺 {data['title']}")
    print("="*60)
    
    print(f"\n【基础信息】")
    print(f"  UP主: {data['owner']['name']} (UID: {data['owner']['mid']})")
    print(f"  BV号: {data['bvid']}")
    print(f"  分区: {data['tname']}")
    print(f"  时长: {format_duration(data['duration'])}")
    print(f"  发布时间: {datetime.fromtimestamp(data['pubdate']).strftime('%Y-%m-%d %H:%M:%S')}")
    
    print(f"\n【播放数据】")
    print(f"  播放量: {format_number(stat['view'])}")
    print(f"  弹幕: {format_number(stat['danmaku'])}")
    print(f"  评论: {format_number(stat['reply'])}")
    print(f"  分享: {format_number(stat['share'])}")
    
    print(f"\n【互动数据】")
    print(f"  点赞: {format_number(stat['like'])}")
    print(f"  投币: {format_number(stat['coin'])}")
    print(f"  收藏: {format_number(stat['favorite'])}")
    
    # 计算综合得分（B站热门算法近似）
    score = (stat['view'] * 1 + stat['like'] * 10 + stat['coin'] * 20 + 
             stat['favorite'] * 15 + stat['share'] * 20 + stat['reply'] * 5 + 
             stat['danmaku'] * 5)
    print(f"  综合热度: {format_number(int(score))}")
    
    # 增量数据
    print(f"\n【增量统计】")
    for period, label in [("1d", "近1天"), ("3d", "近3天")]:
        inc = increments.get(period)
        if inc:
            print(f"  {label}:")
            print(f"    播放 +{format_number(inc['view'])} | 点赞 +{format_number(inc['like'])} | 投币 +{format_number(inc['coin'])} | 收藏 +{format_number(inc['favorite'])}")
        else:
            print(f"  {label}: 暂无历史数据（需要多次查询才能计算增量）")
    
    print("="*60)


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 bilibili_video_stats.py <BV号或视频URL>")
        print("Example: python3 bilibili_video_stats.py BV1xx411c7mD")
        print("         python3 bilibili_video_stats.py https://www.bilibili.com/video/BV1xx411c7mD")
        sys.exit(1)
    
    input_str = sys.argv[1]
    bvid = extract_bvid(input_str)
    
    if not bvid:
        print(f"错误: 无法从 '{input_str}' 中提取BV号")
        sys.exit(1)
    
    print(f"正在查询: {bvid} ...")
    
    data, error = get_video_data(bvid)
    
    if error:
        print(f"查询失败: {error}")
        sys.exit(1)
    
    # 保存快照并计算增量
    history = save_snapshot(bvid, data)
    increments = calculate_increments(history, data)
    
    # 打印结果
    print_results(data, increments)


if __name__ == "__main__":
    main()
