#!/usr/bin/env python3
"""
B站搜索干预 - 异化卡配置向导
自动识别需要填充的参数，交互式引导用户完成配置

用法:
    python config_wizard.py --template alienation_config_analyzed.json
    python config_wizard.py --create countdown
    python config_wizard.py --interactive
"""

import json
import sys
import argparse
from pathlib import Path
from datetime import datetime

# 参数说明和获取方法
PARAM_GUIDE = {
    "child_type_20": {
        "name": "卡片/模块",
        "description": "通用卡片或模块ID",
        "how_to_get": "在 B站管理后台 - 内容管理 中查找",
        "example": "183058, 183633"
    },
    "child_type_16": {
        "name": "专题/活动",
        "description": "专题活动页面ID",
        "how_to_get": "在 B站管理后台 - 活动中心 中查找",
        "example": "115955879382903, 115982102234601"
    },
    "child_type_29": {
        "name": "合集",
        "description": "视频合集ID",
        "how_to_get": "1. 打开B站APP，进入目标合集\n2. 分享合集，复制链接\n3. 链接中的数字就是合集ID",
        "example": "1467002680"
    },
    "child_type_14": {
        "name": "视频/稿件",
        "description": "具体视频稿件ID（aid）",
        "how_to_get": "1. 打开视频页面\n2. 查看URL中的BV号\n3. 通过API转换为aid",
        "example": "501554611, 489412051"
    },
    "child_type_33": {
        "name": "其他/自定义",
        "description": "自定义内容ID",
        "how_to_get": "根据业务需求自定义",
        "example": "183492"
    },
    "reserve_value": {
        "name": "直播间ID",
        "description": "需要预约的直播间room_id",
        "how_to_get": "1. 打开直播间\n2. URL中的数字就是room_id\n例如: live.bilibili.com/12345",
        "example": "5314301, 32805602"
    },
    "countdown_time": {
        "name": "倒计时目标时间",
        "description": "Unix时间戳（秒级）",
        "how_to_get": "使用Python转换:",
        "code": "import datetime\nts = int(datetime.datetime(2026,2,17,20,0,0).timestamp())\nprint(ts)  # 1771243200"
    }
}


def find_placeholders(config: dict, path="") -> list:
    """
    递归查找所有需要填充的占位符
    
    Returns:
        列表，包含 (路径, 当前值, 建议值/说明)
    """
    placeholders = []
    
    # 需要识别的占位符关键词
    placeholder_keywords = ["ID", "时间戳", "xxx", "直播间", "活动", "视频", "合集", "话题"]
    
    if isinstance(config, dict):
        for key, value in config.items():
            current_path = f"{path}.{key}" if path else key
            
            if isinstance(value, str):
                # 检查是否是占位符
                if any(kw in value for kw in placeholder_keywords) or value in ["", "待填写"]:
                    placeholders.append((current_path, value, guess_param_type(key, value)))
            elif isinstance(value, (int, float)):
                # 检查是否是示例时间戳
                if key == "countdown_time" and value == 1771243200:
                    placeholders.append((current_path, value, "countdown_time"))
            elif isinstance(value, (dict, list)):
                placeholders.extend(find_placeholders(value, current_path))
                
    elif isinstance(config, list):
        for i, item in enumerate(config):
            current_path = f"{path}[{i}]"
            placeholders.extend(find_placeholders(item, current_path))
    
    return placeholders


def guess_param_type(key: str, value: str) -> str:
    """根据key和value猜测参数类型"""
    if "child_type" in key and "20" in str(value):
        return "child_type_20"
    elif "child_type" in key and "16" in str(value):
        return "child_type_16"
    elif "child_type" in key and "29" in str(value):
        return "child_type_29"
    elif "child_type" in key and "14" in str(value):
        return "child_type_14"
    elif "child_type" in key and "33" in str(value):
        return "child_type_33"
    elif "reserve" in key.lower():
        return "reserve_value"
    elif "countdown_time" in key:
        return "countdown_time"
    elif "pic_url" in key or "cover" in key:
        return "image_url"
    return "unknown"


