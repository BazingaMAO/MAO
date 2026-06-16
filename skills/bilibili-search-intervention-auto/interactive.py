#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站搜索干预自动投放 - 交互式命令行工具
通过对话即可执行，无需记忆复杂参数
"""

import os
import sys
import json

# 设置项目根目录
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

def print_menu():
    """打印主菜单"""
    print("\n" + "="*60)
    print("🚀 B站搜索干预自动投放系统")
    print("="*60)
    print("\n可用命令：")
    print("  1. 上传图片      - 上传物料图片")
    print("  2. 创建卡片      - 创建特殊小卡/导航卡")
    print("  3. 投放干预      - 配置搜索干预位次")
    print("  4. 一键部署      - 执行完整流程")
    print("  5. 查看状态      - 检查已上传的物料和卡片")
    print("  6. 退出")
    print("\n输入数字 (1-6)：", end="")

def upload_interactive():
    """交互式上传"""
    print("\n📤 图片上传")
    print("-"*40)
    
    cookie_file = input("Cookie文件路径 [./cookie.json]：") or "./cookie.json"
    
    materials_dir = input("物料目录 [./materials]：") or "./materials"
    
    # 显示将要上传的文件
    import os
    from pathlib import Path
    
    materials_path = Path(materials_dir)
    if materials_path.exists():
        image_files = [f for f in materials_path.iterdir() 
                      if f.suffix.lower() in {'.jpg', '.jpeg', '.png', '.gif', '.webp'}]
        if image_files:
            print(f"\n找到 {len(image_files)} 个图片文件：")
            for f in sorted(image_files):
                print(f"  - {f.name}")
        else:
            print("\n⚠️ 未找到图片文件")
            return
    
    confirm = input("\n确认上传？(y/n)：").lower()
    if confirm == 'y':
        # 执行上传
        from upload_materials import BilibiliUploader
        
        uploader = BilibiliUploader(cookie_file)
        results = uploader.batch_upload(str(materials_path))
        
        # 保存结果
        output_file = input("\n保存结果到 [./uploaded.json]：") or "./uploaded.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ 上传完成，结果保存到：{output_file}")
    else:
        print("已取消")

def create_card_interactive():
    """交互式创建卡片"""
    print("\n🎴 创建卡片")
    print("-"*40)
    
    print("\n卡片类型：")
    print("  1. 异化卡（特殊小卡）")
    print("  2. 导航卡")
    print("\n选择 [1]：", end="")
    
    choice = input() or "1"
    
    cookie_file = input("Cookie文件路径 [./cookie.json]：") or "./cookie.json"
    
    if choice == "1":
        # 异化卡
        title = input("卡片标题：")
        cover_url = input("封面图片URL：")
        jump_url = input("跳转链接：")
        
        from create_cards import BilibiliCardCreator
        
        creator = BilibiliCardCreator(cookie_file)
        card_id = creator.create_alienation_card(
            title=title,
            cover_url=cover_url,
            jump_url=jump_url
        )
        
        if card_id:
            print(f"\n✅ 卡片创建成功，ID：{card_id}")
            print("请记录此ID用于后续投放")
    
    elif choice == "2":
        # 导航卡
        name = input("导航卡名称：")
        tabs_file = input("Tab配置文件路径：")
        
        try:
            with open(tabs_file, 'r', encoding='utf-8') as f:
                tabs = json.load(f)
        except Exception as e:
            print(f"❌ 读取Tab配置失败：{e}")
            return
        
        from create_cards import BilibiliCardCreator
        
        creator = BilibiliCardCreator(cookie_file)
        card_id = creator.create_navigation_card(name=name, tabs=tabs)
        
        if card_id:
            print(f"\n✅ 导航卡创建成功，ID：{card_id}")

def deploy_interactive():
    """交互式投放"""
    print("\n🎯 投放搜索干预")
    print("-"*40)
    
    cookie_file = input("Cookie文件路径 [./cookie.json]：") or "./cookie.json"
    
    print("\n投放方式：")
    print("  1. 单条投放（简单）")
    print("  2. 批量投放（配置文件）")
    print("\n选择 [1]：", end="")
    
    choice = input() or "1"
    
    if choice == "1":
        # 单条投放
        query = input("搜索词（分号分隔多个）：")
        
        print("\n平台：")
        print("  1. APP")
        print("  2. Web")
        print("  3. 鸿蒙")
        platform_choice = input("选择 [1]：") or "1"
        platform_map = {"1": "app", "2": "web", "3": "harmony"}
        platform = platform_map.get(platform_choice, "app")
        
        position = input("位次（rk1/rk2/rk3/①/②）：") or "rk1"
        card_id = int(input("卡片ID："))
        start_time = input("开始时间（2026-01-27 10:00:00）：")
        end_time = input("结束时间（2026-02-17 18:29:59）：")
        
        confirm = input(f"\n确认投放？\n  Query: {query}\n  平台: {platform}\n  位次: {position}\n  卡片: {card_id}\n  时间: {start_time} ~ {end_time}\n(y/n)：").lower()
        
        if confirm == 'y':
            from deploy_interventions import BilibiliInterventionDeployer
            
            deployer = BilibiliInterventionDeployer(cookie_file)
            deployer.deploy_intervention(
                query=query,
                platform=platform,
                position=position,
                card_id=card_id,
                start_time=start_time,
                end_time=end_time
            )
    
    elif choice == "2":
        # 批量投放
        config_file = input("配置文件路径：")
        
        from deploy_interventions import BilibiliInterventionDeployer
        
        deployer = BilibiliInterventionDeployer(cookie_file)
        deployer.batch_deploy_from_config(config_file)
        
        output_file = input("\n保存报告到 [./deploy_report.json]：") or "./deploy_report.json"
        deployer.save_results(output_file)

def one_key_deploy():
    """一键部署"""
    print("\n🚀 一键部署")
    print("-"*40)
    
    project_dir = input("项目目录 [./project]：") or "./project"
    cookie_file = input("Cookie文件路径 [./cookie.json]：") or "./cookie.json"
    
    dry_run = input("\n预览模式（不实际执行）？(y/n) [n]：").lower() == 'y'
    
    from auto_deploy import SearchInterventionAutomation
    
    automation = SearchInterventionAutomation(
        project_dir=project_dir,
        cookie_file=cookie_file,
        dry_run=dry_run
    )
    
    success = automation.run()
    
    if success:
        print("\n✅ 部署完成！")
    else:
        print("\n❌ 部署失败，请检查日志")

def check_status():
    """查看状态"""
    print("\n📊 状态查看")
    print("-"*40)
    
    # 检查已上传的物料
    if os.path.exists("./uploaded.json"):
        with open("./uploaded.json", 'r', encoding='utf-8') as f:
            uploaded = json.load(f)
        print(f"\n📤 已上传物料：{len(uploaded)} 个")
        for name, info in uploaded.items():
            print(f"  - {info.get('filename', name)}")
    else:
        print("\n📤 已上传物料：无")
    
    # 检查已创建的卡片
    print("\n🎴 已创建卡片：请查看输出目录的 created_cards.json")
    
    # 检查投放记录
    print("\n🎯 投放记录：请查看输出目录的 deploy_report_*.json")

def main():
    """主循环"""
    while True:
        print_menu()
        choice = input().strip()
        
        if choice == "1":
            upload_interactive()
        elif choice == "2":
            create_card_interactive()
        elif choice == "3":
            deploy_interactive()
        elif choice == "4":
            one_key_deploy()
        elif choice == "5":
            check_status()
        elif choice == "6":
            print("\n👋 再见！")
            break
        else:
            print("\n⚠️ 无效选择，请重新输入")

if __name__ == '__main__':
    main()