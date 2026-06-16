#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站搜索干预自动投放系统 - 卡片创建模块
支持创建：异化卡（特殊小卡）、导航卡、PGC卡
"""

import os
import sys
import json
import requests
import argparse
from typing import Dict, Optional, List

class BilibiliCardCreator:
    """B站卡片创建器"""
    
    BASE_URL = "https://manager.bilibili.co"
    
    def __init__(self, cookie_file: str):
        self.cookie_file = cookie_file
        self.cookies = self._load_cookies()
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Referer': 'https://manager.bilibili.co',
            'Accept': 'application/json, text/plain, */*',
            'Origin': 'https://manager.bilibili.co'
        })
        self.created_cards = []
    
    def _load_cookies(self) -> Dict[str, str]:
        """加载Cookie"""
        try:
            with open(self.cookie_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ 加载Cookie失败: {e}")
            sys.exit(1)
    
    def find_existing_card(self, title: str) -> Optional[int]:
        """查找是否已存在相同标题的卡片"""
        url = f"{self.BASE_URL}/x/admin/feed/card/alienation/list?page=1&size=50&type=alienation"
        
        try:
            response = self.session.get(url, cookies=self.cookies, timeout=10)
            result = response.json()
            
            if result.get('code') == 0:
                cards = result.get('data', {}).get('list', [])
                for card in cards:
                    if card.get('title') == title and card.get('deleted') == 0:
                        return card.get('id')
        except Exception as e:
            print(f"⚠️  查询现有卡片失败: {e}")
        
        return None
    
    def create_alienation_card(
        self,
        title: str,
        cover_url: str,
        jump_url: str = "",
        theme_color: str = "#1f082f",
        cover_type: int = 2,
        countdown_time: int = 0,
        is_avoidance: bool = True,
        fold_mode: int = 0
    ) -> Optional[int]:
        """
        创建异化卡（特殊小卡）
        
        Args:
            title: 异化模块标题（运营查找用，不对外展示）
            cover_url: 氛围图图片URL
                - 顶Bar模式(cover_type=1): 1920×540, <1M
                - 氛围图模式(cover_type=2): 1920×738, <1M  
                - 氛围图-倒计时(cover_type=3): 1920×816, <1M
            jump_url: 跳转链接（可选）
            theme_color: 专题色（带#的色值，如#1f082f）
            cover_type: 氛围图模式（1=顶Bar, 2=氛围图, 3=氛围图-倒计时）
            countdown_time: 倒计时时间戳（0表示无倒计时）
            is_avoidance: 前排垂类避让（默认True，后三位不出垂类卡）
            fold_mode: 折叠模式
            
        Returns:
            卡片ID或None
        """
        # 检查是否已存在相同标题的卡片
        existing_id = self.find_existing_card(title)
        if existing_id:
            print(f"⚠️  已存在相同标题的卡片 (ID: {existing_id})，跳过创建")
            print(f"   如需重新创建，请先删除现有卡片或修改标题")
            return existing_id
        
        url = f"{self.BASE_URL}/x/admin/feed/card/alienation/add"
        
        # 根据跳转设置is_jump
        is_jump = 1 if jump_url and jump_url.strip() else 0
        
        payload = {
            "id": 0,
            "title": title,
            "type": "alienation",
            "jump": {
                "jump_url": jump_url if is_jump else "",
                "is_jump": is_jump,
                "countdown_jump_url": "",
                "countdown_is_jump": 0
            },
            "extra_info": {
                "is_show_title": False,
                "is_avoidance": is_avoidance,
                "content": [],
                "publish_status": 1
            },
            "cover": {
                "cover_type": cover_type,
                "cover_pic_url": cover_url,
                "_cover_pic_type": "",
                "theme_color": theme_color,
                "_theme_color_type": "",
                "countdown_time": countdown_time,
                "countdown_pic_url": "",
                "countdown_num_pic_url": "",
                "countdown_num_color": "",
                "countdown_time_color": "",
                "button_type": 1,
                "reserve_type": None,
                "reserve_value": "",
                "button_pic_url": "",
                "reserve_button_pic_url": "",
                "fold_mode": fold_mode,
                "fold_count": 0,
                "_has_fold_title": 0,
                "fold_title": ""
            }
        }
        
        try:
            response = self.session.post(
                url,
                json=payload,
                cookies=self.cookies,
                timeout=30
            )
            result = response.json()
            
            if result.get('code') == 0:
                card_id = result['data']['id']
                print(f"✅ 异化卡创建成功")
                print(f"   ID: {card_id}")
                print(f"   标题: {title}")
                self.created_cards.append({
                    'id': card_id,
                    'type': 'alienation',
                    'title': title
                })
                return card_id
            else:
                print(f"❌ 创建失败: {result.get('message', '未知错误')}")
                print(f"   响应: {result}")
                return None
                
        except Exception as e:
            print(f"❌ 请求异常: {e}")
            return None
    
    def create_navigation_card(
        self,
        name: str,
        tabs: List[Dict],
        background_url: str = ""
    ) -> Optional[int]:
        """
        创建导航卡
        
        Args:
            name: 导航卡名称
            tabs: [{"title": "xxx", "url": "xxx", "icon": "xxx"}, ...]
            background_url: 背景图片URL
            
        Returns:
            导航卡ID或None
        """
        url = f"{self.BASE_URL}/x/admin/search/navigation/add"
        
        payload = {
            "name": name,
            "tabs": tabs,
            "background": background_url
        }
        
        try:
            response = self.session.post(
                url,
                json=payload,
                cookies=self.cookies,
                timeout=30
            )
            result = response.json()
            
            if result.get('code') == 0:
                card_id = result['data']['id']
                print(f"✅ 导航卡创建成功")
                print(f"   ID: {card_id}")
                print(f"   名称: {name}")
                print(f"   Tab数量: {len(tabs)}")
                self.created_cards.append({
                    'id': card_id,
                    'type': 'navigation',
                    'name': name
                })
                return card_id
            else:
                print(f"❌ 创建失败: {result.get('message', '未知错误')}")
                return None
                
        except Exception as e:
            print(f"❌ 请求异常: {e}")
            return None
    
    def save_results(self, output_file: str):
        """保存创建的卡片列表"""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.created_cards, f, indent=2, ensure_ascii=False)
        print(f"\n💾 卡片列表已保存: {output_file}")


def main():
    parser = argparse.ArgumentParser(description='B站卡片创建工具')
    parser.add_argument('--cookie', '-c', required=True, help='Cookie文件路径')
    parser.add_argument('--type', '-t', choices=['alienation', 'navigation'], 
                       required=True, help='卡片类型')
    parser.add_argument('--title', help='卡片标题/名称')
    parser.add_argument('--cover', help='封面图片URL')
    parser.add_argument('--jump-url', help='跳转链接')
    parser.add_argument('--color', default='#1f082f', help='主题色')
    parser.add_argument('--tabs-file', help='导航卡Tab配置JSON文件')
    parser.add_argument('--output', '-o', help='输出结果文件')
    
    args = parser.parse_args()
    
    creator = BilibiliCardCreator(args.cookie)
    
    if args.type == 'alienation':
        if not all([args.title, args.cover]):
            print("❌ 异化卡需要 --title 和 --cover 参数")
            sys.exit(1)
        
        card_id = creator.create_alienation_card(
            title=args.title,
            cover_url=args.cover,
            jump_url=args.jump_url or "",
            theme_color=args.color
        )
        
        if card_id and args.output:
            creator.save_results(args.output)
    
    elif args.type == 'navigation':
        if not all([args.title, args.tabs_file]):
            print("❌ 导航卡需要 --title 和 --tabs-file 参数")
            sys.exit(1)
        
        try:
            with open(args.tabs_file, 'r', encoding='utf-8') as f:
                tabs = json.load(f)
        except Exception as e:
            print(f"❌ 读取Tab配置失败: {e}")
            sys.exit(1)
        
        card_id = creator.create_navigation_card(
            name=args.title,
            tabs=tabs,
            background_url=args.cover or ""
        )
        
        if card_id and args.output:
            creator.save_results(args.output)


if __name__ == '__main__':
    main()