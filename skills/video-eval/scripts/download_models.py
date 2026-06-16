#!/usr/bin/env python3
"""
下载CV分析所需的预训练模型
"""
import os
import urllib.request
from pathlib import Path


MODELS = {
    "MobileNetSSD_deploy.prototxt": {
        "url": "https://raw.githubusercontent.com/chuanqi305/MobileNet-SSD/master/MobileNetSSD_deploy.prototxt",
        "size": "30KB"
    },
    "MobileNetSSD_deploy.caffemodel": {
        "url": "https://drive.google.com/uc?export=download&id=0B3gersZ2cHIxRm5PMWRoTkdHdHc",
        "size": "23MB",
        "alt_url": "https://github.com/chuanqi305/MobileNet-SSD/raw/master/MobileNetSSD_deploy.caffemodel"
    }
}


def download_file(url: str, dest_path: str, desc: str = ""):
    """下载文件并显示进度"""
    print(f"Downloading {desc or os.path.basename(dest_path)}...")
    
    def progress_hook(count, block_size, total_size):
        percent = min(int(count * block_size * 100 / total_size), 100)
        print(f"\rProgress: {percent}%", end="", flush=True)
    
    try:
        urllib.request.urlretrieve(url, dest_path, reporthook=progress_hook)
        print("\nDone!")
        return True
    except Exception as e:
        print(f"\nError: {e}")
        return False


def main():
    # 模型保存目录
    script_dir = Path(__file__).parent
    models_dir = script_dir / "models"
    models_dir.mkdir(exist_ok=True)
    
    print(f"Models will be saved to: {models_dir}")
    print("-" * 50)
    
    for filename, info in MODELS.items():
        dest_path = models_dir / filename
        
        if dest_path.exists():
            print(f"✓ {filename} already exists")
            continue
        
        url = info.get("url")
        if not download_file(url, str(dest_path), filename):
            # 尝试备用URL
            alt_url = info.get("alt_url")
            if alt_url:
                print(f"Trying alternative URL...")
                download_file(alt_url, str(dest_path), filename)
    
    print("-" * 50)
    print("Model download complete!")
    
    # 检查easyocr
    print("\nChecking OCR dependencies...")
    try:
        import easyocr
        print("✓ easyocr is installed")
    except ImportError:
        print("✗ easyocr is not installed")
        print("  To enable OCR, run: pip install easyocr")


if __name__ == "__main__":
    main()
