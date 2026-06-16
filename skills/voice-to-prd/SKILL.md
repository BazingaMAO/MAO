---
name: voice-to-prd
description: Convert voice/audio messages to structured Product Requirement Documents (PRD) in Feishu/Lark docs. Use when: (1) User sends voice messages describing product requirements, (2) Need to transcribe audio to text and format as PRD, (3) Creating PRD documents from verbal product descriptions, (4) Working with Feishu/Lark voice messages to generate requirement documents. Supports Feishu audio files (.ogg) and generates PRD in Feishu document format with standard template including background, objectives, user flow, page specs, and tracking requirements.
---

# Voice to PRD

Convert voice/audio messages into structured Product Requirement Documents (PRD) in Feishu/Lark format.

## Overview

This skill processes voice messages (primarily from Feishu/Lark), transcribes them to text using Whisper, and generates a well-structured PRD document following a standard template.

## Workflow

1. **Receive Audio**: Accept voice message file (Feishu .ogg format)
2. **Transcribe**: Use Whisper to convert speech to text
3. **Analyze**: Extract product requirements from transcribed text
4. **Generate PRD**: Create structured PRD in Feishu document format
5. **Create Feishu Doc**: Use Feishu API to create the document and get URL
6. **Archive Locally**: Automatically save a copy to local archive and update index
7. **Output**: Return Feishu document URL and confirm archive saved

## Quick Start

### Prerequisites

- OpenAI API key for Whisper (or local Whisper installation)
- Feishu integration configured in OpenClaw

### Usage

When user sends a voice message describing product requirements:

1. Save the audio file locally
2. Run transcription script:
   ```bash
   python3 scripts/transcribe.py <audio_file_path>
   ```
3. Review transcribed text
4. Generate PRD using the template
5. Create Feishu document with the PRD content

## Scripts

### transcribe.py

Transcribes audio files to text using OpenAI Whisper API.

Usage:
```bash
python3 scripts/transcribe.py /path/to/audio.ogg
```

Output: Transcribed text printed to stdout

Requirements:
- `OPENAI_API_KEY` environment variable set
- Python 3.8+
- Dependencies: openai, pydub (for format conversion if needed)

### generate_prd.py

Generates PRD document from transcribed text.

Usage:
```bash
python3 scripts/generate_prd.py --input transcript.txt --output prd.md
```

Features:
- Extracts key requirements from text
- Structures content according to PRD template
- Outputs markdown formatted PRD

## PRD Template Structure

See [references/prd-template.md](references/prd-template.md) for the full template.

Key sections:
1. Visual Design (Figma links)
2. Background & Objectives
3. Requirement Details
   - User flow diagrams
   - Page specifications
   - Edge cases
4. Tracking/Analytics

## Feishu Document Creation

After generating PRD markdown:

1. Use Feishu API to create document:
   ```bash
   # Document will be created in user's Feishu drive
   # Share URL will be returned
   ```

2. Or output markdown for manual copy-paste to Feishu

## Configuration

Set in environment or OpenClaw config:

```bash
export OPENAI_API_KEY="sk-..."
export FEISHU_APP_ID="cli_..."
export FEISHU_APP_SECRET="..."
```

## Notes

- Feishu voice messages are in .ogg (Opus) format
- Whisper handles multiple languages; specify if known
- For long voice messages, transcription may take 10-30 seconds
- Review and edit generated PRD for accuracy before finalizing

## Archive

Every generated PRD is automatically archived locally.

### Archive Location

```
skills/voice-to-prd/archive/
├── index.md          # Master index of all archived PRDs
├── 2026-04-28-xxx.md # Individual PRD copies (YYYY-MM-DD-title.md)
└── 2026-04-29-yyy.md
```

### Archive Rules

1. **Auto-trigger**: After successfully creating a Feishu document, save a markdown copy
2. **File naming**: `YYYY-MM-DD-{short-title}.md`
3. **Index updates**: Append entry to `archive/index.md` with date, title, Feishu URL, source, and notes
4. **Content completeness**: Archive copy contains the full PRD markdown content

### Archive Format (index.md)

```markdown
| Date | Title | Feishu URL | Source | Notes |
|------|-------|-----------|--------|-------|
| 2026-04-28 | 【鸿蒙】xxx | https://feishu.cn/docx/... | Text | First archive |
```
