#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站搜索干预自动投放 - Excel配置读取器
直接读取Excel文件的分阶段配置总表
"""

import os
import sys
import json
import argparse
from pathlib import Path

def check_excel_support():
    """检查是否支持Excel读取"""
    try:
        import openpyxl
        return 'openpyxl'
    except ImportError:
        try:
            import xlrd
            return 'xlrd'
        except ImportError:
            return None

def install_dependencies():
    """安装依赖"""
    print("📦 安装Excel读取依赖...")
    os.system("pip install openpyxl -q")
    print("✅ 安装完成，请重新运行")
    sys.exit(0)

def read_excel_config(excel_file: str, sheet_name: str = None) -> dict:
    """
    读取Excel配置文件
    
    期望的Excel结构：
    - 第一行：表头（词包类型、词包Query、预热期、直播期、点播期、备注）
    - 后续行：具体配置
    """
    from openpyxl import load_workbook
    
    wb = load_workbook(excel_file, data_only=True)
    
    # 如果未指定sheet，使用第一个
    if sheet_name is None:
        sheet = wb.active
    else:
        sheet = wb[sheet_name]
    
    # 读取表头
    headers = []
    for cell in sheet[1]:
        if cell.value:
            headers.append(str(cell.value).strip())
    
    print(f"📊 检测到表头：{headers}")
    
    # 标准表头映射
    header_mapping = {
        '词包类型': 'word_type',
        '词包Query': 'queries',
        '词包query': 'queries',
        'query': 'queries',
        '预热期': 'preheat',
        '直播期': 'live',
        '点播期': 'vod',
        '备注': 'note'
    }
    
    # 解析每一行
    interventions = []
    
    for row_idx, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
        # 跳过空行
        if not any(row):
            continue
        
        row_data = {}
        for idx, header in enumerate(headers):
            if idx < len(row):
                value = row[idx]
                if value is not None:
                    key = header_mapping.get(header, header)
                    row_data[key] = str(value).strip() if value else ""
        
        if row_data.get('word_type') and row_data.get('queries'):
            interventions.append(row_data)
            print(f"  ✓ 读取行 {row_idx}: {row_data.get('word_type', 'Unknown')}")
    
    return {
        'headers': headers,
        'interventions': interventions,
        'total': len(interventions)
    }

def parse_phase_config(phase_text: str) -> dict:
    """
    解析阶段配置文本
    
    输入示例：
    【APP】\n1位：特殊小卡 183048\n②inline-ogv\n【Web】\n1位：PGC卡
    
    输出：
    {
        'app': [{'pos': 'rk1', 'config': '特殊小卡 183048'}, ...],
        'web': [...],
        'harmony': [...]
    }
    """
    platforms = {'app': [], 'web': [], 'harmony': []}
    current_platform = None
    
    if not phase_text:
        return platforms
    
    lines = phase_text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # 检测平台标签
        if '【APP】' in line or '[APP]' in line:
            current_platform = 'app'
            continue
        elif '【Web】' in line or '[Web]' in line:
            current_platform = 'web'
            continue
        elif '【鸿蒙】' in line or '[鸿蒙]' in line:
            current_platform = 'harmony'
            continue
        
        # 解析位次配置
        if current_platform and line:
            # 提取位次
            pos = None
            if line.startswith('1位') or line.startswith('rk1'):
                pos = 'rk1'
            elif line.startswith('2位') or line.startswith('rk2'):
                pos = 'rk2'
            elif line.startswith('3位') or line.startswith('rk3'):
                pos = 'rk3'
            elif line.startswith('①'):
                pos = '①'
            elif line.startswith('②'):
                pos = '②'
            elif line.startswith('③'):
                pos = '③'
            elif line.startswith('④'):
                pos = '④'
            
            # 提取配置内容
            config_text = line
            if '：' in line:
                config_text = line.split('：', 1)[1]
            elif ':' in line:
                config_text = line.split(':', 1)[1]
            
            if pos:
                platforms[current_platform].append({
                    'pos': pos,
                    'config': config_text.strip()
                })
    
    return platforms

def convert_to_deploy_config(excel_data: dict, project_config: dict = None) -> dict:
    """
    将Excel数据转换为部署配置
    """
    deploy_config = {
        'project': project_config or {},
        'interventions': []
    }
    
    for item in excel_data['interventions']:
        intervention = {
            'word_type': item.get('word_type', ''),
            'queries': item.get('queries', ''),
            'phases': {}
        }
        
        # 解析各阶段配置
        for phase_name in ['preheat', 'live', 'vod']:
            phase_text = item.get(phase_name, '')
            if phase_text:
                parsed = parse_phase_config(phase_text)
                # 只保留有配置的平台
                intervention['phases'][phase_name] = {
                    k: v for k, v in parsed.items() if v
                }
        
        if intervention['queries']:
            deploy_config['interventions'].append(intervention)
    
    return deploy_config

def main():
    parser = argparse.ArgumentParser(description='Excel配置读取工具')
    parser.add_argument('--excel', '-e', required=True, help='Excel文件路径')
    parser.add_argument('--sheet', '-s', help='工作表名称（默认第一个）')
    parser.add_argument('--output', '-o', default='./deploy_config.json', help='输出JSON文件')
    parser.add_argument('--preview', '-p', action='store_true', help='仅预览，不保存')
    
    args = parser.parse_args()
    
    # 检查依赖
    lib = check_excel_support()
    if not lib:
        install_dependencies()
    
    print(f"\n📖 正在读取Excel: {args.excel}")
    print(f"📑 使用库: {lib}\n")
    
    # 读取Excel
    try:
        data = read_excel_config(args.excel, args.sheet)
        print(f"\n✅ 成功读取 {data['total']} 条配置")
    except Exception as e:
        print(f"\n❌ 读取失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    # 转换为部署配置
    deploy_config = convert_to_deploy_config(data)
    
    # 显示预览
    print("\n" + "="*60)
    print("📋 配置预览")
    print("="*60)
    
    for idx, item in enumerate(deploy_config['interventions'], 1):
        print(f"\n{idx}. {item['word_type']}")
        print(f"   Query: {item['queries'][:80]}...")
        for phase, platforms in item['phases'].items():
            print(f"   {phase}: {list(platforms.keys())}")
    
    # 保存
    if not args.preview:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(deploy_config, f, indent=2, ensure_ascii=False)
        print(f"\n💾 配置已保存: {args.output}")
    
    print(f"\n📊 总计: {len(deploy_config['interventions'])} 个词包配置")

if __name__ == '__main__':
    main()