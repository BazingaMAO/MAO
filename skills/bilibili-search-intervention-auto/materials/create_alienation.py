#!/usr/bin/env python3
"""
B站搜索干预 - 异化卡创建脚本
统一接口，支持：
- 带内容区（最多5个子模块）或不带
- 3种氛围图样式：atmosphere(占高)、topbar(不占高)、countdown(倒计时)

用法:
    # 纯氛围图（无内容区）
    python create_alienation.py --mode topbar --title "顶bar" --pic-url "xxx" --color "#xxx"
    
    # 带内容区的异化卡
    python create_alienation.py --mode atmosphere --title "氛围图卡" --pic-url "xxx" --color "#xxx" --content content.json
    
    # 倒计时模式
    python create_alienation.py --mode countdown --title "倒计时" --pic-url "xxx" --color "#xxx" --countdown-time 1739782800
    
    # 完整配置
    python create_alienation.py --config config.json
"""

import json
import sys
import argparse
import urllib.request
import urllib.error
from pathlib import Path
from typing import List, Dict, Optional

API_ENDPOINT = "https://manager.bilibili.co/x/admin/feed/card/alienation/add"

COVER_TYPES = {
    "atmosphere": 1,   # 氛围图 - 占高
    "topbar": 2,       # 顶Bar - 不占高
    "countdown": 3,    # 倒计时
}

def load_cookie():
    """从 cookie.json 加载"""
    cookie_file = Path(__file__).parent.parent / "cookie.json"
    with open(cookie_file, 'r') as f:
        cookies = json.load(f)
    return "; ".join([f"{k}={v}" for k, v in cookies.items()])


def create_alienation_card(
    title: str,
    pic_url: str,
    theme_color: str,
    mode: str = "topbar",
    content_items: Optional[List[Dict]] = None,
    jump_url: str = "",
    is_jump: int = 0,
    fold_mode: int = 1,
    countdown_time: int = 0
) -> dict:
    """
    创建异化卡
    
    Args:
        title: 卡片标题（运营定位用）
        pic_url: 图片URL
        theme_color: 主题色
        mode: 氛围图模式 - atmosphere/topbar/countdown
        content_items: 内容区子项列表（可选，最多5个）
        jump_url: 跳转链接
        is_jump: 是否可跳转
        fold_mode: 0=无折叠, 1=有折叠
        countdown_time: 倒计时时间戳（秒级，仅countdown模式）
    """
    
    cover_type = COVER_TYPES.get(mode, 2)
    
    # 构建内容区（可选）
    content = []
    if content_items:
        for item in content_items[:5]:  # 最多5个
            content.append({
                "child_type": item.get("child_type", 20),
                "child_value": str(item.get("child_value", "")),
                "child_title_style": item.get("child_title_style", 0),
                "child_game_style": item.get("child_game_style", 0),
                "child_hang_style": item.get("child_hang_style", 0),
                "publish_status": item.get("publish_status", 1),
                "is_fold": item.get("is_fold", False)
            })
    
    # 构建请求体
    payload = {
        "id": 0,
        "title": title,
        "type": "alienation",
        "jump": {
            "jump_url": jump_url,
            "is_jump": is_jump,
            "countdown_jump_url": "",
            "countdown_is_jump": 0
        },
        "extra_info": {
            "is_show_title": False,
            "is_avoidance": True,
            "content": content,
            "publish_status": 1
        },
        "cover": {
            "cover_type": cover_type,
            "cover_pic_url": pic_url,
            "_cover_pic_type": "custom",
            "theme_color": theme_color,
            "_theme_color_type": "custom",
            "countdown_time": countdown_time if mode == "countdown" else 0,
            "countdown_pic_url": "",
            "countdown_num_pic_url": "",
            "countdown_num_color": "",
            "countdown_time_color": "",
            "button_type": 1,
            "reserve_type": 0,
            "reserve_value": "",
            "button_pic_url": "",
            "reserve_button_pic_url": "",
            "fold_mode": fold_mode,
            "fold_count": 0,
            "_has_fold_title": 0,
            "fold_title": ""
        }
    }
    
    # 发送请求
    cookie = load_cookie()
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Origin': 'https://manager.bilibili.co',
        'Referer': 'https://manager.bilibili.co/ai/traffic/rk1-alienation',
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'Cookie': cookie
    }
    
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(API_ENDPOINT, data=data, headers=headers, method='POST')
    
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        print(f"❌ HTTP 错误: {e.code}")
        print(f"   响应: {e.read().decode('utf-8')}")
        raise
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        raise


