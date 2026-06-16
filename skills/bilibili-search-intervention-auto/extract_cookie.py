#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站Cookie自动提取器
自动打开浏览器、访问管理后台、等待登录、提取Cookie
"""

import os
import sys
import json
import time
from pathlib import Path

def check_dependencies():
    """检查依赖是否安装"""
    try:
        from playwright.sync_api import sync_playwright
        return True
    except ImportError:
        print("❌ 未安装 Playwright")
        print("\n正在安装依赖...")
        os.system("pip install playwright")
        os.system("playwright install chromium")
        print("✅ 依赖安装完成，请重新运行脚本")
        return False

def extract_cookie():
    """提取Cookie主函数"""
    from playwright.sync_api import sync_playwright
    
    print("\n" + "="*60)
    print("🔐 B站管理后台Cookie自动提取器")
    print("="*60)
    
    print("\n📋 步骤说明：")
    print("1. 将自动打开Chrome浏览器")
    print("2. 访问B站管理后台")
    print("3. 请手动登录（扫描二维码或密码）")
    print("4. 登录成功后按回车继续")
    print("5. 脚本自动提取Cookie并保存\n")
    
    output_file = input("Cookie保存路径 [./cookie.json]：") or "./cookie.json"
    
    with sync_playwright() as p:
        # 启动浏览器（有界面模式）
        print("\n🚀 正在启动浏览器...")
        browser = p.chromium.launch(
            headless=False,  # 有界面，方便登录
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context = browser.new_context(
            viewport={'width': 1440, 'height': 900}
        )
        
        page = context.new_page()
        
        # 访问管理后台
        login_url = "https://manager.bilibili.co/v2/#/search-mng/rk1-alienation"
        print(f"🌐 正在访问：{login_url}")
        page.goto(login_url)
        
        print("\n" + "="*60)
        print("⏳ 请在浏览器中完成登录")
        print("="*60)
        print("\n登录方式：")
        print("  • 扫描二维码")
        print("  • 或输入账号密码")
        print("\n登录成功后，回到这里按回车继续...")
        
        input("\n👉 按回车键继续（登录完成后）...")
        
        # 等待页面加载
        print("\n⏳ 正在等待页面稳定...")
        time.sleep(3)
        
        # 提取Cookie
        print("🍪 正在提取Cookie...")
        cookies = context.cookies()
        
        # 转换为字典格式
        cookie_dict = {}
        for cookie in cookies:
            cookie_dict[cookie['name']] = cookie['value']
        
        # 筛选需要的Cookie
        needed_keys = [
            'buvid3', 'buvid4', 'buvid_fp',
            'uid', 'username',
            'mng-bilibili', 'mng-go',
            'SecurityProxySessionID',
            '_AJSESSIONID', 'b_lsid'
        ]
        
        result = {}
        for key in needed_keys:
            if key in cookie_dict:
                result[key] = cookie_dict[key]
        
        # 显示提取结果
        print("\n📊 提取结果：")
        print("-"*40)
        for key in result:
            # 部分隐藏敏感信息
            value = result[key]
            if len(value) > 20:
                display = value[:10] + "..." + value[-5:]
            else:
                display = value
            print(f"  {key}: {display}")
        print("-"*40)
        print(f"  共提取：{len(result)} 个Cookie")
        
        # 保存到文件
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Cookie已保存到：{output_file}")
        
        # 可选：关闭浏览器
        close_browser = input("\n是否关闭浏览器？(y/n) [y]：").lower() != 'n'
        if close_browser:
            browser.close()
            print("👋 浏览器已关闭")
        else:
            print("💡 浏览器保持打开，请手动关闭")
            input("按回车键退出脚本...")
        
        return True

def main():
    """主函数"""
    # 检查依赖
    if not check_dependencies():
        return
    
    try:
        extract_cookie()
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户取消操作")
    except Exception as e:
        print(f"\n❌ 发生错误：{e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()