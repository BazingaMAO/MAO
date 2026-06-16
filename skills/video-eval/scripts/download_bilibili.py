#!/usr/bin/env python3
"""
B站视频下载脚本
支持单个视频和批量下载
"""
import os
import sys
import json
import argparse
import subprocess
from pathlib import Path
from urllib.parse import urlparse, parse_qs


def extract_bvid(url):
    """从B站URL中提取BV号"""
    parsed = urlparse(url)
    
    # 处理多种URL格式
    # https://www.bilibili.com/video/BV1xx411c7mD
    # https://b23.tv/BV1xx411c7mD
    # https://www.bilibili.com/video/av12345678 (旧格式)
    
    path = parsed.path
    
    # 从路径中提取BV号
    if '/video/' in path:
        parts = path.split('/')
        for part in parts:
            if part.startswith('BV') or part.startswith('av'):
                return part
    
    # b23.tv短链接处理
    if 'b23.tv' in parsed.netloc:
        # 需要获取重定向后的URL
        import urllib.request
        try:
            req = urllib.request.Request(url, method='HEAD')
            req.add_header('User-Agent', 'Mozilla/5.0')
            response = urllib.request.urlopen(req)
            real_url = response.geturl()
            return extract_bvid(real_url)
        except:
            pass
    
    return None


def download_video(url, output_dir="./downloads", quality="best", audio_only=False):
    """
    使用yt-dlp下载B站视频
    
    Args:
        url: B站视频URL
        output_dir: 输出目录
        quality: 视频质量 (best, worst, 或具体格式如"bv+ba/b")
        audio_only: 是否只下载音频
    
    Returns:
        dict: 包含下载结果和文件路径
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # 构建输出模板
    output_template = str(output_path / "%(title)s.%(ext)s")
    
    # 构建yt-dlp命令
    cmd = ["yt-dlp", "-o", output_template]
    
    # 质量设置
    if audio_only:
        cmd.extend(["-f", "ba", "-x", "--audio-format", "mp3"])
    else:
        if quality == "best":
            cmd.extend(["-f", "bv+ba/b"])
        elif quality == "worst":
            cmd.extend(["-f", "wv+wa/w"])
        else:
            cmd.extend(["-f", quality])
    
    # 添加其他选项
    cmd.extend([
        "--write-info-json",  # 写入视频信息
        "--no-warnings",
        "--progress",
        url
    ])
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )
        
        # 解析输出找到下载的文件
        info_json = None
        video_file = None
        
        for line in result.stderr.split('\n') + result.stdout.split('\n'):
            if '[download] Destination:' in line:
                video_file = line.split('[download] Destination:')[1].strip()
            elif '.info.json' in line and 'Writing video metadata' in line:
                info_json = line.split('to ')[-1].strip().rstrip("'")
        
        # 尝试从输出目录中找到最新的视频文件
        if not video_file:
            video_files = sorted(
                output_path.glob("*.mp4"),
                key=lambda x: x.stat().st_mtime,
                reverse=True
            )
            if video_files:
                video_file = str(video_files[0])
        
        # 读取视频信息
        info = {}
        if info_json and os.path.exists(info_json):
            with open(info_json, 'r', encoding='utf-8') as f:
                info = json.load(f)
        
        return {
            "success": True,
            "video_path": video_file,
            "info": info,
            "bvid": extract_bvid(url)
        }
        
    except subprocess.CalledProcessError as e:
        return {
            "success": False,
            "error": e.stderr,
            "stdout": e.stdout
        }


def download_batch(urls_file, output_dir="./downloads", quality="best"):
    """
    批量下载视频
    
    Args:
        urls_file: 包含URL列表的文件路径
        output_dir: 输出目录
        quality: 视频质量
    
    Returns:
        list: 每个视频的下载结果
    """
    results = []
    
    with open(urls_file, 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] Downloading: {url}")
        result = download_video(url, output_dir, quality)
        results.append({
            "url": url,
            **result
        })
    
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download Bilibili videos")
    parser.add_argument("url", help="Video URL or file containing URLs (for batch)")
    parser.add_argument("-o", "--output", default="./downloads", help="Output directory")
    parser.add_argument("-q", "--quality", default="best", help="Video quality")
    parser.add_argument("-b", "--batch", action="store_true", help="Batch mode (URL file)")
    parser.add_argument("-a", "--audio-only", action="store_true", help="Download audio only")
    parser.add_argument("--json", action="store_true", help="Output JSON format")
    
    args = parser.parse_args()
    
    if args.batch:
        results = download_batch(args.url, args.output, args.quality)
    else:
        results = [download_video(args.url, args.output, args.quality, args.audio_only)]
    
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            if r.get("success"):
                print(f"✓ Downloaded: {r.get('video_path')}")
            else:
                print(f"✗ Failed: {r.get('error', 'Unknown error')}")
