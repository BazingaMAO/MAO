#!/usr/bin/env python3
"""
视频CV分析脚本
支持：物体检测、人脸识别、OCR文字识别、视频质量分析
"""
import os
import sys
import json
import argparse
import cv2
import numpy as np
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Dict, Any
import tempfile


@dataclass
class VideoInfo:
    """视频基本信息"""
    path: str
    width: int
    height: int
    fps: float
    total_frames: int
    duration: float  # seconds
    codec: str


@dataclass
class DetectionResult:
    """检测结果"""
    frame_idx: int
    timestamp: float
    detections: List[Dict[str, Any]]


@dataclass
class AnalysisReport:
    """分析报告"""
    video_info: Dict[str, Any]
    object_detection: List[Dict[str, Any]]
    face_detection: List[Dict[str, Any]]
    ocr_results: List[Dict[str, Any]]
    quality_metrics: Dict[str, Any]


class VideoAnalyzer:
    """视频分析器"""
    
    def __init__(self, video_path: str, sample_interval: int = 30):
        """
        Args:
            video_path: 视频文件路径
            sample_interval: 采样间隔（帧数），默认每30帧分析一次
        """
        self.video_path = video_path
        self.sample_interval = sample_interval
        self.cap = cv2.VideoCapture(video_path)
        
        if not self.cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")
        
        # 获取视频信息
        self.info = self._get_video_info()
        
        # 加载模型
        self._init_models()
    
    def _get_video_info(self) -> VideoInfo:
        """获取视频基本信息"""
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        codec = int(self.cap.get(cv2.CAP_PROP_FOURCC))
        codec_str = "".join([chr((codec >> 8 * i) & 0xFF) for i in range(4)])
        
        return VideoInfo(
            path=self.video_path,
            width=width,
            height=height,
            fps=fps,
            total_frames=total_frames,
            duration=duration,
            codec=codec_str
        )
    
    def _init_models(self):
        """初始化CV模型"""
        # 物体检测 - 使用YOLO或MobileNet SSD
        # 这里使用OpenCV DNN模块的预训练模型
        model_path = os.path.join(os.path.dirname(__file__), "models")
        os.makedirs(model_path, exist_ok=True)
        
        # 加载MobileNet SSD进行物体检测
        prototxt = os.path.join(model_path, "MobileNetSSD_deploy.prototxt")
        caffemodel = os.path.join(model_path, "MobileNetSSD_deploy.caffemodel")
        
        if os.path.exists(prototxt) and os.path.exists(caffemodel):
            self.object_detector = cv2.dnn.readNetFromCaffe(prototxt, caffemodel)
        else:
            self.object_detector = None
            print("Warning: Object detection model not found. Run download_models.py first.")
        
        # 人脸检测 - 使用Haar级联分类器
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        
        # 视频质量分析器
        self.prev_frame = None
        self.quality_scores = []
    
    def analyze_objects(self, frame: np.ndarray, confidence_threshold: float = 0.5) -> List[Dict[str, Any]]:
        """物体检测"""
        if self.object_detector is None:
            return []
        
        # MobileNet SSD的类别标签
        CLASSES = ["background", "aeroplane", "bicycle", "bird", "boat",
                   "bottle", "bus", "car", "cat", "chair", "cow", "diningtable",
                   "dog", "horse", "motorbike", "person", "pottedplant", "sheep",
                   "sofa", "train", "tvmonitor"]
        
        (h, w) = frame.shape[:2]
        blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)), 0.007843, (300, 300), 127.5)
        
        self.object_detector.setInput(blob)
        detections = self.object_detector.forward()
        
        results = []
        for i in range(detections.shape[2]):
            confidence = detections[0, 0, i, 2]
            if confidence > confidence_threshold:
                idx = int(detections[0, 0, i, 1])
                label = CLASSES[idx]
                
                box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                (startX, startY, endX, endY) = box.astype("int")
                
                results.append({
                    "label": label,
                    "confidence": float(confidence),
                    "bbox": [int(startX), int(startY), int(endX), int(endY)]
                })
        
        return results
    
    def analyze_faces(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """人脸检测"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )
        
        results = []
        for (x, y, w, h) in faces:
            # 计算人脸中心位置和面积比例
            face_area = w * h
            frame_area = frame.shape[0] * frame.shape[1]
            area_ratio = face_area / frame_area
            
            results.append({
                "bbox": [int(x), int(y), int(x+w), int(y+h)],
                "center": [int(x + w/2), int(y + h/2)],
                "area_ratio": float(area_ratio)
            })
        
        return results
    
    def analyze_ocr(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """
        OCR文字识别
        需要安装easyocr: pip install easyocr
        """
        try:
            import easyocr
            
            # 延迟初始化OCR reader（避免每次调用都加载模型）
            if not hasattr(self, '_ocr_reader'):
                self._ocr_reader = easyocr.Reader(['ch_sim', 'en'])
            
            results = self._ocr_reader.readtext(frame)
            
            return [
                {
                    "text": r[1],
                    "confidence": float(r[2]),
                    "bbox": [[int(p[0]), int(p[1])] for p in r[0]]
                }
                for r in results
            ]
        except ImportError:
            print("Warning: easyocr not installed. Run: pip install easyocr")
            return []
    
    def analyze_quality(self, frame: np.ndarray) -> Dict[str, Any]:
        """视频质量分析"""
        # 计算清晰度（拉普拉斯方差）
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # 计算运动模糊
        if self.prev_frame is not None:
            diff = cv2.absdiff(self.prev_frame, gray)
            motion_score = np.mean(diff)
        else:
            motion_score = 0
        
        self.prev_frame = gray.copy()
        
        # 计算亮度
        brightness = np.mean(gray)
        
        # 计算对比度
        contrast = np.std(gray)
        
        return {
            "sharpness": float(laplacian_var),
            "motion": float(motion_score),
            "brightness": float(brightness),
            "contrast": float(contrast)
        }
    
    def run_full_analysis(self, enable_object: bool = True, 
                         enable_face: bool = True,
                         enable_ocr: bool = False,
                         enable_quality: bool = True) -> Dict[str, Any]:
        """运行完整分析"""
        
        object_results = []
        face_results = []
        ocr_results = []
        quality_scores = []
        
        frame_idx = 0
        
        print(f"Analyzing video: {self.video_path}")
        print(f"Total frames: {self.info.total_frames}, Sampling every {self.sample_interval} frames")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # 按间隔采样
            if frame_idx % self.sample_interval == 0:
                timestamp = frame_idx / self.info.fps
                
                # 物体检测
                if enable_object and self.object_detector:
                    detections = self.analyze_objects(frame)
                    if detections:
                        object_results.append({
                            "frame_idx": frame_idx,
                            "timestamp": timestamp,
                            "detections": detections
                        })
                
                # 人脸检测
                if enable_face:
                    faces = self.analyze_faces(frame)
                    if faces:
                        face_results.append({
                            "frame_idx": frame_idx,
                            "timestamp": timestamp,
                            "face_count": len(faces),
                            "faces": faces
                        })
                
                # OCR
                if enable_ocr:
                    texts = self.analyze_ocr(frame)
                    if texts:
                        ocr_results.append({
                            "frame_idx": frame_idx,
                            "timestamp": timestamp,
                            "texts": texts
                        })
                
                # 质量分析
                if enable_quality:
                    quality = self.analyze_quality(frame)
                    quality["frame_idx"] = frame_idx
                    quality["timestamp"] = timestamp
                    quality_scores.append(quality)
                
                # 进度显示
                if frame_idx % (self.sample_interval * 10) == 0:
                    progress = (frame_idx / self.info.total_frames) * 100
                    print(f"Progress: {progress:.1f}%")
            
            frame_idx += 1
        
        self.cap.release()
        
        # 汇总质量指标
        quality_summary = {}
        if quality_scores:
            quality_summary = {
                "avg_sharpness": float(np.mean([q["sharpness"] for q in quality_scores])),
                "avg_brightness": float(np.mean([q["brightness"] for q in quality_scores])),
                "avg_contrast": float(np.mean([q["contrast"] for q in quality_scores])),
                "frames_analyzed": len(quality_scores)
            }
        
        # 统计物体检测
        object_summary = self._summarize_objects(object_results)
        
        # 统计人脸检测
        face_summary = self._summarize_faces(face_results)
        
        return {
            "video_info": asdict(self.info),
            "object_detection": {
                "summary": object_summary,
                "frames": object_results[:10]  # 只保留前10帧详细数据
            },
            "face_detection": {
                "summary": face_summary,
                "frames": face_results[:10]
            },
            "ocr_results": {
                "total_frames_with_text": len(ocr_results),
                "frames": ocr_results[:10]
            },
            "quality_metrics": {
                "summary": quality_summary,
                "frames": quality_scores[:10]
            }
        }
    
    def _summarize_objects(self, results: List[Dict]) -> Dict[str, Any]:
        """汇总物体检测结果"""
        all_labels = {}
        for frame_result in results:
            for det in frame_result.get("detections", []):
                label = det["label"]
                all_labels[label] = all_labels.get(label, 0) + 1
        
        return {
            "total_detections": sum(all_labels.values()),
            "unique_objects": len(all_labels),
            "object_counts": all_labels,
            "frames_with_objects": len(results)
        }
    
    def _summarize_faces(self, results: List[Dict]) -> Dict[str, Any]:
        """汇总人脸检测结果"""
        total_faces = sum(r.get("face_count", 0) for r in results)
        frames_with_faces = len(results)
        
        # 计算平均人脸大小
        all_area_ratios = []
        for frame_result in results:
            for face in frame_result.get("faces", []):
                all_area_ratios.append(face.get("area_ratio", 0))
        
        return {
            "total_faces_detected": total_faces,
            "frames_with_faces": frames_with_faces,
            "avg_faces_per_frame": total_faces / len(results) if results else 0,
            "avg_face_size_ratio": float(np.mean(all_area_ratios)) if all_area_ratios else 0
        }


def generate_html_report(analysis_result: Dict[str, Any], output_path: str):
    """生成HTML报告"""
    
    video_info = analysis_result.get("video_info", {})
    object_data = analysis_result.get("object_detection", {})
    face_data = analysis_result.get("face_detection", {})
    ocr_data = analysis_result.get("ocr_results", {})
    quality_data = analysis_result.get("quality_metrics", {})
    
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>视频分析评估报告</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', sans-serif;
            background: #f5f5f5;
            color: #333;
            line-height: 1.6;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .header h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        .header p {{ opacity: 0.9; }}
        .card {{
            background: white;
            border-radius: 12px;
            padding: 24px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }}
        .card h2 {{
            color: #667eea;
            font-size: 1.5em;
            margin-bottom: 16px;
            padding-bottom: 8px;
            border-bottom: 2px solid #f0f0f0;
        }}
        .metric-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
        }}
        .metric {{
            background: #f8f9fa;
            padding: 16px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }}
        .metric-label {{
            font-size: 0.875em;
            color: #666;
            margin-bottom: 4px;
        }}
        .metric-value {{
            font-size: 1.5em;
            font-weight: 600;
            color: #333;
        }}
        .tag {{
            display: inline-block;
            background: #e3e8ff;
            color: #667eea;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.875em;
            margin: 4px;
        }}
        .object-list {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 12px;
        }}
        .object-tag {{
            background: #e8f5e9;
            color: #2e7d32;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 0.9em;
        }}
        .object-tag .count {{
            background: #2e7d32;
            color: white;
            padding: 2px 8px;
            border-radius: 12px;
            margin-left: 6px;
            font-size: 0.8em;
        }}
        .quality-bar {{
            height: 8px;
            background: #e0e0e0;
            border-radius: 4px;
            overflow: hidden;
            margin-top: 8px;
        }}
        .quality-fill {{
            height: 100%;
            background: linear-gradient(90deg, #f44336, #ff9800, #4caf50);
            border-radius: 4px;
            transition: width 0.3s ease;
        }}
        .section {{
            margin-top: 16px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 12px;
        }}
        th, td {{
            text-align: left;
            padding: 12px;
            border-bottom: 1px solid #eee;
        }}
        th {{
            background: #f8f9fa;
            font-weight: 600;
            color: #666;
        }}
        .status-good {{ color: #4caf50; }}
        .status-warning {{ color: #ff9800; }}
        .status-bad {{ color: #f44336; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📹 视频分析评估报告</h1>
            <p>生成时间: {get_timestamp()}</p>
        </div>
        
        <div class="card">
            <h2>📊 视频基本信息</h2>
            <div class="metric-grid">
                <div class="metric">
                    <div class="metric-label">分辨率</div>
                    <div class="metric-value">{video_info.get('width', 'N/A')} × {video_info.get('height', 'N/A')}</div>
                </div>
                <div class="metric">
                    <div class="metric-label">帧率</div>
                    <div class="metric-value">{video_info.get('fps', 0):.2f} fps</div>
                </div>
                <div class="metric">
                    <div class="metric-label">总帧数</div>
                    <div class="metric-value">{video_info.get('total_frames', 'N/A'):,}</div>
                </div>
                <div class="metric">
                    <div class="metric-label">时长</div>
                    <div class="metric-value">{format_duration(video_info.get('duration', 0))}</div>
                </div>
                <div class="metric">
                    <div class="metric-label">编码格式</div>
                    <div class="metric-value">{video_info.get('codec', 'N/A')}</div>
                </div>
            </div>
        </div>
        
        <div class="card">
            <h2>🎯 物体检测</h2>
            <div class="section">
                {generate_object_section(object_data)}
            </div>
        </div>
        
        <div class="card">
            <h2>👤 人脸检测</h2>
            <div class="section">
                {generate_face_section(face_data)}
            </div>
        </div>
        
        <div class="card">
            <h2>🔤 OCR文字识别</h2>
            <div class="section">
                <div class="metric-grid">
                    <div class="metric">
                        <div class="metric-label">检测到文字帧数</div>
                        <div class="metric-value">{ocr_data.get('total_frames_with_text', 0)}</div>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="card">
            <h2>📈 视频质量分析</h2>
            <div class="section">
                {generate_quality_section(quality_data)}
            </div>
        </div>
        
        <div class="card">
            <h2>📝 综合评估</h2>
            <div class="section">
                {generate_overall_assessment(analysis_result)}
            </div>
        </div>
    </div>
</body>
</html>
"""
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    return output_path


def get_timestamp():
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def format_duration(seconds):
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes}:{secs:02d}"


