#!/bin/bash
# Cookie 检查脚本 - 过期时自动尝试更新

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COOKIE_FILE="$SCRIPT_DIR/cookie.json"
LOG_FILE="/tmp/bili_cookie_check.log"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

# 从 JSON 提取 cookie 字符串
COOKIE_STR=""
while IFS= read -r line; do
    if [[ "$line" =~ \"([^\"]+)\":\ *\"([^\"]+)\" ]]; then
        key="${BASH_REMATCH[1]}"
        value="${BASH_REMATCH[2]}"
        if [ -n "$COOKIE_STR" ]; then
            COOKIE_STR="${COOKIE_STR}; ${key}=${value}"
        else
            COOKIE_STR="${key}=${value}"
        fi
    fi
done < "$COOKIE_FILE"

# 测试请求
log "🔍 检查 Cookie 有效性..."

RESPONSE=$(curl -s -w "\n%{http_code}" 'https://manager.bilibili.co/x/admin/feed/card/alienation/add' \
  -H 'accept: application/json, text/plain, */*' \
  -H 'content-type: application/json' \
  -b "$COOKIE_STR" \
  -H 'origin: https://manager.bilibili.co' \
  -H 'referer: https://manager.bilibili.co/ai/traffic/rk1-alienation' \
  -H 'user-agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36' \
  --data-raw '{"id":0,"title":"test","type":"alienation"}' 2>/dev/null)

HTTP_CODE=$(echo "$RESPONSE" | tail -n1)

if [ "$HTTP_CODE" == "200" ]; then
    log "✅ Cookie 有效"
    exit 0
else
    log "❌ Cookie 已过期 (HTTP $HTTP_CODE)，尝试自动更新..."
    
    # 尝试自动更新
    if "$SCRIPT_DIR/auto_update_cookie.sh" << 'EOF'
EOF
    then
        log "✅ 自动更新成功"
        exit 0
    else
        log "❌ 自动更新失败，需要手动介入"
        log "请运行: $SCRIPT_DIR/auto_update_cookie.sh"
        
        # 发送通知（如果配置了 openclaw）
        if command -v openclaw &> /dev/null; then
            openclaw message send "B站 Cookie 过期且自动更新失败，请手动更新" 2>/dev/null || true
        fi
        
        exit 1
    fi
fi