def interactive_fill(config: dict) -> dict:
    """
    交互式填写配置
    """
    print("=" * 70)
    print("🧙 异化卡配置向导")
    print("=" * 70)
    print()
    print("我将引导你填写配置中的必填参数。\n")
    
    # 查找所有占位符
    placeholders = find_placeholders(config)
    
    if not placeholders:
        print("✅ 配置已完成，无需填写")
        return config
    
    print(f"发现 {len(placeholders)} 个需要填写的参数:\n")
    
    # 分类显示
    for i, (path, current_value, param_type) in enumerate(placeholders, 1):
        print(f"\n{'─' * 70}")
        print(f"参数 {i}/{len(placeholders)}: {path}")
        print(f"当前值: {current_value}")
        
        # 获取参数说明
        guide = PARAM_GUIDE.get(param_type, {})
        if guide:
            print(f"\n📖 参数说明:")
            print(f"   名称: {guide.get('name', 'N/A')}")
            print(f"   描述: {guide.get('description', 'N/A')}")
            print(f"\n🔍 如何获取:")
            print(f"   {guide.get('how_to_get', '请根据实际情况填写')}")
            if 'example' in guide:
                print(f"\n💡 示例值: {guide['example']}")
            if 'code' in guide:
                print(f"\n💻 代码示例:\n{guide['code']}")
        
        # 用户输入
        print(f"\n✏️  请输入值 (直接回车保留当前值):")
        new_value = input(f"> ").strip()
        
        if new_value:
            # 更新配置
            set_nested_value(config, path, new_value)
            print(f"✅ 已更新: {new_value}")
        else:
            print(f"⏭️  跳过，保留原值")
    
    print(f"\n{'=' * 70}")
    print("🎉 配置填写完成！")
    print(f"{'=' * 70}\n")
    
    return config


def set_nested_value(config: dict, path: str, value):
    """
    设置嵌套字典的值
    path 格式: "extra_info.content[0].child_value"
    """
    parts = path.replace("[", ".[").split(".")
    current = config
    
    for i, part in enumerate(parts[:-1]):
        if part.startswith("[") and part.endswith("]"):
            # 列表索引
            idx = int(part[1:-1])
            current = current[idx]
        else:
            current = current[part]
    
    # 设置最终值
    last_part = parts[-1]
    if last_part.startswith("[") and last_part.endswith("]"):
        idx = int(last_part[1:-1])
        current[idx] = value
    else:
        current[last_part] = value


def generate_checklist(config: dict) -> str:
    """
    生成配置检查清单
    """
    placeholders = find_placeholders(config)
    
    checklist = []
    checklist.append("\n" + "=" * 70)
    checklist.append("📋 配置检查清单")
    checklist.append("=" * 70 + "\n")
    
    for path, current_value, param_type in placeholders:
        guide = PARAM_GUIDE.get(param_type, {})
        name = guide.get('name', param_type)
        
        checklist.append(f"□ {name}")
        checklist.append(f"  路径: {path}")
        checklist.append(f"  当前值: {current_value}")
        
        if 'how_to_get' in guide:
            checklist.append(f"  获取方法: {guide['how_to_get']}")
        checklist.append("")
    
    return "\n".join(checklist)


def main():
    parser = argparse.ArgumentParser(
        description='异化卡配置向导 - 自动识别并引导填写参数',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 加载模板并交互式填写
  python config_wizard.py --template alienation_config_analyzed.json
  
  # 创建新的倒计时配置
  python config_wizard.py --create countdown --output my_card.json
  
  # 生成检查清单
  python config_wizard.py --template config.json --checklist
        """
    )
    
    parser.add_argument('--template', '-t', help='模板配置文件路径')
    parser.add_argument('--create', '-c', choices=['countdown', 'atmosphere', 'topbar'],
                       help='创建新配置')
    parser.add_argument('--output', '-o', help='输出文件路径')
    parser.add_argument('--checklist', '-l', action='store_true',
                       help='生成检查清单而不进行交互')
    parser.add_argument('--interactive', '-i', action='store_true',
                       help='完全交互式创建配置')
    
    args = parser.parse_args()
    
    # 加载或创建配置
    if args.template:
        with open(args.template, 'r', encoding='utf-8') as f:
            config = json.load(f)
    elif args.create:
        # 从 analyze_screenshot.py 导入模板
        template_path = Path(__file__).parent / 'alienation_config_analyzed.json'
        if template_path.exists():
            with open(template_path, 'r', encoding='utf-8') as f:
                full_config = json.load(f)
                config = full_config.get('推荐配置', {})
        else:
            print("❌ 找不到模板文件，请先生成模板")
            return 1
    else:
        parser.print_help()
        return 1
    
    # 生成检查清单模式
    if args.checklist:
        checklist = generate_checklist(config)
        print(checklist)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(checklist)
            print(f"\n💾 检查清单已保存: {args.output}")
        return 0
    
    # 交互式填写
    config = interactive_fill(config)
    
    # 保存配置
    output_path = args.output or Path(args.template).with_suffix('.filled.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    print(f"💾 配置已保存: {output_path}\n")
    
    # 显示下一步
    print("🚀 下一步:")
    print(f"   1. 检查配置: cat {output_path}")
    print(f"   2. 获取专题色: python get_theme_color.py --config {output_path}")
    print(f"   3. 创建卡片: python create_alienation.py --config {output_path}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
