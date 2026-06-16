#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站搜索干预自动投放系统 - 主控脚本
一键完成：上传图片 -> 创建卡片 -> 投放干预
"""

import os
import sys
import json
import yaml
import argparse
from pathlib import Path
from datetime import datetime

# 导入各模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from upload_materials import BilibiliUploader
from create_cards import BilibiliCardCreator
from deploy_interventions import BilibiliInterventionDeployer


class SearchInterventionAutomation:
    """搜索干预自动化主控"""
    
    def __init__(self, project_dir: str, cookie_file: str, dry_run: bool = False):
        self.project_dir = Path(project_dir)
        self.cookie_file = cookie_file
        self.dry_run = dry_run
        
        # 目录结构
        self.config_dir = self.project_dir / 'config'
        self.materials_dir = self.project_dir / 'materials'
        self.output_dir = self.project_dir / 'output'
        
        # 确保输出目录存在
        self.output_dir.mkdir(exist_ok=True)
        
        # 加载配置
        self.config = self._load_config()
        
        # 初始化各模块
        if not dry_run:
            self.uploader = BilibiliUploader(cookie_file)
            self.card_creator = BilibiliCardCreator(cookie_file)
            self.deployer = BilibiliInterventionDeployer(cookie_file)
        
        # 状态记录
        self.uploaded_materials = {}
        self.created_cards = {}
        self.deploy_results = []
    
    def _load_config(self) -> dict:
        """加载项目配置"""
        config_file = self.config_dir / 'project.yaml'
        if not config_file.exists():
            config_file = self.config_dir / 'project.yml'
        
        if not config_file.exists():
            print(f"❌ 配置文件不存在: {config_file}")
            sys.exit(1)
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"❌ 读取配置失败: {e}")
            sys.exit(1)
    
    def step1_upload_materials(self):
        """步骤1：上传图片物料"""
        print("\n" + "="*60)
        print("步骤1/4: 上传图片物料")
        print("="*60)
        
        if not self.materials_dir.exists():
            print(f"❌ 物料目录不存在: {self.materials_dir}")
            return False
        
        if self.dry_run:
            print("🔍 [Dry Run] 将上传以下图片:")
            for img in sorted(self.materials_dir.glob('*')):
                if img.suffix.lower() in {'.jpg', '.jpeg', '.png', '.gif'}:
                    print(f"   - {img.name}")
            return True
        
        # 实际上传
        self.uploaded_materials = self.uploader.batch_upload(str(self.materials_dir))
        
        # 保存上传结果
        upload_result_file = self.output_dir / 'uploaded_materials.json'
        with open(upload_result_file, 'w', encoding='utf-8') as f:
            json.dump(self.uploaded_materials, f, indent=2, ensure_ascii=False)
        
        print(f"\n📊 上传完成: {len(self.uploaded_materials)} 个文件")
        return len(self.uploaded_materials) > 0
    
    def step2_create_cards(self):
        """步骤2：创建卡片"""
        print("\n" + "="*60)
        print("步骤2/4: 创建卡片")
        print("="*60)
        
        cards_config = self.config.get('cards', [])
        
        if self.dry_run:
            print("🔍 [Dry Run] 将创建以下卡片:")
            for card in cards_config:
                print(f"   - {card.get('name', 'Unknown')}: {card.get('type')}")
            return True
        
        for card_config in cards_config:
            card_type = card_config.get('type')
            name = card_config.get('name', '')
            
            # 获取图片URL
            material_key = card_config.get('material', '')
            cover_url = self.uploaded_materials.get(material_key, {}).get('url', '')
            
            if not cover_url:
                print(f"⚠️  跳过 {name}: 未找到对应物料")
                continue
            
            if card_type == 'alienation':
                card_id = self.card_creator.create_alienation_card(
                    title=name,
                    cover_url=cover_url,
                    jump_url=card_config.get('jump_url', ''),
                    theme_color=card_config.get('theme_color', '#1f082f')
                )
                if card_id:
                    self.created_cards[name] = {
                        'id': card_id,
                        'type': 'alienation',
                        'url': cover_url
                    }
            
            elif card_type == 'navigation':
                tabs = card_config.get('tabs', [])
                card_id = self.card_creator.create_navigation_card(
                    name=name,
                    tabs=tabs,
                    background_url=cover_url
                )
                if card_id:
                    self.created_cards[name] = {
                        'id': card_id,
                        'type': 'navigation',
                        'url': cover_url
                    }
        
        # 保存卡片创建结果
        cards_file = self.output_dir / 'created_cards.json'
        with open(cards_file, 'w', encoding='utf-8') as f:
            json.dump(self.created_cards, f, indent=2, ensure_ascii=False)
        
        print(f"\n📊 卡片创建完成: {len(self.created_cards)} 个")
        return len(self.created_cards) > 0
    
    def step3_deploy_interventions(self):
        """步骤3：投放搜索干预"""
        print("\n" + "="*60)
        print("步骤3/4: 投放搜索干预")
        print("="*60)
        
        if self.dry_run:
            print("🔍 [Dry Run] 将按以下配置投放:")
            interventions = self.config.get('interventions', [])
            for item in interventions:
                print(f"   - {item.get('word_type')}: {item.get('queries')[:50]}...")
            return True
        
        # 构建完整配置（包含卡片ID）
        deploy_config = {
            'project': self.config.get('project', {}),
            'time': self.config.get('time', {}),
            'materials': self.created_cards,
            'interventions': self.config.get('interventions', [])
        }
        
        # 保存临时配置
        temp_config = self.output_dir / 'deploy_config.json'
        with open(temp_config, 'w', encoding='utf-8') as f:
            json.dump(deploy_config, f, indent=2, ensure_ascii=False)
        
        # 执行批量投放
        self.deployer.batch_deploy_from_config(str(temp_config))
        
        # 保存投放结果
        report_file = self.output_dir / f'deploy_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        self.deployer.save_results(str(report_file))
        
        return True
    
    def step4_generate_report(self):
        """步骤4：生成投放报告"""
        print("\n" + "="*60)
        print("步骤4/4: 生成投放报告")
        print("="*60)
        
        report = f"""# {self.config.get('project', {}).get('name', 'Unknown')} 搜索干预投放报告

