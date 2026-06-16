#!/usr/bin/env python3
"""
B站搜索干预 - 图片上传工具

用法:
    python upload_image.py --file /path/to/image.jpg
    python upload_image.py --file image.png --bucket archive
    python upload_image.py --file image.gif --dry-run  # 预览不实际上传
"""

import json
import sys
import argparse
import urllib.request
import urllib.error
from pathlib import Path
import mimetypes
import uuid

API_UPLOAD = "https://manager.bilibili.co/x/admin/upload/file/upload/v2"

def load_cookie():
    """从 cookie.json 加载"""
    cookie_file = Path(__file__).parent.parent / "cookie.json"
    with open(cookie_file, 'r') as f:
        cookies = json.load(f)
    return "; ".join([f"{k}={v}" for k, v in cookies.items()])

def upload_image(file_path: str, bucket: str = "archive", dry_run: bool = False):
    """
    上传图片到B站
    
    Args:
        file_path: 本地图片路径
        bucket: 存储桶，默认 archive
        dry_run: 是否为预览模式（不实际上传）
    
    Returns:
        上传后的图片URL
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        print(f"❌ 文件不存在: {file_path}")
        return None
    
    # 检测文件类型
    content_type, _ = mimetypes.guess_type(str(file_path))
    if not content_type or not content_type.startswith('image/'):
        print(f"❌ 不支持的文件类型: {content_type}")
        print("   支持的类型: image/jpeg, image/png, image/gif, image/webp")
        return None
    
    print(f"📤 准备上传图片...")
    print(f"   文件: {file_path}")
    print(f"   大小: {file_path.stat().st_size / 1024:.1f} KB")
    print(f"   类型: {content_type}")
    print(f"   存储桶: {bucket}")
    
    if dry_run:
        print("\n⚠️  预览模式，不实际上传")
        return None
    
    # 读取文件内容
    with open(file_path, 'rb') as f:
        file_data = f.read()
    
    # 构建 multipart/form-data
    boundary = f"----WebKitFormBoundary{uuid.uuid4().hex[:16]}"
    
    # 构建请求体
    body_parts = []
    
    # content_type 字段
    body_parts.append(f'--{boundary}\r\n'.encode())
    body_parts.append(b'Content-Disposition: form-data; name="content_type"\r\n\r\n')
    body_parts.append(f'{content_type}\r\n'.encode())
    
    # bucket 字段
    body_parts.append(f'--{boundary}\r\n'.encode())
    body_parts.append(b'Content-Disposition: form-data; name="bucket"\r\n\r\n')
    body_parts.append(f'{bucket}\r\n'.encode())
    
    # file 字段
    body_parts.append(f'--{boundary}\r\n'.encode())
    body_parts.append(f'Content-Disposition: form-data; name="file"; filename="{file_path.name}"\r\n'.encode())
    body_parts.append(f'Content-Type: {content_type}\r\n\r\n'.encode())
    body_parts.append(file_data)
    body_parts.append(b'\r\n')
    
    # 结束 boundary
    body_parts.append(f'--{boundary}--\r\n'.encode())
    
    body = b''.join(body_parts)
    
    # 准备请求
    cookie = load_cookie()
    headers = {
        'Accept': '*/*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Content-Type': f'multipart/form-data; boundary={boundary}',
        'Origin': 'https://manager.bilibili.co',
        'Referer': 'https://manager.bilibili.co/ai/traffic/rk1-alienation',
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'X-Requested-With': 'XMLHttpRequest',
        'Cookie': cookie
    }
    
    req = urllib.request.Request(API_UPLOAD, data=body, headers=headers, method='POST')
    
    try:
        print("\n⏳ 上传中...")
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode('utf-8'))
            
            if result.get('code') == 0:
                data = result.get('data', {})
                url = data.get('url') or data.get('image_url') or data.get('file_url')
                
                if url:
                    print(f"✅ 上传成功！")
                    print(f"   图片URL: {url}")
                    return url
                else:
                    print(f"✅ 上传成功，但无法获取URL")
                    print(f"   响应数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
                    return None
            else:
                print(f"❌ 上传失败: {result.get('message', '未知错误')}")
                print(f"   完整响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
                return None
                
    except urllib.error.HTTPError as e:
        print(f"❌ HTTP 错误: {e.code}")
        print(f"   响应: {e.read().decode('utf-8')[:500]}")
        return None
    except Exception as e:
        print(f"❌ 上传失败: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description='上传图片到B站')
    parser.add_argument('--file', '-f', required=True, help='本地图片文件路径')
    parser.add_argument('--bucket', '-b', default='archive', help='存储桶（默认: archive）')
    parser.add_argument('--dry-run', '-d', action='store_true', help='预览模式（不实际上传）')
    
    args = parser.parse_args()
    
    url = upload_image(args.file, args.bucket, args.dry_run)
    
    if url and not args.dry_run:
        print(f"\n💡 使用示例:")
        print(f'   "pic_url": "{url}"')
    
    sys.exit(0 if (url or args.dry_run) else 1)

if __name__ == "__main__":
    main()
