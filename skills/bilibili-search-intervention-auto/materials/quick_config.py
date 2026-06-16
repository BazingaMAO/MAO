#!/usr/bin/env python3
"""
B站搜索干预 - 快速配置录入工具
标准化输入，一键生成完整配置

用法:
    python quick_config.py --interactive    # 交互式问答
    python quick_config.py --file config.txt # 从文件读取
    python quick_config.py --minimal        # 最小化快速模式
"""

import json
import sys
import argparse
from pathlib import Path
from datetime import datetime

# 标准化模板
QUICK_TEMPLATE = {
    "卡片类型": {
        "选项": ["顶Bar(不占高)", "氛围图(占高)", "倒计时"],
        "对应值": {"顶Bar(不占高)": 2, "氛围图(占高)": 1, "倒计时": 3},
        "字段": "cover_type"
    },
    "标题": {
        "字段": "title",
        "示例": "春晚异化卡-直播"
    },
    "图片URL": {
        "字段": "cover_pic_url",
        "提示": "先上传图片获取URL",
        "命令": "python upload_image.py --file xxx.png"
    },
    "专题色": {
        "字段": "theme_color",
        "默认": "自动从图片提取",
        "命令": "python get_theme_color.py --url 图片URL"
    },
    "是否倒计时": {
        "条件": "cover_type==3",
        "字段": "countdown_time",
        "提示": "格式: 2026-02-17 20:00:00",
        "转换": "自动转为时间戳"
    },
    "是否预约": {
        "条件": "cover_type==3",
        "字段": "reserve_value",
        "提示": "直播间room_id"
    },
    "内容区模块": {
        "字段": "content",
        "格式": "类型:ID, 类型:ID",
        "示例": "20:直播间ID, 16:活动ID, 29:合集ID",
        "说明": "20=卡片, 16=活动, 29=合集, 14=视频, 33=话题"
    }
}


def parse_content_modules(content_str: str) -> list:
    """
    解析内容区模块字符串
    格式: "20:183058, 16:115982, 29:146700"
    """
    modules = []
    if not content_str or content_str.lower() in ['无', 'none', '空']:
        return modules
    
    items = [item.strip() for item in content_str.split(',')]
    
    for item in items:
        if ':' in item:
            type_str, value = item.split(':', 1)
            child_type = int(type_str.strip())
            child_value = value.strip()
            
            # 根据类型设置默认样式
            style = get_default_style(child_type)
            
            modules.append({
                "child_type": child_type,
                "child_value": child_value,
                **style
            })
    
    return modules


def get_default_style(child_type: int) -> dict:
    """根据child_type返回默认样式"""
    styles = {
        6: {"child_title_style": 0, "child_game_style": 2, "child_hang_style": 0},
        14: {"child_title_style": 0, "child_game_style": 1, "child_hang_style": 1},
        16: {"child_title_style": 2, "child_game_style": 1, "child_hang_style": 0},
        17: {"child_title_style": 2, "child_game_style": 0, "child_hang_style": 0},
        18: {"child_title_style": 2, "child_game_style": 1, "child_hang_style": 0},
        20: {"child_title_style": 0, "child_game_style": 0, "child_hang_style": 0},
        29: {"child_title_style": 0, "child_game_style": 1, "child_hang_style": 0},
        32: {"child_title_style": 0, "child_game_style": 1, "child_hang_style": 0},
        33: {"child_title_style": 0, "child_game_style": 1, "child_hang_style": 0},
    }
    return styles.get(child_type, {"child_title_style": 0, "child_game_style": 0, "child_hang_style": 0})


