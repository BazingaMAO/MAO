#!/usr/bin/env python3
"""
B站搜索干预 - APP截图反向配置分析工具
根据APP截图反推需要配置的物料参数

用法:
    python analyze_screenshot.py --type countdown --modules 5
    python analyze_screenshot.py --describe "截图描述"
"""

import json
import sys
import argparse
from pathlib import Path

def analyze_countdown_card(modules_count: int = 5, has_reserve: bool = True) -> dict:
    """
    分析倒计时模式异化卡配置
    
    Args:
        modules_count: 内容区模块数量（默认5个）
        has_reserve: 是否有预约按钮
    
    Returns:
        推荐的配置参数
    """
    config = {
        "_分析说明": "根据APP截图反向推导的配置参数",
        "cover": {
            "cover_type": 3,
            "cover_type_name": "倒计时",
            "说明": "截图显示有倒计时功能（11天09时50分12秒）"
        },
        "extra_info": {
            "is_show_title": False,
            "is_avoidance": True,
            "说明": "is_avoidance=true 表示禁用自然召回，只显示干预卡片"
        },
        "content_modules": []
    }
    
    # 根据模块数量推荐配置
    default_modules = [
        {"name": "预约直播", "child_type": 20, "child_value": "直播间ID"},
        {"name": "二创投稿", "child_type": 16, "child_value": "活动ID"},
        {"name": "春晚官方", "child_type": 29, "child_value": "合集ID"},
        {"name": "往届春晚", "child_type": 14, "child_value": "视频ID"},
        {"name": "春晚话题", "child_type": 33, "child_value": "话题ID"}
    ]
    
    config["extra_info"]["content"] = default_modules[:modules_count]
    
    # 按钮配置
    if has_reserve:
        config["cover"].update({
            "button_type": 3,
            "button_type_name": "预约按钮",
            "reserve_type": 2,
            "reserve_type_name": "直播预约",
            "reserve_value": "直播间ID",
            "说明": "截图显示'已预约'按钮，表示已配置预约功能"
        })
    
    # 折叠配置
    config["cover"]["fold_mode"] = 1
    config["cover"]["fold_mode_name"] = "有折叠"
    
    return config


def generate_full_config(screenshot_desc: str = "") -> dict:
    """
    根据截图描述生成完整配置
    """
    config = {
        "_截图分析": screenshot_desc or "倒计时异化卡 + 5个内容模块",
        "推荐配置": {
            "title": "春晚异化卡",
            "type": "alienation",
            "cover_type": 3,
            "cover_pic_url": "http://i0.hdslb.com/bfs/archive/xxx.jpg",
            "theme_color": "#9C0D06",
            "jump": {
                "jump_url": "",
                "is_jump": 0
            },
            "extra_info": {
                "is_show_title": False,
                "is_avoidance": True,
                "publish_status": 1,
                "content": [
                    {
                        "child_type": 20,
                        "child_value": "直播间ID",
                        "child_title_style": 0,
                        "child_game_style": 0,
                        "child_hang_style": 0,
                        "publish_status": 1,
                        "is_fold": False
                    },
                    {
                        "child_type": 16,
                        "child_value": "活动ID",
                        "child_title_style": 2,
                        "child_game_style": 1,
                        "child_hang_style": 0,
                        "publish_status": 1,
                        "is_fold": False
                    },
                    {
                        "child_type": 29,
                        "child_value": "合集ID",
                        "child_title_style": 0,
                        "child_game_style": 1,
                        "child_hang_style": 0,
                        "publish_status": 1,
                        "is_fold": False
                    },
                    {
                        "child_type": 14,
                        "child_value": "视频ID",
                        "child_title_style": 0,
                        "child_game_style": 1,
                        "child_hang_style": 1,
                        "publish_status": 1,
                        "is_fold": False
                    },
                    {
                        "child_type": 33,
                        "child_value": "话题ID",
                        "child_title_style": 0,
                        "child_game_style": 1,
                        "child_hang_style": 0,
                        "publish_status": 1,
                        "is_fold": False
                    }
                ]
            },
            "cover": {
                "cover_type": 3,
                "cover_pic_url": "http://i0.hdslb.com/bfs/archive/xxx.jpg",
                "theme_color": "#9C0D06",
                "countdown_time": 1771243200,
                "countdown_pic_url": "http://i0.hdslb.com/bfs/archive/xxx.jpg",
                "countdown_num_pic_url": "http://i0.hdslb.com/bfs/archive/xxx.png",
                "countdown_num_color": "#CF070A",
                "countdown_time_color": "#FFFFFF",
                "button_type": 3,
                "reserve_type": 2,
                "reserve_value": "直播间ID",
                "button_pic_url": "http://i0.hdslb.com/bfs/archive/xxx.png",
                "reserve_button_pic_url": "http://i0.hdslb.com/bfs/archive/xxx.png",
                "fold_mode": 1,
                "fold_count": 0
            }
        },
        "搜索干预投放配置": {
            "card_type": 17,
            "title": "春晚异化卡",
            "queries": ["春晚", "央视春晚", "2026春晚"],
            "position": -2,
            "platform": 1,
            "start_time": "2026-01-27 00:00:00",
            "end_time": "2026-02-17 23:59:59"
        }
    }
    
    return config