def generate_object_section(object_data):
    summary = object_data.get("summary", {})
    object_counts = summary.get("object_counts", {})
    
    if not object_counts:
        return "<p>未检测到明显物体</p>"
    
    tags = ""
    for obj, count in sorted(object_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
        tags += f'<span class="object-tag">{obj}<span class="count">{count}</span></span>'
    
    return f"""
        <div class="metric-grid">
            <div class="metric">
                <div class="metric-label">检测到物体总数</div>
                <div class="metric-value">{summary.get('total_detections', 0)}</div>
            </div>
            <div class="metric">
                <div class="metric-label">不同物体种类</div>
                <div class="metric-value">{summary.get('unique_objects', 0)}</div>
            </div>
            <div class="metric">
                <div class="metric-label">有物体的帧数</div>
                <div class="metric-value">{summary.get('frames_with_objects', 0)}</div>
            </div>
        </div>
        <div class="object-list">
            {tags}
        </div>
    """


def generate_face_section(face_data):
    summary = face_data.get("summary", {})
    
    if summary.get('total_faces_detected', 0) == 0:
        return "<p>未检测到人脸</p>"
    
    return f"""
        <div class="metric-grid">
            <div class="metric">
                <div class="metric-label">检测到人脸总数</div>
                <div class="metric-value">{summary.get('total_faces_detected', 0)}</div>
            </div>
            <div class="metric">
                <div class="metric-label">有人脸的帧数</div>
                <div class="metric-value">{summary.get('frames_with_faces', 0)}</div>
            </div>
            <div class="metric">
                <div class="metric-label">平均每帧人脸数</div>
                <div class="metric-value">{summary.get('avg_faces_per_frame', 0):.2f}</div>
            </div>
            <div class="metric">
                <div class="metric-label">平均人脸占比</div>
                <div class="metric-value">{summary.get('avg_face_size_ratio', 0)*100:.1f}%</div>
            </div>
        </div>
    """


def generate_quality_section(quality_data):
    summary = quality_data.get("summary", {})
    
    # 清晰度评分
    sharpness = summary.get('avg_sharpness', 0)
    sharpness_score = min(100, sharpness / 5)  # 归一化到100
    
    # 亮度评分
    brightness = summary.get('avg_brightness', 0)
    brightness_score = 100 - abs(brightness - 128) / 128 * 100  # 理想亮度128
    
    # 对比度评分
    contrast = summary.get('avg_contrast', 0)
    contrast_score = min(100, contrast / 2)
    
    def get_quality_class(score):
        if score >= 80:
            return "status-good"
        elif score >= 60:
            return "status-warning"
        return "status-bad"
    
    return f"""
        <div class="metric-grid">
            <div class="metric">
                <div class="metric-label">清晰度评分</div>
                <div class="metric-value {get_quality_class(sharpness_score)}">{sharpness_score:.1f}/100</div>
                <div class="quality-bar">
                    <div class="quality-fill" style="width: {sharpness_score}%"></div>
                </div>
            </div>
            <div class="metric">
                <div class="metric-label">亮度评分</div>
                <div class="metric-value {get_quality_class(brightness_score)}">{brightness_score:.1f}/100</div>
                <div class="quality-bar">
                    <div class="quality-fill" style="width: {brightness_score}%"></div>
                </div>
            </div>
            <div class="metric">
                <div class="metric-label">对比度评分</div>
                <div class="metric-value {get_quality_class(contrast_score)}">{contrast_score:.1f}/100</div>
                <div class="quality-bar">
                    <div class="quality-fill" style="width: {contrast_score}%"></div>
                </div>
            </div>
            <div class="metric">
                <div class="metric-label">分析帧数</div>
                <div class="metric-value">{summary.get('frames_analyzed', 0)}</div>
            </div>
        </div>
    """


def generate_overall_assessment(analysis_result):
    quality = analysis_result.get('quality_metrics', {}).get('summary', {})
    face = analysis_result.get('face_detection', {}).get('summary', {})
    obj = analysis_result.get('object_detection', {}).get('summary', {})
    
    assessments = []
    
    # 质量评估
    sharpness = quality.get('avg_sharpness', 0)
    if sharpness > 500:
        assessments.append(("✓", "视频清晰度良好"))
    elif sharpness > 100:
        assessments.append(("△", "视频清晰度一般"))
    else:
        assessments.append(("✗", "视频清晰度较差，可能存在模糊"))
    
    # 人脸评估
    face_count = face.get('total_faces_detected', 0)
    if face_count > 0:
        assessments.append(("✓", f"检测到 {face_count} 个人脸"))
    
    # 物体评估
    obj_count = obj.get('unique_objects', 0)
    if obj_count > 0:
        assessments.append(("✓", f"检测到 {obj_count} 种不同物体"))
    
    html = "<ul style='list-style: none; padding: 0;'>"
    for icon, text in assessments:
        color = "#4caf50" if icon == "✓" else ("#ff9800" if icon == "△" else "#f44336")
        html += f"<li style='padding: 8px 0; font-size: 1.1em;'><span style='color: {color}; margin-right: 8px;'>{icon}</span>{text}</li>"
    html += "</ul>"
    
    return html


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Analyze video with CV")
    parser.add_argument("video", help="Video file path")
    parser.add_argument("-o", "--output", default="analysis_report.html", help="Output HTML report path")
    parser.add_argument("--interval", type=int, default=30, help="Frame sampling interval")
    parser.add_argument("--no-object", action="store_true", help="Disable object detection")
    parser.add_argument("--no-face", action="store_true", help="Disable face detection")
    parser.add_argument("--ocr", action="store_true", help="Enable OCR")
    parser.add_argument("--no-quality", action="store_true", help="Disable quality analysis")
    parser.add_argument("--json", action="store_true", help="Output JSON instead of HTML")
    
    args = parser.parse_args()
    
    # 初始化分析器
    analyzer = VideoAnalyzer(args.video, args.interval)
    
    # 运行分析
    result = analyzer.run_full_analysis(
        enable_object=not args.no_object,
        enable_face=not args.no_face,
        enable_ocr=args.ocr,
        enable_quality=not args.no_quality
    )
    
    # 输出结果
    if args.json:
        output_json = args.output.replace('.html', '.json')
        with open(output_json, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"JSON report saved: {output_json}")
    else:
        generate_html_report(result, args.output)
        print(f"HTML report saved: {args.output}")