def interactive_mode():
    """交互式快速录入"""
    print("=" * 60)
    print("⚡ 异化卡快速配置录入")
    print("=" * 60)
    print()
    
    config = {}
    
    # 1. 选择卡片类型
    print("📋 选择卡片类型:")
    print("   1. 顶Bar (不占高, 1920×540)")
    print("   2. 氛围图 (占高, 1920×738)")
    print("   3. 倒计时 (带预约, 1920×738)")
    choice = input("\n请选择 [1/2/3]: ").strip()
    
    cover_type = {"1": 2, "2": 1, "3": 3}.get(choice, 2)
    cover_names = {1: "氛围图", 2: "顶Bar", 3: "倒计时"}
    print(f"   ✅ 已选择: {cover_names[cover_type]}\n")
    
    # 2. 标题
    title = input("📝 卡片标题: ").strip()
    print()
    
    # 3. 图片URL
    print("🖼️  图片URL (先运行: python upload_image.py --file xxx.png)")
    pic_url = input("   URL: ").strip()
    print()
    
    # 4. 专题色
    print("🎨 专题色 (直接回车自动从图片提取)")
    theme_color = input("   色值 [#RRGGBB]: ").strip()
    if not theme_color:
        print("   ⏳ 将自动提取...")
        theme_color = "#待提取"
    print()
    
    # 5. 倒计时相关
    countdown_time = 0
    reserve_value = ""
    
    if cover_type == 3:
        print("⏰ 倒计时目标时间 (格式: 2026-02-17 20:00:00)")
        time_str = input("   时间: ").strip()
        if time_str:
            try:
                dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M:%S")
                countdown_time = int(dt.timestamp())
                print(f"   ✅ 时间戳: {countdown_time}")
            except:
                print("   ⚠️  格式错误，使用默认")
        print()
        
        print("🔔 直播间ID (room_id, 如: 5314301)")
        reserve_value = input("   ID: ").strip()
        print()
    
    # 6. 内容区模块
    print("📦 内容区模块 (格式: 类型:ID, 类型:ID)")
    print("   类型参考: 20=卡片, 16=活动, 29=合集, 14=视频, 33=话题")
    print("   示例: 20:183058, 16:115982, 29:146700")
    content_str = input("   模块: ").strip()
    content = parse_content_modules(content_str)
    print(f"   ✅ {len(content)}个模块\n")
    
    # 生成完整配置
    full_config = generate_full_config(
        title=title,
        cover_type=cover_type,
        pic_url=pic_url,
        theme_color=theme_color,
        content=content,
        countdown_time=countdown_time,
        reserve_value=reserve_value
    )
    
    # 保存
    output_file = f"quick_config_{datetime.now().strftime('%m%d_%H%M%S')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(full_config, f, indent=2, ensure_ascii=False)
    
    print("=" * 60)
    print(f"✅ 配置已生成: {output_file}")
    print("=" * 60)
    print("\n🚀 下一步:")
    if theme_color == "#待提取":
        print(f"   1. 获取专题色: python get_theme_color.py --config {output_file}")
    print(f"   2. 创建异化卡: python create_alienation.py --config {output_file}")
    
    return full_config


def generate_full_config(title, cover_type, pic_url, theme_color, content, countdown_time=0, reserve_value=""):
    """生成完整配置"""
    
    config = {
        "title": title,
        "type": "alienation",
        "cover_type": cover_type,
        "cover_pic_url": pic_url,
        "theme_color": theme_color,
        "jump": {
            "jump_url": "",
            "is_jump": 0
        },
        "extra_info": {
            "is_show_title": False,
            "is_avoidance": True,
            "publish_status": 1,
            "content": content
        },
        "cover": {
            "cover_type": cover_type,
            "cover_pic_url": pic_url,
            "theme_color": theme_color,
            "fold_mode": 1 if content else 0,
            "fold_count": 0
        }
    }
    
    # 倒计时特有配置
    if cover_type == 3:
        config["cover"].update({
            "countdown_time": countdown_time,
            "countdown_pic_url": pic_url,
            "countdown_num_pic_url": "",
            "countdown_num_color": "#CF070A",
            "countdown_time_color": "#FFFFFF",
            "button_type": 3 if reserve_value else 1,
            "reserve_type": 2 if reserve_value else 0,
            "reserve_value": reserve_value,
            "button_pic_url": "",
            "reserve_button_pic_url": ""
        })
    
    return config


def minimal_mode():
    """最小化快速模式 - 一行输入"""
    print("⚡ 最小化快速模式")
    print("格式: 类型|标题|图片URL|模块1,模块2,模块3|倒计时时间|直播间ID")
    print("示例: 3|春晚异化卡|http://...|20:123,16:456,29:789|2026-02-17 20:00|5314301")
    print()
    
    line = input("> ").strip()
    parts = line.split("|")
    
    if len(parts) < 4:
        print("❌ 格式错误")
        return None
    
    cover_type = int(parts[0])
    title = parts[1]
    pic_url = parts[2]
    content = parse_content_modules(parts[3])
    
    countdown_time = 0
    reserve_value = ""
    
    if cover_type == 3:
        if len(parts) > 4:
            try:
                dt = datetime.strptime(parts[4], "%Y-%m-%d %H:%M")
                countdown_time = int(dt.timestamp())
            except:
                pass
        if len(parts) > 5:
            reserve_value = parts[5]
    
    config = generate_full_config(
        title=title,
        cover_type=cover_type,
        pic_url=pic_url,
        theme_color="#待提取",
        content=content,
        countdown_time=countdown_time,
        reserve_value=reserve_value
    )
    
    output_file = f"minimal_{datetime.now().strftime('%m%d_%H%M%S')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    print(f"✅ 已生成: {output_file}")
    return config


def main():
    parser = argparse.ArgumentParser(description='异化卡快速配置录入')
    parser.add_argument('--interactive', '-i', action='store_true', help='交互式问答模式')
    parser.add_argument('--minimal', '-m', action='store_true', help='最小化快速模式')
    parser.add_argument('--file', '-f', help='从文件读取配置')
    
    args = parser.parse_args()
    
    if args.minimal:
        minimal_mode()
    elif args.interactive or len(sys.argv) == 1:
        interactive_mode()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
