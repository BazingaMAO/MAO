#!/bin/bash
# 每日健康报告 - 发送 Cookie 状态摘要

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COOKIE_FILE="$SCRIPT_DIR/cookie.json"
LOG_FILE="/tmp/bili_cookie_smart.log"

# 获取 Cookie 文件信息
if [ -f "$COOKIE_FILE" ]; then
    COOKIE_SIZE=$(stat -f%z "$COOKIE_FILE" 2>/dev/null || stat -c%s "$COOKIE_FILE" 2>/dev/null || echo "unknown")
    COOKIE_MOD=$(stat -f%Sm "$COOKIE_FILE" 2>/dev/null || stat -c%y "$COOKIE_FILE" 2>/dev/null || echo "unknown")
else
    COOKIE_SIZE="文件不存在"
    COOKIE_MOD="N/A"
fi

# 检查最近的日志
RECENT_LOG=$(tail -20 "$LOG_FILE" 2>/dev/null | grep -E "(有效|失效|成功|失败)" | tail -5)

# 构建消息
MSG="📊 B站 Cookie 每日健康报告

📁 文件状态:
   • 文件大小: $COOKIE_SIZE bytes
   • 最后更新: $COOKIE_MOD

📋 最近记录:
$RECENT_LOG

💡 提示:
   如需手动更新，运行:
   cd $SCRIPT_DIR && ./auto_update_cookie.sh"

# 发送消息
if command -v openclaw &>/dev/null; then
    echo "$MSG" | openclaw message send - 2>/dev/null || echo "$MSG"
else
    echo "$MSG"
fi
