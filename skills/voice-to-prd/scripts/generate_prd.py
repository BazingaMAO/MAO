#!/usr/bin/env python3
"""
Generate PRD document from transcribed text.
Uses LLM to structure requirements into PRD format.
"""

import os
import sys
import argparse
from pathlib import Path


def generate_prd(transcript: str, template_path: str = None) -> str:
    """
    Generate PRD from transcribed text.
    This is a placeholder - actual implementation would use LLM API.
    
    Args:
        transcript: Transcribed text from voice
        template_path: Optional path to PRD template
    
    Returns:
        Formatted PRD markdown
    """
    # Read template if provided
    if template_path and Path(template_path).exists():
        with open(template_path, "r", encoding="utf-8") as f:
            template = f.read()
    else:
        template = get_default_template()
    
    # For now, return a structured placeholder
    # In real implementation, this would call LLM to extract and format requirements
    prd = f"""# 产品需求文档 (PRD)

> 由语音转录自动生成

---

## 原始语音内容

{transcript}

---

## PRD 结构

请根据以下内容整理成标准 PRD 格式：

### （一）需求背景&目的
【待补充】解决用户什么问题，达到什么目标

### （二）需求详情

#### 1. 操作流图 or 流程图
【待补充】

#### 2. 页面清单
| 页面 | 需求说明 | 备注 |
|------|---------|------|
| 【待补充】 | 【待补充】 | 【待补充】 |

#### 3. 功能清单
| 序号 | 功能模块 | 功能点 | 涉及端 | 需求说明 | 优先级 | 备注/待确认事项 |
|------|---------|--------|--------|----------|--------|----------------|
| 1 | 【待补充】 | 【待补充】 | C端/B端/数据 | 【待补充】 | 待确认 | 【待补充】 |
| 2 | 【待补充】 | 【待补充】 | C端/B端/数据 | 【待补充】 | 待确认 | 【待补充】 |

#### 4. 埋点
【待补充】

---

*注：此文档由 AI 从语音自动生成，请人工审核并补充细节*
"""
    
    return prd


def get_default_template() -> str:
    """Return default PRD template."""
    return """# PRD Template

## 视觉稿（figma）链接：
*如视觉稿是文件，上传附件即可*

## （一）需求背景&目的
【必填】解决用户什么问题，达到什么目标

### 需求意义
XX需求为了XX解决了XX问题，提升了XX指标/体验

### 衡量方法
XX反馈/建议相较于XX发生了XX变化；XX数据相较于XX发生了XX变化

## （二）需求详情

### 用户类需求
【一句话概述需求】

#### 1. 操作流图 or 流程图
【包括异常流程处理】

#### 2. 页面清单

**新页面需求：**

| 页面效果图or原型图 | 需求说明 | 备注 |
|-------------------|---------|------|
| xxx页面1 | 包含但不限于功能说明、交互说明、元素说明 | 边缘case、异常处理 |

**已有页面更改：**

| 原页面效果图or原型图 | 新页面效果图or原型图 | 需求说明 | 备注 |
|---------------------|---------------------|---------|------|
| xxx页面1 | 【新设计图】 | 包含但不限于优化功能说明、交互说明、元素说明 | 边缘case、异常处理 |

#### 3. 功能清单

| 序号 | 功能模块 | 功能点 | 涉及端 | 需求说明 | 优先级 | 备注/待确认事项 |
|------|---------|--------|--------|----------|--------|----------------|
| 1 | xx模块 | xx功能 | C端/B端/数据 | 功能说明 | 待确认 | 待确认事项 |
| 2 | xx模块 | xx功能 | C端/B端/数据 | 功能说明 | 待确认 | 待确认事项 |

#### 4. 埋点
【数据追踪需求】
"""


def main():
    parser = argparse.ArgumentParser(description="Generate PRD from transcript")
    parser.add_argument("--input", "-i", required=True, help="Input transcript file")
    parser.add_argument("--output", "-o", help="Output PRD file (default: stdout)")
    parser.add_argument("--template", "-t", help="PRD template file")
    
    args = parser.parse_args()
    
    # Read transcript
    with open(args.input, "r", encoding="utf-8") as f:
        transcript = f.read()
    
    # Generate PRD
    prd = generate_prd(transcript, args.template)
    
    # Output
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(prd)
        print(f"PRD saved to: {args.output}")
    else:
        print(prd)


if __name__ == "__main__":
    main()
