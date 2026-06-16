#!/usr/bin/env python3
"""
导航卡自动创建脚本
支持从配置文件批量创建
"""
import json
import requests
import sys
import os
import urllib3
urllib3.disable_warnings()

# 配置
COOKIE_FILE = os.path.join(os.path.dirname(__file__), '..', 'cookie.json')
API_URL = 'https://manager.bilibili.co/x/admin/feed/card/navigation/add'
TEST_URL = 'https://manager.bilibili.co/x/admin/feed/card/navigation/list?pn=1&ps=5'

def load_cookies():
    """加载 Cookie"""
    try:
        with open(COOKIE_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ 无法加载 Cookie: {e}")
        return None

def test_cookie_valid(cookies):
    """测试 Cookie 是否有效"""
    headers = {
        'referer': 'https://manager.bilibili.co/',
        'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    }
    try:
        resp = requests.get(TEST_URL, headers=headers, cookies=cookies, timeout=10, verify=False)
        result = resp.json()
        return result.get('code') == 0
    except Exception as e:
        print(f"⚠️ 测试请求异常: {e}")
        return False

def create_navigation_card(config, cookies):
    """创建导航卡"""
    headers = {
        'authority': 'manager.bilibili.co',
        'accept': 'application/json, text/plain, */*',
        'content-type': 'application/json',
        'referer': 'https://manager.bilibili.co/',
        'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36'
    }
    
    try:
        resp = requests.post(API_URL, json=config, headers=headers, cookies=cookies, timeout=30, verify=False)
        result = resp.json()
        return result
    except Exception as e:
        return {'code': -999, 'message': f'请求异常: {e}'}

def main():
    print("🚀 导航卡自动创建工具")
    print("=" * 50)
    
    # 加载 Cookie
    cookies = load_cookies()
    if not cookies:
        print("\n❌ 请先更新 Cookie:")
        print(f"   cd {os.path.dirname(os.path.dirname(__file__))} && ./auto_update_cookie.sh")
        sys.exit(1)
    
    # 测试 Cookie
    print("\n🔍 测试 Cookie 有效性...")
    if not test_cookie_valid(cookies):
        print("❌ Cookie 已失效，请先更新")
        print(f"   cd {os.path.dirname(os.path.dirname(__file__))} && ./smart_cookie_manager.sh")
        sys.exit(1)
    
    print("✅ Cookie 有效\n")
    
    # 默认配置：2026大年初一联欢
    default_config = {
        "id": 0,
        "type": 3,
        "title": "2026大年初一联欢",
        "desc": "",
        "cover": {
            "cover_type": 2,
            "sun_pic": "https://i0.hdslb.com/bfs/archive/9c0ebe3e9f12f7984e62952d550be11424c3a9d7.jpg",
            "night_pic": "https://i0.hdslb.com/bfs/archive/9c0ebe3e9f12f7984e62952d550be11424c3a9d7.jpg",
            "width": 0,
            "height": 0,
            "color_type": 0,
            "color_value": ""
        },
        "navigation": {
            "module_count": 3,
            "children": None,
            "inline_children": None,
            "pic_children": [
                {
                    "title": "嘉宾阵容",
                    "re_type": 1,
                    "re_value": "https://www.bilibili.com/blackboard/era/Ciaayr59UueXX9NP.html?auto_media_playback=1#i3MYxrdiJi",
                    "deletable": 0,
                    "pic_url": ""
                },
                {
                    "title": "节目单",
                    "re_type": 1,
                    "re_value": "https://www.bilibili.com/blackboard/era/gogWYZWDWb7xBFd5.html",
                    "deletable": 0,
                    "pic_url": ""
                },
                {
                    "title": "节目详情",
                    "re_type": 1,
                    "re_value": "https://www.bilibili.com/bangumi/play/ep2801755",
                    "deletable": 0,
                    "pic_url": ""
                }
            ]
        }
    }
    
    # 检查是否有自定义配置
    config_file = 'navigation_config.json'
    if os.path.exists(config_file):
        print(f"📁 发现配置文件: {config_file}")
        with open(config_file, 'r') as f:
            config = json.load(f)
    else:
        print("📄 使用默认配置: 2026大年初一联欢")
        config = default_config
    
    # 显示配置摘要
    print(f"\n配置摘要:")
    print(f"  标题: {config['title']}")
    print(f"  模式: {config['navigation']['module_count']} 节点")
    print(f"  样式: 节点自定义图")
    
    # 创建
    print(f"\n🚀 正在创建导航卡...")
    result = create_navigation_card(config, cookies)
    
    print(f"\n📤 响应结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    if result.get('code') == 0:
        card_id = result.get('data', {}).get('id')
        print(f"\n✅ 导航卡创建成功！")
        print(f"   卡片ID: {card_id}")
        print(f"   标题: {config['title']}")
        
        # 保存结果
        result_file = f'navigation_card_{card_id}.json'
        with open(result_file, 'w') as f:
            json.dump({
                'card_id': card_id,
                'config': config,
                'api_response': result,
                'created_at': str(datetime.now()) if 'datetime' in dir() else '2026-03-16'
            }, f, ensure_ascii=False, indent=2)
        print(f"\n💾 配置已保存到: {result_file}")
        
        return 0
    else:
        print(f"\n❌ 创建失败: {result.get('message', '未知错误')} (code: {result.get('code')})")
        
        if result.get('code') == -401:
            print("\n💡 提示: Cookie 可能已过期，请运行:")
            print(f"   cd {os.path.dirname(os.path.dirname(__file__))} && ./smart_cookie_manager.sh")
        
        return 1

if __name__ == '__main__':
    sys.exit(main())
