#!/usr/bin/env python3
"""
B站搜索干预 - 异化卡列表获取与解析工具
从 list 接口批量获取已创建的物料配置

用法:
    python fetch_alienation_list.py
    python fetch_alienation_list.py --output ./examples/
    python fetch_alienation_list.py --parse --id 183622
"""

import json
import sys
import argparse
import urllib.request
import urllib.error
from pathlib import Path
from typing import List, Dict

# 默认 API 端点
DEFAULT_LIST_API = "https://manager.bilibili.co/x/admin/feed/card/alienation/list"

def load_cookie():
    """从 cookie.json 加载"""
    cookie_file = Path(__file__).parent.parent / "cookie.json"
    with open(cookie_file, 'r') as f:
        cookies = json.load(f)
    return "; ".join([f"{k}={v}" for k, v in cookies.items()])


def fetch_list(api_url: str = None, page: int = 1, page_size: int = 20) -> List[Dict]:
    """
    获取异化卡列表
    
    Args:
        api_url: API地址
        page: 页码
        page_size: 每页数量
    
    Returns:
        物料列表
    """
    api_url = api_url or DEFAULT_LIST_API
    cookie = load_cookie()
    
    # 构建带分页参数的URL
    separator = '&' if '?' in api_url else '?'
    full_url = f"{api_url}{separator}pn={page}&ps={page_size}"
    
    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Origin': 'https://manager.bilibili.co',
        'Referer': 'https://manager.bilibili.co/ai/traffic/rk1-alienation',
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'Cookie': cookie
    }
    
    req = urllib.request.Request(full_url, headers=headers, method='GET')
    
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
            if result.get('code') == 0:
                return result.get('data', {}).get('list', [])
            else:
                print(f"❌ API 错误: {result.get('message')}")
                return []
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return []


def fetch_detail(card_id: int) -> Dict:
    """
    获取单个物料详情
    
    Args:
        card_id: 物料ID
    
    Returns:
        物料详情
    """
    # 待用户提供详情接口
    detail_api = f"https://manager.bilibili.co/x/admin/feed/card/alienation/detail?id={card_id}"
    
    cookie = load_cookie()
    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Cookie': cookie
    }
    
    req = urllib.request.Request(detail_api, headers=headers)
    
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result if result.get('code') == 0 else {}
    except Exception as e:
        print(f"❌ 获取详情失败: {e}")
        return {}


def analyze_item(item: Dict) -> Dict:
    """
    分析物料配置，提取关键信息
    
    Args:
        item: 物料数据
    
    Returns:
        分析结果
    """
    cover = item.get('cover', {})
    extra = item.get('extra_info', {})
    content = extra.get('content', [])
    
    return {
        'id': item.get('id'),
        'title': item.get('title'),
        'cover_type': cover.get('cover_type'),
        'cover_type_name': {1: '顶Bar', 2: '氛围图', 3: '倒计时'}.get(cover.get('cover_type'), '未知'),
        'theme_color': cover.get('theme_color'),
        'has_content': len(content) > 0,
        'content_count': len(content),
        'content_types': list(set([c.get('child_type') for c in content])),
        'is_avoidance': extra.get('is_avoidance'),
        'fold_mode': cover.get('fold_mode'),
        'has_countdown': cover.get('cover_type') == 3 and cover.get('countdown_time', 0) > 0,
        'has_reserve': cover.get('button_type') == 3,
    }


def save_to_file(item: Dict, output_dir: Path):
    """
    保存物料配置到文件
    
    Args:
        item: 物料数据
        output_dir: 输出目录
    """
    card_id = item.get('id')
    cover_type = item.get('cover', {}).get('cover_type')
    
    filename = f"alienation_{card_id}_type{cover_type}.json"
    filepath = output_dir / filename
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(item, f, indent=2, ensure_ascii=False)
    
    print(f"  💾 已保存: {filepath}")
    return filepath


def main():
    parser = argparse.ArgumentParser(description='获取并解析异化卡物料列表')
    parser.add_argument('--api', help='List API 地址（可选，使用默认）')
    parser.add_argument('--page', '-p', type=int, default=1, help='页码（默认1）')
    parser.add_argument('--page-size', '-s', type=int, default=20, help='每页数量（默认20）')
    parser.add_argument('--output', '-o', default='./examples/', help='输出目录')
    parser.add_argument('--parse', action='store_true', help='解析并显示物料信息')
    parser.add_argument('--save-all', action='store_true', help='保存所有物料到文件')
    parser.add_argument('--id', type=int, help='获取指定ID的物料详情')
    
    args = parser.parse_args()
    
    if args.id:
        # 获取单个物料详情
        print(f"🔍 获取物料 {args.id} 详情...")
        detail = fetch_detail(args.id)
        if detail:
            print(json.dumps(detail, indent=2, ensure_ascii=False))
        return
    
    # 获取列表
    print("📋 获取异化卡列表...")
    print(f"   API: {args.api or DEFAULT_LIST_API}")
    print(f"   页码: {args.page}, 每页: {args.page_size}")
    print()
    
    items = fetch_list(args.api, args.page, args.page_size)
    
    if not items:
        print("❌ 未获取到数据")
        return
    
    print(f"✅ 获取到 {len(items)} 个物料\n")
    
    # 分析物料
    if args.parse or not args.save_all:
        print("📊 物料分析:")
        print("-" * 80)
        for item in items:
            analysis = analyze_item(item)
            print(f"ID: {analysis['id']:<8} | {analysis['cover_type_name']:<6} | "
                  f"内容区: {analysis['content_count']}个 | "
                  f"避让: {analysis['is_avoidance']:<5} | "
                  f"标题: {analysis['title'][:30]}")
            
            if analysis['content_types']:
                print(f"         └─ 类型: {analysis['content_types']}")
        print()
    
    # 保存到文件
    if args.save_all:
        output_dir = Path(args.output)
        output_dir.mkdir(exist_ok=True)
        
        print(f"💾 保存物料到 {output_dir}/")
        for item in items:
            save_to_file(item, output_dir)
        print(f"\n✅ 共保存 {len(items)} 个物料")


if __name__ == "__main__":
    main()
