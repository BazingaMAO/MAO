#!/usr/bin/env python3
"""
B站搜索干预 - 图片专题色自动获取工具
自动从图片URL获取平均色值，用于配置异化卡的 theme_color

用法:
    python get_theme_color.py --url "http://i0.hdslb.com/bfs/archive/xxx.jpg"
    python get_theme_color.py --url "xxx.jpg" --apply-to config.json
    python get_theme_color.py --config alienation_card_config.json  # 自动提取图片URL并更新配置
"""

import json
import sys
import argparse
import urllib.request
import urllib.error
from pathlib import Path

AVG_COLOR_SUFFIX = "@.avg_color"

def get_avg_color(image_url: str) -> str:
    """
    获取图片的平均色值
    
    Args:
        image_url: 图片URL
    
    Returns:
        十六进制色值，如 #D53221
    """
    # 添加 avg_color 后缀
    if not image_url.endswith(AVG_COLOR_SUFFIX):
        url = image_url + AVG_COLOR_SUFFIX
    else:
        url = image_url
    
    try:
        req = urllib.request.Request(url, method='GET')
        req.add_header('User-Agent', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36')
        
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data.get('RGB', '').upper()
    except Exception as e:
        print(f"❌ 获取色值失败: {e}")
        return None


def extract_image_url(config: dict) -> str:
    """
    从配置中提取图片URL
    
    尝试从多个可能的字段提取：
    - cover_pic_url
    - pic_url
    - cover
    """
    # 尝试 cover_pic_url (异化卡)
    if 'cover_pic_url' in config:
        return config['cover_pic_url']
    
    # 尝试 pic_url (APP特殊小卡等)
    if 'pic_url' in config:
        return config['pic_url']
    
    # 尝试 cover.cover_pic_url (嵌套结构)
    if 'cover' in config and isinstance(config['cover'], dict):
        cover = config['cover']
        if 'cover_pic_url' in cover:
            return cover['cover_pic_url']
    
    return None


def update_config_theme_color(config_path: str, dry_run: bool = False) -> dict:
    """
    更新配置文件中的专题色
    
    Args:
        config_path: 配置文件路径
        dry_run: 是否为预览模式
    
    Returns:
        更新后的配置
    """
    config_path = Path(config_path)
    
    if not config_path.exists():
        print(f"❌ 配置文件不存在: {config_path}")
        return None
    
    # 读取配置
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    # 提取图片URL
    image_url = extract_image_url(config)
    
    if not image_url:
        print("❌ 无法从配置中提取图片URL")
        print("   支持的字段: cover_pic_url, pic_url, cover.cover_pic_url")
        return None
    
    print(f"🖼️  图片URL: {image_url}")
    
    # 获取平均色值
    print("⏳ 正在获取图片平均色值...")
    theme_color = get_avg_color(image_url)
    
    if not theme_color:
        return None
    
    print(f"✅ 获取到的专题色: {theme_color}")
    
    # 更新配置
    old_color = config.get('theme_color', '未设置')
    config['theme_color'] = theme_color
    
    # 也更新嵌套的 cover.theme_color（如果有）
    if 'cover' in config and isinstance(config['cover'], dict):
        config['cover']['theme_color'] = theme_color
    
    print(f"📝 专题色更新: {old_color} → {theme_color}")
    
    if dry_run:
        print("\n⚠️  预览模式，未保存文件")
        return config
    
    # 保存配置
    backup_path = config_path.with_suffix('.json.bak')
    
    # 备份原文件
    import shutil
    shutil.copy2(config_path, backup_path)
    
    # 保存新配置
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    print(f"💾 配置已保存: {config_path}")
    print(f"📋 原配置备份: {backup_path}")
    
    return config


def main():
    parser = argparse.ArgumentParser(
        description='自动获取图片专题色，用于异化卡配置',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 直接获取图片的专题色
  python get_theme_color.py --url "http://i0.hdslb.com/bfs/archive/xxx.jpg"
  
  # 更新配置文件中的专题色
  python get_theme_color.py --config alienation_card_config.json
  
  # 预览模式（不保存）
  python get_theme_color.py --config config.json --dry-run
        """
    )
    
    parser.add_argument('--url', '-u', help='图片URL')
    parser.add_argument('--config', '-c', help='配置文件路径（自动提取图片URL并更新）')
    parser.add_argument('--dry-run', '-d', action='store_true', help='预览模式，不保存文件')
    
    args = parser.parse_args()
    
    if args.url:
        # 直接获取色值
        print(f"🎨 获取图片专题色")
        print(f"   URL: {args.url}\n")
        
        theme_color = get_avg_color(args.url)
        
        if theme_color:
            print(f"\n✅ 专题色: {theme_color}")
            print(f"\n💡 使用示例:")
            print(f'   "theme_color": "{theme_color}"')
            return 0
        else:
            return 1
    
    elif args.config:
        # 更新配置文件
        print(f"📝 更新配置文件专题色")
        print(f"   文件: {args.config}\n")
        
        result = update_config_theme_color(args.config, args.dry_run)
        
        if result:
            return 0
        else:
            return 1
    
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
