#!/usr/bin/env python3
"""
B站搜索干预 - 导航卡获取工具

用法:
    python fetch_navigation.py --list
    python fetch_navigation.py --save-all
"""

import json
import sys
import argparse
import urllib.request
from pathlib import Path
from collections import Counter

API_LIST = "https://manager.bilibili.co/x/admin/feed/card/navigation/list"

def load_cookie():
    cookie_file = Path(__file__).parent.parent / "cookie.json"
    with open(cookie_file, 'r') as f:
        cookies = json.load(f)
    return "; ".join([f"{k}={v}" for k, v in cookies.items()])

def fetch_list(page=1, page_size=20):
    cookie = load_cookie()
    url = f"{API_LIST}?card_id=&keyword=&pn={page}&ps={page_size}"
    
    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Origin': 'https://manager.bilibili.co',
        'Referer': 'https://manager.bilibili.co/ai/traffic/navi-card',
        'Priority': 'u=1, i',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin',
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'Cookie': cookie
    }
    
    req = urllib.request.Request(url, headers=headers)
    
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
            if result.get('code') == 0:
                return result.get('data', {})
            else:
                print(f"❌ API 错误: {result.get('message')}")
                return None
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None

def analyze_card(card):
    """分析导航卡信息"""
    nav = card.get('navigation', {})
    pic_children = nav.get('pic_children', [])
    
    return {
        'card_id': card.get('card_id'),
        'title': card.get('title'),
        'type': card.get('type'),
        'module_count': nav.get('module_count', 0),
        'pic_count': len(pic_children),
        'has_children': bool(nav.get('children')),
        'has_inline': bool(nav.get('inline_children')),
    }

def main():
    parser = argparse.ArgumentParser(description='导航卡获取工具')
    parser.add_argument('--list', '-l', action='store_true', help='显示列表')
    parser.add_argument('--page', '-p', type=int, default=1, help='页码')
    parser.add_argument('--page-size', '-s', type=int, default=20, help='每页数量')
    parser.add_argument('--save-all', action='store_true', help='保存所有数据')
    parser.add_argument('--output', '-o', default='./examples/navigation/', help='输出目录')
    
    args = parser.parse_args()
    
    print("📋 获取导航卡列表...")
    data = fetch_list(args.page, args.page_size)
    
    if not data:
        print("❌ 获取失败")
        return
    
    page_info = data.get('page', {})
    items = data.get('list', [])
    
    print(f"✅ 获取成功！总计: {page_info.get('total')} 个，当前页: {len(items)} 个\n")
    
    if args.list or not args.save_all:
        print("导航卡列表:")
        print("-" * 80)
        
        for item in items[:10]:
            analysis = analyze_card(item)
            type_names = {1: '基础', 2: '图标', 3: '图片', 4: '混合'}
            type_name = type_names.get(analysis['type'], f"类型{analysis['type']}")
            
            print(f"ID: {analysis['card_id']:<8} | 类型: {type_name:<6} | "
                  f"模块: {analysis['module_count']} | 图片项: {analysis['pic_count']} | "
                  f"{analysis['title'][:30]}")
        
        if len(items) > 10:
            print(f"\n... 还有 {len(items)-10} 个")
    
    if args.save_all:
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 保存列表数据
        list_file = output_dir / f"navigation_page{args.page}.json"
        with open(list_file, 'w') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"\n💾 列表数据已保存: {list_file}")
        
        # 保存单个卡片
        for item in items:
            card_id = item.get('card_id')
            card_file = output_dir / f"navigation_{card_id}.json"
            with open(card_file, 'w') as f:
                json.dump(item, f, indent=2, ensure_ascii=False)
        
        print(f"💾 已保存 {len(items)} 个卡片到 {output_dir}")

if __name__ == "__main__":
    main()
