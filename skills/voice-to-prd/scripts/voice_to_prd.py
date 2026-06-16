#!/usr/bin/env python3
"""
Full pipeline: Voice -> Transcription -> PRD -> Feishu Document
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path


def run_transcription(audio_path: str, language: str = "zh") -> str:
    """Run transcription script."""
    script_dir = Path(__file__).parent
    transcribe_script = script_dir / "transcribe.py"
    
    result = subprocess.run(
        ["python3", str(transcribe_script), audio_path, "--language", language],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print(f"Transcription failed: {result.stderr}", file=sys.stderr)
        sys.exit(1)
    
    return result.stdout


def run_prd_generation(transcript: str, output_path: str = None) -> str:
    """Run PRD generation."""
    # For now, just format the transcript into PRD structure
    # In full implementation, this would call LLM API
    
    prd = f"""# 产品需求文档 (PRD)

> 由语音转录自动生成 | 生成时间: {get_timestamp()}

---

## 原始语音转录内容

{transcript}

---

## PRD 结构化内容

### （一）需求背景&目的

【请根据语音内容补充】
- 解决用户什么问题
- 达到什么目标（业务目标、数据目标、用户体验）

#### 需求意义
【待补充】XX需求为了XX解决了XX问题，提升了XX指标/体验

#### 衡量方法
【待补充】XX反馈/建议相较于XX发生了XX变化；XX数据相较于XX发生了XX变化

---

### （二）需求详情

#### 用户类需求

【一句话概述需求】

##### 1. 操作流图 or 流程图
【包括异常流程处理 - 待补充】

##### 2. 页面清单

| 页面 | 需求说明 | 备注 |
|------|---------|------|
| 【待补充】 | 【待补充】 | 【待补充】 |

##### 3. 功能清单

| 序号 | 功能模块 | 功能点 | 涉及端 | 需求说明 | 优先级 | 备注/待确认事项 |
|------|---------|--------|--------|----------|--------|----------------|
| 1 | 【待补充】 | 【待补充】 | C端/B端/数据 | 【待补充】 | 待确认 | 【待补充】 |
| 2 | 【待补充】 | 【待补充】 | C端/B端/数据 | 【待补充】 | 待确认 | 【待补充】 |

##### 4. 埋点
【待补充 - 如不涉及请写"这个需求没有埋点"】

---

## 下一步行动

1. ☐ 审核语音转录内容的准确性
2. ☐ 补充需求背景和目的
3. ☐ 完善用户流程和页面清单
4. ☐ 添加设计稿链接（Figma）
5. ☐ 确认埋点需求
6. ☐ 与研发团队评审

---

*此文档由 AI 自动生成，请人工审核并补充细节*
"""
    
    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(prd)
        print(f"PRD saved to: {output_path}")
    
    return prd


def get_timestamp():
    """Get current timestamp."""
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def main():
    parser = argparse.ArgumentParser(
        description="Convert voice message to PRD document"
    )
    parser.add_argument("audio_file", help="Path to audio file (.ogg from Feishu)")
    parser.add_argument("--language", "-l", default="zh", help="Language code (default: zh)")
    parser.add_argument("--output", "-o", help="Output PRD file path")
    parser.add_argument("--skip-transcription", action="store_true", 
                        help="Skip transcription (input is already text)")
    
    args = parser.parse_args()
    
    print("🎙️  Voice to PRD Pipeline", file=sys.stderr)
    print("=" * 50, file=sys.stderr)
    
    # Step 1: Transcription
    if args.skip_transcription:
        with open(args.audio_file, "r", encoding="utf-8") as f:
            transcript = f.read()
        print("📄 Using existing transcript", file=sys.stderr)
    else:
        print("📝 Transcribing audio...", file=sys.stderr)
        transcript = run_transcription(args.audio_file, args.language)
        print("✅ Transcription complete", file=sys.stderr)
    
    # Step 2: Generate PRD
    print("📋 Generating PRD...", file=sys.stderr)
    prd = run_prd_generation(transcript, args.output)
    
    if not args.output:
        print("\n" + "=" * 50, file=sys.stderr)
        print(prd)
    else:
        print(f"✅ PRD document created: {args.output}", file=sys.stderr)
    
    print("\n💡 Next steps:", file=sys.stderr)
    print("   1. Review the PRD content", file=sys.stderr)
    print("   2. Create Feishu document and paste content", file=sys.stderr)
    print("   3. Share with team for review", file=sys.stderr)


if __name__ == "__main__":
    main()
