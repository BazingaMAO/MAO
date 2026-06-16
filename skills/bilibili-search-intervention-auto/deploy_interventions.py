#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站搜索干预自动投放系统 - 干预投放模块
"""

import os
import sys
import json
import requests
import argparse
from datetime import datetime
from typing import Dict, List, Optional

class BilibiliInterventionDeployer:
    """B站搜索干预投放器"""
    
    BASE_URL = "https://manager.bilibili.co"
    
    # API 端点
    API_ENDPOINTS = {
        'app_add': '/x/admin/manager/search/spread/app/add',
        'list': '/x/admin/manager/search/spread/list',
    }
    
    # 平台映射
    PLATFORMS = {
        'app': 1,
        'web': 2,
        'harmony': 3
    }
    
    # 位次映射
    POSITIONS = {
        'rk1': 1,
        'rk2': 2,
        'rk3': 3,
        'rk4': 4,
        'rk5': 5,
        '①': 101,
        '②': 102,
        '③': 103,
        '④': 104
    }
    
    def __init__(self, cookie_file: str):
        self.cookie_file = cookie_file
        self.cookies = self._load_cookies()
        self.session = requests.Session()
        self.session.headers.update({
            'accept': 'application/json, text/plain, */*',
            'content-type': 'application/json',
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36',
            'Referer': 'https://manager.bilibili.co/ai/traffic/result-promote?base_route=/ai/traffic',
            'Accept': 'application/json, text/plain, */*',
            'Origin': 'https://manager.bilibili.co'
        })
        self.deployed_items = []
    
    def _load_cookies(self) -> Dict[str, str]:
        """加载Cookie"""
        try:
            with open(self.cookie_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ 加载Cookie失败: {e}")
            sys.exit(1)
    
    def deploy_intervention(
        self,
        query: str,
        platform: str,
        position: str,
        card_id: int,
        start_time: str,
        end_time: str,
        phase: str = ""
    ) -> Optional[int]:
        """
        投放搜索干预
        
        Args:
            query: 搜索词（分号分隔多个）
            platform: app/web/harmony
            position: rk1/rk2/rk3/①/②...
            card_id: 卡片ID
            start_time: 开始时间 (ISO格式)
            end_time: 结束时间 (ISO格式)
            phase: 阶段标识（用于日志）
            
        Returns:
            干预ID或None
        """
        url = f"{self.BASE_URL}{self.API_ENDPOINTS['app_add']}"
        
        # 处理时间格式
        try:
            # 支持多种时间格式
            if 'T' in start_time:
                st = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                et = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
            else:
                st = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
                et = datetime.strptime(end_time, "%Y-%m-%d %H:%M:%S")
            
            start_ts = int(st.timestamp())
            end_ts = int(et.timestamp())
        except Exception as e:
            print(f"❌ 时间格式错误: {e}")
            return None
        
        # 分割多个query
        queries = [q.strip() for q in query.split(';') if q.strip()]
        
        results = []
        for single_query in queries:
            # 构建符合新 API 的 payload
            payload = {
                "card": 2,
                "search_group": "main_search",
                "plat_ver": [
                    {"plat": "0", "conditions": "gt", "build": "5210020"},
                    {"plat": "1", "conditions": "gt", "build": "6510"}
                ],
                "plan_id": 0,
                "group_id": 166,
                "labels": ["12"],
                "card_type": 31,
                "batch_data": [
                    {
                        "id": str(card_id),
                        "position": self.POSITIONS.get(position, 1),
                        "cover": '{\"cover_type\":2,\"cover_pic_url\":\"\",\"theme_color\":\"#d53221\",\"countdown_time\":0,\"countdown_pic_url\":\"\",\"countdown_num_pic_url\":\"\",\"countdown_num_color\":\"\",\"countdown_time_color\":\"\",\"button_type\":1,\"reserve_type\":0,\"reserve_value\":\"\",\"button_pic_url\":\"\",\"reserve_button_pic_url\":\"\",\"fold_mode\":2,\"fold_count\":1,\"fold_title\":\"\"}',
                        "is_cycle": 0
                    }
                ],
                "is_cycle": 0,
                "queries": [single_query],
                "start_time": start_ts,
                "end_time": end_ts,
                "rec_reason": "",
                "apply_reason": f"自动投放 - {phase}" if phase else "自动投放",
                "extra_info": {
                    "show_more": 1,
                    "show_title": "",
                    "jump_entrance": None,
                    "button_name": "",
                    "title": "",
                    "img_url": "",
                    "re_type": 0,
                    "re_value": "",
                    "wiki": {
                        "corner_type": 0,
                        "corner_text": "",
                        "corner_sun_url": "",
                        "corner_night_url": "",
                        "corner_height": 0,
                        "corner_width": 0
                    },
                    "card_id": 0,
                    "card_style": 0,
                    "inline_avid": 0,
                    "is_hide_title": 0,
                    "media_list_type": 0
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
                    intervention_id = result['data'].get('id', 0)
                    print(f"✅ 干预投放成功")
                    print(f"   Query: {single_query}")
                    print(f"   平台: {platform}")
                    print(f"   位次: {position}")
                    print(f"   卡片: {card_id}")
                    print(f"   时间: {start_time} ~ {end_time}")
                    results.append(intervention_id)
                    
                    self.deployed_items.append({
                        'id': intervention_id,
                        'query': single_query,
                        'platform': platform,
                        'position': position,
                        'card_id': card_id,
                        'phase': phase,
                        'start': start_time,
                        'end': end_time
                    })
                else:
                    print(f"❌ 投放失败: {result.get('message', '未知错误')}")
                    print(f"   Query: {single_query}")
                    print(f"   响应: {result}")
                    
            except Exception as e:
                print(f"❌ 请求异常: {e}")
                print(f"   Query: {single_query}")
        
        return results[0] if results else None
    
    def batch_deploy_from_config(self, config_file: str):
        """
        从配置文件批量投放
        
        配置文件格式：
        {
          "interventions": [
            {
              "word_type": "项目词",
              "queries": "笑晚;2026笑晚;b站笑晚",
              "phases": {
                "preheat": {
                  "app": [{"pos": "rk1", "card": 183048}, {"pos": "rk3", "card": "up主"}],
                  "web": [{"pos": "rk1", "card": 162560}]
                }
              }
            }
          ]
        }
        """
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
        except Exception as e:
            print(f"❌ 读取配置失败: {e}")
            return
        
        project = config.get('project', {})
        time_config = config.get('time', {})
        materials = config.get('materials', {})
        interventions = config.get('interventions', [])
        
        print(f"\n🚀 开始批量投放: {project.get('name', 'Unknown')}\n")
        
        for item in interventions:
            word_type = item.get('word_type', '')
            queries = item.get('queries', '')
            phases = item.get('phases', {})
            
            print(f"\n📌 词包类型: {word_type}")
            print(f"   Query: {queries}")
            
            for phase_name, platforms in phases.items():
                # 获取阶段时间
                if phase_name == 'preheat':
                    start = time_config.get('preheat_start', '')
                    end = time_config.get('live_start', '')
                elif phase_name == 'live':
                    start = time_config.get('live_start', '')
                    end = time_config.get('live_end', '')
                elif phase_name == 'vod':
                    start = time_config.get('live_end', '')
                    end = time_config.get('vod_end', '')
                else:
                    continue
                
                print(f"\n   ⏱️ 阶段: {phase_name} ({start} ~ {end})")
                
                for platform, positions in platforms.items():
                    for pos_config in positions:
                        position = pos_config.get('pos', 'rk1')
                        card = pos_config.get('card', 0)
                        
                        # 处理特殊卡片类型
                        if isinstance(card, str):
                            if card == 'up主':
                                # up主卡使用固定ID或从配置获取
                                card = materials.get('official_up_card', 0)
                            elif card == 'pgc':
                                card = materials.get('pgc_card', 0)
                        
                        self.deploy_intervention(
                            query=queries,
                            platform=platform,
                            position=position,
                            card_id=card,
                            start_time=start,
                            end_time=end,
                            phase=phase_name
                        )
                        print()
    
    def save_results(self, output_file: str):
        """保存投放结果"""
        report = {
            'deployed_count': len(self.deployed_items),
            'items': self.deployed_items,
            'timestamp': datetime.now().isoformat()
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 投放报告已保存: {output_file}")
        print(f"📊 总计投放: {len(self.deployed_items)} 条")


def main():
    parser = argparse.ArgumentParser(description='B站搜索干预投放工具')
    parser.add_argument('--cookie', '-c', required=True, help='Cookie文件路径')
    
    # 单条投放模式
    parser.add_argument('--query', '-q', help='搜索词（分号分隔）')
    parser.add_argument('--platform', '-p', choices=['app', 'web', 'harmony'],
                       help='平台')
    parser.add_argument('--position', help='位次 (rk1/rk2/rk3/①/②...)')
    parser.add_argument('--card', type=int, help='卡片ID')
    parser.add_argument('--start', help='开始时间 (2026-01-27 10:00:00)')
    parser.add_argument('--end', help='结束时间')
    
    # 批量投放模式
    parser.add_argument('--config', help='批量投放配置文件')
    
    parser.add_argument('--output', '-o', help='输出结果文件')
    
    args = parser.parse_args()
    
    deployer = BilibiliInterventionDeployer(args.cookie)
    
    if args.config:
        # 批量模式
        deployer.batch_deploy_from_config(args.config)
        if args.output:
            deployer.save_results(args.output)
    
    elif all([args.query, args.platform, args.position, args.card, args.start, args.end]):
        # 单条模式
        deployer.deploy_intervention(
            query=args.query,
            platform=args.platform,
            position=args.position,
            card_id=args.card,
            start_time=args.start,
            end_time=args.end
        )
        if args.output:
            deployer.save_results(args.output)
    else:
        print("❌ 请提供完整的单条投放参数，或使用 --config 进行批量投放")
        sys.exit(1)


if __name__ == '__main__':
    main()