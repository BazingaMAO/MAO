---
name: video-eval
description: |
  自动化视频评估工具，支持B站视频下载和计算机视觉分析。
  功能包括：物体检测、人脸识别、OCR文字识别、视频质量分析。
  输出专业的HTML评估报告。
  
  使用场景：
  1. 单个B站视频下载并分析 - "分析这个B站视频: https://bilibili.com/..."
  2. 批量视频评估 - "批量评估这些视频"
  3. 只下载不分析 - "下载这个视频"
  4. 指定分析选项 - "分析视频并启用OCR"
---

# 视频评估自动化工具

本Skill提供B站视频下载和CV分析的一站式解决方案。

## 功能特性

- **视频下载**: 使用yt-dlp下载B站视频，支持BV号和URL
- **物体检测**: 检测视频中的20类常见物体（人、车、动物等）
- **人脸识别**: 检测人脸数量、位置和大小比例
- **OCR识别**: 识别视频中的文字内容（需安装easyocr）
- **质量分析**: 评估视频清晰度、亮度、对比度
- **HTML报告**: 生成美观的可视化评估报告

## 快速开始

### 前置依赖

```bash
# 安装yt-dlp
pip install yt-dlp

# 安装OpenCV
pip install opencv-python numpy

# 可选：安装easyocr以启用OCR功能
pip install easyocr
```

### 下载预训练模型

```bash
cd scripts
python download_models.py
```

### 基本使用

```bash
# 单个视频评估
python scripts/evaluate.py "https://www.bilibili.com/video/BV1xx411c7mD"

# 启用OCR
python scripts/evaluate.py "URL" --ocr

# 批量评估
python scripts/evaluate.py --batch urls.txt
```

## 核心脚本

### 1. 完整评估流程 (scripts/evaluate.py)

主入口脚本，整合下载和分析。

```python
from scripts.evaluate import evaluate_video

result = evaluate_video(
    url="https://bilibili.com/video/BVxxx",
    output_dir="./output",
    enable_ocr=True,
    sample_interval=30  # 每30帧采样一次
)
```

### 2. 视频下载 (scripts/download_bilibili.py)

```python
from scripts.download_bilibili import download_video

result = download_video(
    url="https://bilibili.com/video/BVxxx",
    output_dir="./downloads",
    quality="best"
)
# result: {success, video_path, info, bvid}
```

### 3. CV分析 (scripts/analyze_video.py)

```python
from scripts.analyze_video import VideoAnalyzer, generate_html_report

analyzer = VideoAnalyzer("video.mp4", sample_interval=30)
result = analyzer.run_full_analysis(
    enable_object=True,
    enable_face=True,
    enable_ocr=False,
    enable_quality=True
)

# 生成HTML报告
generate_html_report(result, "report.html")
```

## 输出结构

```
output/
├── videos/           # 下载的视频文件
│   └── 视频标题.mp4
├── reports/          # 评估报告
│   ├── 视频标题_report.html
│   └── 视频标题_report.json
└── batch_summary.json  # 批量评估摘要（批量模式）
```

## 报告内容

HTML报告包含以下模块：

1. **视频基本信息** - 分辨率、帧率、时长、编码
2. **物体检测** - 检测到的物体类型和数量统计
3. **人脸检测** - 人脸数量、平均每帧人脸数、人脸大小占比
4. **OCR识别** - 识别到的文字帧数统计
5. **质量分析** - 清晰度、亮度、对比度评分（0-100）
6. **综合评估** - 整体评估结论

## 批量评估

创建urls.txt文件，每行一个URL：

```
# 评论以#开头
https://www.bilibili.com/video/BV1xx411c7mD
https://www.bilibili.com/video/BV2yy522e7mE
https://www.bilibili.com/video/BV3zz333c7mF
```

运行批量评估：

```bash
python scripts/evaluate.py --batch urls.txt
```

## 性能调优

### 采样间隔

通过`sample_interval`参数控制分析频率：

- `1`: 每帧都分析（最精确但最慢）
- `30`: 每秒分析一次（推荐，30fps视频）
- `60`: 每2秒分析一次（更快）

### OCR性能

OCR分析较慢，建议：
1. 只在需要时启用 `--ocr`
2. 增大采样间隔 `--interval 60`

## 故障排除

### yt-dlp未安装

```bash
pip install yt-dlp
```

### 模型下载失败

手动下载模型文件放到`scripts/models/`目录：
- MobileNetSSD_deploy.prototxt
- MobileNetSSD_deploy.caffemodel

### 视频无法下载

- 检查URL是否有效
- 检查网络连接
- B站视频可能有地区限制

## API参考

详细API文档参见：
- `scripts/download_bilibili.py` - 下载模块
- `scripts/analyze_video.py` - 分析模块

## 扩展开发

### 添加新的物体类别

编辑`analyze_video.py`中的`CLASSES`列表。

### 自定义报告模板

修改`generate_html_report()`函数中的HTML模板。

### 接入其他CV模型

在`VideoAnalyzer._init_models()`中添加模型加载代码。
