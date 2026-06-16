#!/usr/bin/env python3
"""
搜索干预投放自动创建脚本
"""
import json
import requests
import sys
import os
from datetime import datetime
import urllib3
urllib3.disable_warnings()

# 配置
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COOKIE_FILE = os.path.join(SCRIPT_DIR, '..', 'cookie.json')
API_BASE = 'https://manager.bilibili.co/x/admin/manager/search'

def load_cookies():
    """加载 Cookie"""
    try:
        with open(COOKIE_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ 无法加载 Cookie: {e}")
        return None

def create_intervention(config, cookies):
    """创建搜索干预投放"""
    url = f'{API_BASE}/spread/add'
    
    # 对 cookie 值进行编码处理
    import urllib.parse
    cookie_parts = []
    for k, v in cookies.items():
        # 尝试编码，如果失败则跳过
        try:
            # 如果值已经是latin-1兼容的，直接使用
            v.encode('latin-1')
            cookie_parts.append(f"{k}={v}")
        except UnicodeEncodeError:
            # 跳过包含非latin-1字符的cookie值
            print(f"⚠️ 跳过包含特殊字符的 cookie: {k}")
            continue
    
    cookie_str = '; '.join(cookie_parts)
    
    headers = {
        'authority': 'manager.bilibili.co',
        'accept': 'application/json, text/plain, */*',
        'content-type': 'application/json',
        'cookie': cookie_str,
        'referer': 'https://manager.bilibili.co/',
        'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    }
    
    try:
        resp = requests.post(url, json=config, headers=headers, timeout=30, verify=False)
        print(f"  HTTP状态: {resp.status_code}")
        print(f"  原始响应: {resp.text[:200]}")
        return resp.json()
    except Exception as e:
        return {'code': -999, 'message': f'请求异常: {e}'}

def main():
    print("🚀 搜索干预投放创建工具")
    print("=" * 50)
    
    # 加载 Cookie
    cookies = load_cookies()
    if not cookies:
        sys.exit(1)
    
    # 投放配置（根据截图）
    config = {
        "plan_id": 0,
        "article_id": "187836",  # 卡片ID
        "card_type": 17,  # 异化卡
        "title": "【test】联欢会氛围卡-直播",
        "queries": ["繁繁繁繁繁繁test"],  # 搜索关键词
        "platform": 1,  # APP
        "search_group": "main_search",  # 主搜索
        "position": 1,  # rk1
        "start_time": "2026-04-21 00:00:00",
        "end_time": "2026-04-21 01:00:00",
        "group_id": "OGV-综艺",  # 业务分组
        "apply_reason": "OGV营收",
        "android_version": ">5210020",
        "iphone_version": ">6510",
        "check": 1,  # 待审核
        "deliver_status": 0  # 待投放
    }
    
    print(f"\n📋 投放配置:")
    print(f"  卡片ID: {config['article_id']}")
    print(f"  卡片标题: {config['title']}")
    print(f"  关键词: {config['queries']}")
    print(f"  平台: APP (Android+iPhone)")
    print(f"  位置: RK1")
    print(f"  时间: {config['start_time']} ~ {config['end_time']}")
    print(f"  业务组: {config['group_id']}")
    
    print(f"\n🚀 正在创建投放...")
    result = create_intervention(config, cookies)
    
    print(f"\n📤 响应结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    if result.get('code') == 0:
        spread_id = result.get('data', {}).get('id') or result.get('data', {}).get('spread_id')
        print(f"\n✅ 投放创建成功！")
        if spread_id:
            print(f"   投放ID: {spread_id}")
        print(f"   状态: 待审核")
        
        # 保存结果
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        result_file = f'spread_created_{timestamp}.json'
        with open(result_file, 'w') as f:
            json.dump({
                'config': config,
                'response': result,
                'created_at': datetime.now().isoformat()
            }, f, ensure_ascii=False, indent=2)
        print(f"\n💾 结果已保存到: {result_file}")
        
        return 0
    else:
        print(f"\n❌ 创建失败: {result.get('message', '未知错误')} (code: {result.get('code')})")
        
        if result.get('code') == -401:
            print("\n💡 Cookie 可能已过期")
        
        return 1

if __name__ == '__main__':
    sys.exit(main())
