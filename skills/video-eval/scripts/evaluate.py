#!/usr/bin/env python3
"""
视频评估主入口
支持：下载B站视频 + CV分析 + 生成报告
"""
import os
import sys
import json
import argparse
import tempfile
from pathlib import Path

# 将scripts目录添加到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from download_bilibili import download_video
from analyze_video import VideoAnalyzer, generate_html_report


def evaluate_video(url: str, output_dir: str = "./output", 
                   download_only: bool = False,
                   enable_ocr: bool = False,
                   sample_interval: int = 30) -> dict:
    """
    完整的视频评估流程
    
    Args:
        url: B站视频URL
        output_dir: 输出目录
        download_only: 是否只下载不分析
        enable_ocr: 是否启用OCR
        sample_interval: 分析采样间隔（帧）
    
    Returns:
        包含下载路径和分析结果的字典
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    result = {
        "url": url,
        "success": False,
        "video_path": None,
        "report_path": None,
        "error": None
    }
    
    # Step 1: 下载视频
    print("=" * 50)
    print("Step 1: Downloading video...")
    print("=" * 50)
    
    download_result = download_video(url, str(output_path / "videos"))
    
    if not download_result.get("success"):
        result["error"] = f"Download failed: {download_result.get('error')}"
        print(result["error"])
        return result
    
    video_path = download_result.get("video_path")
    result["video_path"] = video_path
    print(f"✓ Video downloaded: {video_path}")
    
    if download_only:
        result["success"] = True
        return result
    
    # Step 2: CV分析
    print("\n" + "=" * 50)
    print("Step 2: Analyzing video...")
    print("=" * 50)
    
    try:
        analyzer = VideoAnalyzer(video_path, sample_interval)
        analysis_result = analyzer.run_full_analysis(
            enable_object=True,
            enable_face=True,
            enable_ocr=enable_ocr,
            enable_quality=True
        )
        
        # 合并视频信息
        if download_result.get("info"):
            analysis_result["video_info"]["bilibili_info"] = {
                "title": download_result["info"].get("title"),
                "uploader": download_result["info"].get("uploader"),
                "upload_date": download_result["info"].get("upload_date"),
                "view_count": download_result["info"].get("view_count"),
                "like_count": download_result["info"].get("like_count"),
                "bvid": download_result.get("bvid")
            }
        
        # Step 3: 生成报告
        print("\n" + "=" * 50)
        print("Step 3: Generating report...")
        print("=" * 50)
        
        report_path = output_path / "reports"
        report_path.mkdir(exist_ok=True)
        
        # 获取视频标题作为文件名
        title = download_result.get("info", {}).get("title", "unknown")
        safe_title = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in title)[:50]
        
        html_file = report_path / f"{safe_title}_report.html"
        json_file = report_path / f"{safe_title}_report.json"
        
        # 生成HTML报告
        generate_html_report(analysis_result, str(html_file))
        print(f"✓ HTML report: {html_file}")
        
        # 保存JSON数据
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_result, f, ensure_ascii=False, indent=2)
        print(f"✓ JSON data: {json_file}")
        
        result["report_path"] = str(html_file)
        result["json_path"] = str(json_file)
        result["analysis"] = analysis_result
        result["success"] = True
        
    except Exception as e:
        result["error"] = f"Analysis failed: {str(e)}"
        print(f"✗ {result['error']}")
        import traceback
        traceback.print_exc()
    
    return result


def evaluate_batch(urls_file: str, output_dir: str = "./output", **kwargs) -> list:
    """
    批量评估多个视频
    
    Args:
        urls_file: 包含URL列表的文件路径
        output_dir: 输出目录
        **kwargs: 传递给evaluate_video的其他参数
    
    Returns:
        每个视频的评估结果列表
    """
    with open(urls_file, 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    
    results = []
    for i, url in enumerate(urls, 1):
        print(f"\n{'='*60}")
        print(f"Processing [{i}/{len(urls)}]: {url}")
        print('='*60)
        
        result = evaluate_video(url, output_dir, **kwargs)
        results.append(result)
    
    # 生成批量报告摘要
    summary_path = Path(output_dir) / "batch_summary.json"
    summary = {
        "total": len(results),
        "success": sum(1 for r in results if r["success"]),
        "failed": sum(1 for r in results if not r["success"]),
        "results": results
    }
    
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    print(f"\n{'='*60}")
    print(f"Batch complete! Summary saved: {summary_path}")
    print(f"Total: {summary['total']}, Success: {summary['success']}, Failed: {summary['failed']}")
    print('='*60)
    
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Video Evaluation Tool - Download and analyze Bilibili videos",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # 单个视频评估
  python evaluate.py "https://www.bilibili.com/video/BV1xx411c7mD"
  
  # 只下载不分析
  python evaluate.py "https://www.bilibili.com/video/BV1xx411c7mD" --download-only
  
  # 批量评估
  python evaluate.py --batch urls.txt
  
  # 启用OCR（需要安装easyocr）
  python evaluate.py "URL" --ocr
        """
    )
    
    parser.add_argument("url", nargs="?", help="Bilibili video URL or batch file")
    parser.add_argument("-o", "--output", default="./output", help="Output directory")
    parser.add_argument("-b", "--batch", action="store_true", help="Batch mode (URL file)")
    parser.add_argument("-d", "--download-only", action="store_true", help="Download only, skip analysis")
    parser.add_argument("--ocr", action="store_true", help="Enable OCR text recognition")
    parser.add_argument("--interval", type=int, default=30, help="Analysis sampling interval (frames)")
    parser.add_argument("--json", action="store_true", help="Output JSON to stdout")
    
    args = parser.parse_args()
    
    if not args.url:
        parser.print_help()
        sys.exit(1)
    
    if args.batch:
        results = evaluate_batch(
            args.url,
            args.output,
            download_only=args.download_only,
            enable_ocr=args.ocr,
            sample_interval=args.interval
        )
        if args.json:
            print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        result = evaluate_video(
            args.url,
            args.output,
            download_only=args.download_only,
            enable_ocr=args.ocr,
            sample_interval=args.interval
        )
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            if result["success"]:
                print("\n✓ Evaluation complete!")
                print(f"  Video: {result['video_path']}")
                if result.get('report_path'):
                    print(f"  Report: {result['report_path']}")
            else:
                print(f"\n✗ Evaluation failed: {result.get('error')}")
                sys.exit(1)