def main():
    parser = argparse.ArgumentParser(
        description='创建异化卡（支持带内容区和3种氛围图样式）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
模式说明:
  atmosphere  - 氛围图（占高），搜索结果页中部展示
  topbar      - 顶Bar（不占高），搜索结果页顶部展示
  countdown   - 倒计时，带倒计时功能的氛围图

示例:
  # 纯顶Bar（无内容区）
  python create_alienation.py --mode topbar --title "顶bar" --pic-url "xxx" --color "#1f082f"
  
  # 带内容区的氛围图
  python create_alienation.py --mode atmosphere --title "卡" --pic-url "xxx" --color "#xxx" --content items.json
  
  # 带内容区的顶Bar
  python create_alienation.py --mode topbar --title "卡" --pic-url "xxx" --color "#xxx" --content items.json
  
  # 倒计时模式
  python create_alienation.py --mode countdown --title "倒计时" --pic-url "xxx" --color "#xxx" --countdown-time 1739782800
        """
    )
    
    parser.add_argument('--mode', choices=['atmosphere', 'topbar', 'countdown'],
                       default='topbar',
                       help='氛围图模式: atmosphere(占高)/topbar(不占高)/countdown(倒计时)')
    parser.add_argument('--title', required=True, help='卡片标题（运营定位用）')
    parser.add_argument('--pic-url', required=True, help='图片URL')
    parser.add_argument('--color', required=True, help='主题色（如 #FF6B9D）')
    parser.add_argument('--content', help='内容区配置文件(JSON)，可选')
    parser.add_argument('--cover-type', type=int, choices=[1, 2, 3],
                       help='直接指定 cover_type: 1=氛围图,2=顶Bar,3=倒计时（优先级高于--mode）')
    parser.add_argument('--jump-url', default='', help='点击跳转链接')
    parser.add_argument('--is-jump', type=int, default=0, help='是否可跳转: 0=否, 1=是')
    parser.add_argument('--fold-mode', type=int, default=1, help='0=无折叠, 1=有折叠')
    parser.add_argument('--countdown-time', type=int, default=0, help='倒计时时间戳（秒级）')
    parser.add_argument('--config', help='完整配置文件(JSON)')
    
    args = parser.parse_args()
    
    # 加载配置
    if args.config:
        with open(args.config, 'r') as f:
            config = json.load(f)
        title = config.get('title', args.title)
        pic_url = config.get('pic_url', config.get('cover_pic_url', args.pic_url))
        color = config.get('theme_color', config.get('color', args.color))
        mode = config.get('mode', args.mode)
        content_items = config.get('content', config.get('extra_info', {}).get('content', []))
        jump_url = config.get('jump_url', '')
        is_jump = config.get('is_jump', 0)
        fold_mode = config.get('fold_mode', 1)
        countdown_time = config.get('countdown_time', 0)
    else:
        title = args.title
        pic_url = args.pic_url
        color = args.color
        mode = args.mode
        jump_url = args.jump_url
        is_jump = args.is_jump
        fold_mode = args.fold_mode
        countdown_time = args.countdown_time
        
        # 加载内容区（可选）
        content_items = None
        if args.content:
            with open(args.content, 'r') as f:
                content_items = json.load(f)
    
    # 如果直接指定了 cover_type，转换为 mode
    if args.cover_type:
        type_to_mode = {1: 'atmosphere', 2: 'topbar', 3: 'countdown'}
        mode = type_to_mode.get(args.cover_type, mode)
    
    mode_names = {
        'atmosphere': '氛围图（占高）',
        'topbar': '顶Bar（不占高）',
        'countdown': '倒计时'
    }
    
    print(f"🎨 创建异化卡...")
    print(f"   标题: {title}")
    print(f"   氛围图样式: {mode_names[mode]} (cover_type={COVER_TYPES[mode]})")
    print(f"   图片: {pic_url}")
    print(f"   主题色: {color}")
    
    if content_items:
        print(f"   内容区模块数: {len(content_items)}")
        for i, item in enumerate(content_items[:5], 1):
            print(f"     [{i}] type={item.get('child_type')}, value={item.get('child_value')}")
    else:
        print(f"   内容区: 无（纯氛围图）")
    
    if mode == 'countdown' and countdown_time:
        from datetime import datetime
        dt = datetime.fromtimestamp(countdown_time)
        print(f"   倒计时目标: {dt.strftime('%Y-%m-%d %H:%M:%S')}")
    
    print()
    
    try:
        result = create_alienation_card(
            title, pic_url, color, mode,
            content_items, jump_url, is_jump, fold_mode, countdown_time
        )
        
        if result.get('code') == 0:
            card_id = result.get('data', {}).get('id')
            print(f"✅ 创建成功！")
            print(f"   卡片ID: {card_id}")
            
            output_file = Path(f"alienation_{mode}_{card_id}.json")
            with open(output_file, 'w') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"\n💾 结果已保存到: {output_file}")
        else:
            print(f"❌ 创建失败: {result.get('message', '未知错误')}")
            print(f"   响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
            sys.exit(1)
            
    except Exception as e:
        print(f"❌ 错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