## 投放时间
{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 项目信息
- 项目名称: {self.config.get('project', {}).get('name', '')}
- 项目简称: {self.config.get('project', {}).get('short_name', '')}
- 项目级别: {self.config.get('project', {}).get('level', '')}

## 物料上传
| 文件名 | URL |
|--------|-----|
"""
        
        for name, info in self.uploaded_materials.items():
            report += f"| {info.get('filename', name)} | {info.get('url', '')[:60]}... |\n"
        
        report += f"""
## 创建卡片
| 名称 | 类型 | ID |
|------|------|-----|
"""
        
        for name, info in self.created_cards.items():
            report += f"| {name} | {info.get('type')} | {info.get('id')} |\n"
        
        report += f"""
## 投放统计
- 总计投放: {len(self.deployer.deployed_items)} 条干预配置

## 输出文件
- 物料列表: `output/uploaded_materials.json`
- 卡片列表: `output/created_cards.json`
- 投放报告: `output/deploy_report_*.json`

---
生成时间: {datetime.now().isoformat()}
"""
        
        report_file = self.output_dir / 'REPORT.md'
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ 报告已生成: {report_file}")
        return True
    
    def run(self):
        """执行完整流程"""
        print("\n" + "="*60)
        print("🚀 B站搜索干预自动投放系统")
        print("="*60)
        print(f"项目目录: {self.project_dir}")
        print(f"Cookie文件: {self.cookie_file}")
        print(f"模式: {'预览模式' if self.dry_run else '实际执行'}")
        
        try:
            # 步骤1: 上传物料
            if not self.step1_upload_materials():
                print("\n❌ 物料上传失败，终止流程")
                return False
            
            # 步骤2: 创建卡片
            if not self.step2_create_cards():
                print("\n⚠️  卡片创建可能有部分失败，继续执行")
            
            # 步骤3: 投放干预
            if not self.step3_deploy_interventions():
                print("\n❌ 投放失败")
                return False
            
            # 步骤4: 生成报告
            self.step4_generate_report()
            
            print("\n" + "="*60)
            print("✅ 所有步骤执行完成！")
            print("="*60)
            print(f"\n📁 输出目录: {self.output_dir}")
            print("📄 查看 REPORT.md 获取完整报告")
            
            return True
            
        except Exception as e:
            print(f"\n❌ 执行异常: {e}")
            import traceback
            traceback.print_exc()
            return False


def main():
    parser = argparse.ArgumentParser(
        description='B站搜索干预自动投放系统 - 主控脚本',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 预览模式（不实际执行）
  python auto_deploy.py --project ./projects/笑晚2026 --cookie ./cookies.json --dry-run
  
  # 实际执行
  python auto_deploy.py --project ./projects/笑晚2026 --cookie ./cookies.json
  
  # 只执行指定步骤
  python auto_deploy.py --project ./projects/笑晚2026 --cookie ./cookies.json --step upload
        """
    )
    
    parser.add_argument('--project', '-p', required=True,
                       help='项目目录路径（包含config和materials子目录）')
    parser.add_argument('--cookie', '-c', required=True,
                       help='Cookie文件路径（JSON格式）')
    parser.add_argument('--dry-run', '-d', action='store_true',
                       help='预览模式，不实际执行API调用')
    parser.add_argument('--step', choices=['upload', 'create', 'deploy', 'all'],
                       default='all', help='执行指定步骤（默认全部）')
    
    args = parser.parse_args()
    
    # 检查项目目录
    project_path = Path(args.project)
    if not project_path.exists():
        print(f"❌ 项目目录不存在: {args.project}")
        sys.exit(1)
    
    # 检查Cookie文件
    if not Path(args.cookie).exists():
        print(f"❌ Cookie文件不存在: {args.cookie}")
        sys.exit(1)
    
    # 创建自动化实例
    automation = SearchInterventionAutomation(
        project_dir=args.project,
        cookie_file=args.cookie,
        dry_run=args.dry_run
    )
    
    # 执行
    success = automation.run()
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()