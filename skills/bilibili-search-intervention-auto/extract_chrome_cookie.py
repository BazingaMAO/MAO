#!/usr/bin/env python3
"""
从 Chrome 自动提取 B 站管理后台 Cookie
适用于 macOS
"""

import os
import sys
import sqlite3
import shutil
import tempfile
import json
import base64
from pathlib import Path

# 需要安装: pip install pykeychain
# 或者使用 security 命令行工具


def get_chrome_safe_storage_key() -> bytes:
    """从 macOS Keychain 获取 Chrome Safe Storage 密码"""
    import subprocess
    
    # 尝试获取 Chrome Safe Storage 密码
    cmd = [
        "security", "find-generic-password",
        "-s", "Chrome Safe Storage",
        "-w"  # 只输出密码
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout.strip().encode('utf-8')
    except Exception as e:
        print(f"⚠️ 无法从 Keychain 获取密码: {e}")
    
    # 如果失败，尝试空密码（旧版本 Chrome）
    return b"peanuts"


def derive_key(password: bytes) -> bytes:
    """从密码派生加密密钥 (PBKDF2)"""
    import hashlib
    import hmac
    
    # Chrome 使用 PBKDF2 with SHA1, 1003 iterations, 16-byte salt
    salt = b"saltysalt"
    iterations = 1003
    keylen = 16
    
    return hashlib.pbkdf2_hmac('sha1', password, salt, iterations, keylen)


def decrypt_cookie_value(encrypted_value: bytes, key: bytes) -> str:
    """解密 Chrome cookie 值 (AES-128-CBC)"""
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend
    
    # Chrome 加密格式: "v10" + 12-byte nonce + ciphertext + 16-byte tag (AES-GCM)
    # 或者 "v11" + ... (不同版本可能不同)
    
    if encrypted_value[:3] == b"v10":
        # 旧版本: AES-128-CBC with fixed IV
        iv = b" " * 16
        ciphertext = encrypted_value[3:]  # 去掉 "v10" 前缀
        
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        decrypted = decryptor.update(ciphertext) + decryptor.finalize()
        
        # 去掉 PKCS7 padding
        padding_len = decrypted[-1]
        result = decrypted[:-padding_len]
        
        # 新版 Chrome v10 格式在解密后的数据前面有 32 字节的额外 header
        # 真正的 cookie 值从第 33 字节开始（跳过 32 字节 header）
        if len(result) > 32:
            # 跳过前 32 字节，直接从第 33 字节开始
            clean_result = result[32:]
        else:
            clean_result = result
        
        try:
            text = clean_result.decode('utf-8', errors='ignore')
            return text
        except Exception:
            return clean_result.decode('utf-8', errors='ignore')
    
    elif encrypted_value[:3] == b"v11":
        # 新版本: AES-256-GCM
        # 需要更多处理，暂时返回提示
        raise NotImplementedError("v11 加密格式需要额外处理，请使用 Chrome 扩展方式导出")
    
    else:
        # 可能是明文（旧数据）
        return encrypted_value.decode('utf-8', errors='ignore')


def get_chrome_cookies(domain: str, cookie_names: list = None) -> dict:
    """
    从 Chrome 获取指定域名的 cookies
    
    Args:
        domain: 域名过滤 (如 "%bilibili.co%")
        cookie_names: 特定的 cookie 名称列表，None 表示获取所有
    
    Returns:
        dict: {cookie_name: cookie_value}
    """
    # 可能的 Chrome Cookie 路径
    possible_paths = [
        "~/Library/Application Support/Google/Chrome/Default/Cookies",
        "~/Library/Application Support/Google/Chrome/Profile 1/Cookies",
        "~/Library/Application Support/Chromium/Default/Cookies",
    ]
    
    cookie_db = None
    for path in possible_paths:
        full_path = os.path.expanduser(path)
        if os.path.exists(full_path):
            cookie_db = full_path
            break
    
    if not cookie_db:
        raise FileNotFoundError("未找到 Chrome Cookie 数据库")
    
    # 复制数据库（避免 Chrome 锁定）
    tmp_fd, tmp_path = tempfile.mkstemp(suffix=".db")
    os.close(tmp_fd)
    shutil.copy2(cookie_db, tmp_path)
    
    try:
        # 获取解密密钥
        safe_storage_key = get_chrome_safe_storage_key()
        derived_key = derive_key(safe_storage_key)
        
        conn = sqlite3.connect(tmp_path)
        cursor = conn.cursor()
        
        # 查询 cookies
        if cookie_names:
            placeholders = ','.join(['?' for _ in cookie_names])
            query = f"""
                SELECT name, encrypted_value 
                FROM cookies 
                WHERE host_key LIKE ? 
                AND name IN ({placeholders})
            """
            cursor.execute(query, [domain] + cookie_names)
        else:
            query = """
                SELECT name, encrypted_value 
                FROM cookies 
                WHERE host_key LIKE ?
            """
            cursor.execute(query, (domain,))
        
        cookies = {}
        for name, encrypted_value in cursor.fetchall():
            try:
                decrypted = decrypt_cookie_value(encrypted_value, derived_key)
                cookies[name] = decrypted
            except Exception as e:
                print(f"⚠️ 解密 {name} 失败: {e}")
                continue
        
        conn.close()
        return cookies
        
    finally:
        os.unlink(tmp_path)


def get_bilibili_manager_cookies() -> dict:
    """获取 B 站管理后台所需的所有 cookies"""
    
    # B 站管理后台需要的 cookies
    required_cookies = [
        "_AJSESSIONID",
        "mng-bilibili",
        "mng-go",
        "SecurityProxySessionID",
        "uid",
        "username",
        "buvid3",
        "buvid4",
        "b_lsid",
    ]
    
    try:
        cookies = get_chrome_cookies("%bilibili.co%", required_cookies)
        
        # 检查必需的 cookie
        missing = [name for name in required_cookies if name not in cookies]
        if missing:
            print(f"⚠️ 缺少以下 cookies: {missing}")
            print("请确保已在 Chrome 中登录 manager.bilibili.co")
        
        return cookies
        
    except Exception as e:
        print(f"❌ 获取 cookies 失败: {e}")
        return {}


def save_cookies_to_json(cookies: dict, output_path: str = None):
    """保存 cookies 到 JSON 文件"""
    if not output_path:
        output_path = os.path.expanduser(
            "~/.openclaw/workspace/skills/bilibili-search-intervention-auto/cookie.json"
        )
    
    # 确保目录存在
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(cookies, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Cookies 已保存到: {output_path}")
    return output_path


def main():
    print("🔍 正在从 Chrome 提取 B 站管理后台 Cookie...")
    print()
    
    # 获取 cookies
    cookies = get_bilibili_manager_cookies()
    
    if not cookies:
        print("❌ 未能获取任何 cookies")
        print("请检查：")
        print("  1. Chrome 是否已安装")
        print("  2. 是否已在 Chrome 中登录 manager.bilibili.co")
        print("  3. 是否允许访问 Chrome Safe Storage")
        sys.exit(1)
    
    # 显示获取到的 cookies
    print("📋 获取到的 cookies:")
    for name in cookies:
        value = cookies[name]
        masked = value[:10] + "..." if len(value) > 10 else value
        print(f"  ✓ {name}: {masked}")
    print()
    
    # 保存到文件
    output_path = save_cookies_to_json(cookies)
    
    print()
    print("🎉 Cookie 自动更新完成！")
    print(f"   文件路径: {output_path}")


if __name__ == "__main__":
    main()