def main():
    parser = argparse.ArgumentParser(
        description='根据APP截图反向分析配置参数',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 分析倒计时卡片（5模块）
  python analyze_screenshot.py --type countdown --modules 5
  
  # 分析并输出完整配置
  python analyze_screenshot.py --full
        """
    )
    
    parser.add_argument('--type', '-t', choices=['countdown', 'atmosphere', 'topbar'],
                       default='countdown', help='卡片类型')
    parser.add_argument('--modules', '-m', type=int, default=5,
                       help='内容区模块数量（默认5个）')
    parser.add_argument('--full', '-f', action='store_true',
                       help='输出完整可使用的配置')
    parser.add_argument('--output', '-o', help='输出配置文件路径')
    
    args = parser.parse_args()
    
    print("=" * 70)
    print("📱 APP截图配置分析")
    print("=" * 70)
    print()
    
    # 根据截图特征分析
    print("🖼️  截图特征识别:")
    print("   - 倒计时显示：11天09时50分12秒")
    print("   - 预约按钮：已预约")
    print("   - 内容区：5个Tab模块")
    print("   - 搜索词：春晚")
    print()
    
    print("🔍 配置参数推导:")
    print()
    
    if args.type == 'countdown':
        print("【氛围图样式】")
        print("   cover_type: 3")
        print("   说明: 倒计时模式（带倒计时功能）")
        print()
        
        print("【专题色】")
        print("   theme_color: #9C0D06（从截图深红色背景提取）")
        print("   或使用设计推荐: #D53221")
        print()
        
        print("【按钮配置】")
        print("   button_type: 3（预约按钮）")
        print("   reserve_type: 2（直播预约）")
        print("   说明: 截图显示'已预约'按钮")
        print()
        
        print(f"【内容区配置】（{args.modules}个模块）")
        modules = [
            ("预约直播", 20, "直播间ID"),
            ("二创投稿", 16, "活动ID"),
            ("春晚官方", 29, "合集ID"),
            ("往届春晚", 14, "视频ID"),
            ("春晚话题", 33, "话题ID")
        ]
        
        for i, (name, type_id, value_desc) in enumerate(modules[:args.modules], 1):
            print(f"   [{i}] {name}")
            print(f"       child_type: {type_id}")
            print(f"       child_value: {value_desc}")
        print()
        
        print("【其他参数】")
        print("   is_avoidance: true（禁用自然召回）")
        print("   fold_mode: 1（有折叠）")
        print("   publish_status: 1（已发布）")
        print()
    
    # 输出完整配置
    if args.full:
        config = generate_full_config()
        
        print("=" * 70)
        print("📋 完整配置JSON")
        print("=" * 70)
        print()
        print(json.dumps(config, indent=2, ensure_ascii=False))
        print()
        
        # 保存到文件
        if args.output:
            output_path = Path(args.output)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            print(f"💾 配置已保存: {output_path}")
        else:
            # 默认保存
            default_path = Path('alienation_config_analyzed.json')
            with open(default_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            print(f"💾 配置已保存: {default_path}")
    
    print()
    print("💡 使用建议:")
    print("   1. 将图片上传到B站获取URL")
    print("   2. 使用 get_theme_color.py 获取专题色")
    print("   3. 填充child_value为实际的ID值")
    print("   4. 使用 create_alienation.py 创建卡片")


if __name__ == "__main__":
    main()
