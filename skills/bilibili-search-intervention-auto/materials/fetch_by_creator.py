#!/usr/bin/env python3
"""
按创建人获取物料数据
查询 weijiaxing, wumengjiao, wangzihan07 创建的所有物料
"""

import json
import subprocess
import sys
import os
from datetime import datetime

# 创建人列表
CREATORS = ["weijiaxing", "wumengjiao", "wangzihan07"]

# Cookie (从环境变量或文件读取)
COOKIE = "logged_out_marketing_header_id=eyJfcmFpbHMiOnsibWVzc2FnZSI6IklqQXpOelJtTWpGakxXRmlaVFl0TkRjeE5DMDRNakV5TFdObU1UQTJORFEwWmpRMFl5ST0iLCJleHAiOm51bGwsInB1ciI6ImNvb2tpZS5sb2dnZWRfb3V0X21hcmtldGluZ19oZWFkZXJfaWQifX0%3D--ec7a1444202c537c2b395fd4d6227adf8f9bf12f; buvid_fp=080118ed69ec6297c1feb64ba6bb748b; username=maoyaqin; SecurityProxySessionID=V1_MDY5OTgxMzgtMzkyMC0zNGY0LTg2MTMtMzA5OWRhZWNkM2M3; _AJSESSIONID=c09c2e6247c63efca85afa2516fbc6d4; uid=9386; buvid3=251BA701-5558-89B2-57F5-8EFC3392AE2A13681infoc; b_nut=1773650913; buvid4=FF15389C-C3E5-C36C-4E8E-1B515BF59A2G13681-026031616-W2YuBMpzRnGOuwjEp4Vfng%3D%3D; b_lsid=F6D745E7_19CF5DA643D; mng-go=c103fb5003382c7dbdba5c4641e0dda110fefd9e3887cf846ab593285e605498"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "examples", "by_creator")

def run_curl(url):
    """执行 curl 请求"""
    cmd = [
        "curl", "-s", url,
        "-H", "authority: manager.bilibili.co",
        "-H", "accept: application/json, text/plain, */*",
        "-H", f"cookie: {COOKIE}",
        "-H", "referer: https://manager.bilibili.co/",
        "-H", "user-agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "--compressed"
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return json.loads(result.stdout)
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None

def fetch_navigation_by_creator(creator):
    """获取导航卡"""
    all_items = []
    pn = 1
    while True:
        url = f"https://manager.bilibili.co/x/admin/feed/card/navigation/list?card_id=&keyword=&pn={pn}&ps=50"
        data = run_curl(url)
        if not data or data.get("code") != 0:
            break
        
        items = data.get("data", {}).get("list", [])
        if not items:
            break
        
        for item in items:
            if item.get("c_uname") == creator or item.get("m_uname") == creator:
                all_items.append(item)
        
        total = data.get("data", {}).get("page", {}).get("total", 0)
        if pn * 50 >= total:
            break
        pn += 1
    
    return all_items

def fetch_app_special_by_creator(creator):
    """获取APP特殊小卡"""
    all_items = []
    pn = 1
    while True:
        url = f"https://manager.bilibili.co/x/admin/ai/mgr/basic/special/list?page={pn}&size=50"
        data = run_curl(url)
        if not data or data.get("code") != 0:
            break
        
        items = data.get("data", {}).get("items", [])
        if not items:
            break
        
        for item in items:
            if item.get("person") == creator:
                all_items.append(item)
        
        total = data.get("data", {}).get("page", {}).get("total", 0)
        if pn * 50 >= total:
            break
        pn += 1
    
    return all_items

def fetch_web_special_by_creator(creator):
    """获取WEB特殊小卡"""
    all_items = []
    pn = 1
    while True:
        url = f"https://manager.bilibili.co/x/admin/feed/search/web/card/list?pn={pn}&ps=50"
        data = run_curl(url)
        if not data or data.get("code") != 0:
            break
        
        items = data.get("data", {}).get("item", [])
        if not items:
            break
        
        for item in items:
            if item.get("person") == creator:
                all_items.append(item)
        
        total = data.get("data", {}).get("page", {}).get("total", 0)
        if pn * 50 >= total:
            break
        pn += 1
    
    return all_items

def fetch_ogv_topic_old_by_creator(creator):
    """获取OGV专题卡旧版"""
    all_items = []
    pn = 1
    while True:
        url = f"https://manager.bilibili.co/x/admin/feed/search/new/ogv/list?pn={pn}&ps=50"
        data = run_curl(url)
        if not data or data.get("code") != 0:
            break
        
        items = data.get("data", {}).get("item", [])
        if not items:
            break
        
        for item in items:
            if item.get("c_uname") == creator or item.get("m_uname") == creator:
                all_items.append(item)
        
        total = data.get("data", {}).get("page", {}).get("total", 0)
        if pn * 50 >= total:
            break
        pn += 1
    
    return all_items

def save_materials(creator, material_type, items):
    """保存物料到文件"""
    if not items:
        return
    
    filename = f"{material_type}_{creator}.json"
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    data = {
        "creator": creator,
        "material_type": material_type,
        "fetch_time": datetime.now().isoformat(),
        "count": len(items),
        "items": items
    }
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"  ✅ 已保存 {len(items)} 条到 {filename}")

def main():
    print("🚀 开始获取指定创建人的物料数据...\n")
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    for creator in CREATORS:
        print(f"\n👤 创建人: {creator}")
        print("-" * 50)
        
        # 导航卡
        print("📋 获取导航卡...")
        nav_items = fetch_navigation_by_creator(creator)
        save_materials(creator, "navigation", nav_items)
        
        # APP特殊小卡
        print("📱 获取APP特殊小卡...")
        app_items = fetch_app_special_by_creator(creator)
        save_materials(creator, "app_special", app_items)
        
        # WEB特殊小卡
        print("🌐 获取WEB特殊小卡...")
        web_items = fetch_web_special_by_creator(creator)
        save_materials(creator, "web_special", web_items)
        
        # OGV专题卡旧版
        print("📺 获取OGV专题卡旧版...")
        ogv_items = fetch_ogv_topic_old_by_creator(creator)
        save_materials(creator, "ogv_topic_old", ogv_items)
    
    print(f"\n✅ 完成！数据已保存到: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
