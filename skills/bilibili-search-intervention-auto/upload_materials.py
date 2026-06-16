#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站搜索干预自动投放系统 - 图片上传模块
"""

import os
import sys
import json
import requests
import argparse
from pathlib import Path
from typing import Dict, Optional, Tuple

class BilibiliUploader:
    """B站图片上传器"""
    
    UPLOAD_URL = "https://upload.bilibili.com/x/upload/web"
    
    def __init__(self, cookie_file: str):
        self.cookie_file = cookie_file
        self.cookies = self._load_cookies()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Referer': 'https://manager.bilibili.co'
        })
    
    def _load_cookies(self) -> Dict[str, str]:
        """加载Cookie"""
        try:
            with open(self.cookie_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ 加载Cookie失败: {e}")
            sys.exit(1)
    
    def upload_image(self, image_path: str) -> Optional[str]:
        """
        上传图片到B站
        
        Args:
            image_path: 本地图片路径
            
        Returns:
            图片URL或None
        """
        if not os.path.exists(image_path):
            print(f"❌ 图片不存在: {image_path}")
            return None
        
        try:
            with open(image_path, 'rb') as f:
                files = {'file': f}
                data = {'category': 'archive'}
                
                response = self.session.post(
                    self.UPLOAD_URL,
                    files=files,
                    data=data,
                    cookies=self.cookies,
                    timeout=30
                )
                
                result = response.json()
                
                if result.get('code') == 0:
                    url = result['data']['url']
                    print(f"✅ 上传成功: {os.path.basename(image_path)}")
                    print(f"   URL: {url}")
                    return url
                else:
                    print(f"❌ 上传失败: {result.get('message', '未知错误')}")
                    return None
                    
        except Exception as e:
            print(f"❌ 上传异常: {e}")
            return None
    
    def batch_upload(self, materials_dir: str) -> Dict[str, str]:
        """
        批量上传目录下所有图片
        
        Returns:
            文件名 -> URL 映射
        """
        materials_path = Path(materials_dir)
        if not materials_path.exists():
            print(f"❌ 物料目录不存在: {materials_dir}")
            return {}
        
        results = {}
        image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
        
        print(f"\n📁 开始批量上传: {materials_dir}\n")
        
        for image_file in sorted(materials_path.iterdir()):
            if image_file.suffix.lower() in image_extensions:
                url = self.upload_image(str(image_file))
                if url:
                    results[image_file.stem] = {
                        'filename': image_file.name,
                        'url': url,
                        'path': str(image_file)
                    }
                print()
        
        return results


def main():
    parser = argparse.ArgumentParser(description='B站图片上传工具')
    parser.add_argument('--cookie', '-c', required=True, help='Cookie文件路径')
    parser.add_argument('--file', '-f', help='单个图片文件路径')
    parser.add_argument('--dir', '-d', help='批量上传目录')
    parser.add_argument('--output', '-o', help='输出结果到JSON文件')
    
    args = parser.parse_args()
    
    uploader = BilibiliUploader(args.cookie)
    
    if args.file:
        # 上传单个文件
        url = uploader.upload_image(args.file)
        if url and args.output:
            with open(args.output, 'w') as f:
                json.dump({'url': url}, f, indent=2)
    
    elif args.dir:
        # 批量上传
        results = uploader.batch_upload(args.dir)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            print(f"\n💾 结果已保存: {args.output}")
        
        print(f"\n📊 上传统计: 成功 {len(results)} 个")
    
    else:
        print("❌ 请指定 --file 或 --dir 参数")
        sys.exit(1)


if __name__ == '__main__':
    main()