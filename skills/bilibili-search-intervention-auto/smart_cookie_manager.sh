#!/bin/bash
# 智能 Cookie 管理脚本 - 检测失效并自动刷新

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COOKIE_FILE="$SCRIPT_DIR/cookie.json"
LOG_FILE="/tmp/bili_cookie_smart.log"
ALERT_FILE="/tmp/bili_cookie_alert.sent"

echo "=========================================="
echo "🤖 B站 Cookie 智能管理系统"
echo "=========================================="
echo ""

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

# 测试 API 调用
test_api() {
    local url="$1"
    local name="$2"
    
    # 从 JSON 构建 cookie 字符串
    local cookie_str=""
    if [ -f "$COOKIE_FILE" ]; then
        cookie_str=$(python3 -c "import json; c=json.load(open('$COOKIE_FILE')); print('; '.join([f'{k}={v}' for k,v in c.items()]))" 2>/dev/null || echo "")
    fi
    
    if [ -z "$cookie_str" ]; then
        echo "no_cookie"
        return
    fi
    
    local response=$(curl -s 'https://manager.bilibili.co/x/admin/feed/card/navigation/list?pn=1&ps=5' \
        -H 'accept: application/json, text/plain, */*' \
        -H "cookie: $cookie_str" \
        -H 'referer: https://manager.bilibili.co/' \
        -H 'user-agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36' \
        2>/dev/null)
    
    local code=$(echo "$response" | python3 -c "import json,sys; print(json.load(sys.stdin).get('code','error'))" 2>/dev/null || echo "error")
    
    echo "$code"
}

# 从 Chrome 刷新 Cookie
refresh_from_chrome() {
    log "🔄 尝试从 Chrome 刷新 Cookie..."
    
    if ! command -v python3 >/dev/null 2>&1; then
        log "❌ 未安装 Python3"
        return 1
    fi
    
    if python3 "$SCRIPT_DIR/extract_chrome_cookie.py" >/tmp/refresh.log 2>&1; then
        log "✅ Chrome Cookie 提取成功"
        return 0
    else
        log "❌ Chrome Cookie 提取失败"
        cat /tmp/refresh.log | tail -5 >> "$LOG_FILE"
        return 1
    fi
}

# 发送通知
send_alert() {
    local msg="$1"
    
    # 避免重复发送（1小时内只发一次）
    if [ -f "$ALERT_FILE" ]; then
        local last_alert=$(stat -f%m "$ALERT_FILE" 2>/dev/null || stat -c%Y "$ALERT_FILE" 2>/dev/null || echo 0)
        local now=$(date +%s)
        local diff=$((now - last_alert))
        if [ $diff -lt 3600 ]; then
            return  # 1小时内已发送过
        fi
    fi
    
    # 使用 openclaw 发送消息
    if command -v openclaw &>/dev/null; then
        openclaw message send "$msg" 2>/dev/null || true
    fi
    
    touch "$ALERT_FILE"
}

# 主流程
main() {
    log "🔍 开始检查 Cookie 状态..."
    
    # 测试当前 Cookie
    local code=$(test_api)
    log "当前 Cookie 状态: code=$code"
    
    if [ "$code" = "0" ]; then
        log "✅ Cookie 有效，无需操作"
        rm -f "$ALERT_FILE"  # 清除警报标记
        exit 0
    fi
    
    # Cookie 失效，尝试刷新
    log "⚠️ Cookie 失效 (code=$code)，尝试自动刷新..."
    
    if refresh_from_chrome; then
        # 再次测试
        local new_code=$(test_api)
        log "刷新后测试: code=$new_code"
        
        if [ "$new_code" = "0" ]; then
            log "✅ Cookie 刷新成功且有效"
            rm -f "$ALERT_FILE"
            
            # 记录成功刷新时间
            echo "$(date '+%Y-%m-%d %H:%M:%S')" > "$SCRIPT_DIR/.last_refresh"
            
            exit 0
        else
            log "⚠️ Chrome Cookie 也无效，需要人工介入"
            send_alert "🚨 B站管理后台 Cookie 已失效\n\n请手动登录后重新提取：\ncd $SCRIPT_DIR && ./auto_update_cookie.sh"
            exit 1
        fi
    else
        log "❌ 自动刷新失败，需要人工介入"
        send_alert "🚨 B站 Cookie 自动刷新失败\n\nChrome 中未找到有效登录状态\n\n请手动登录：\nhttps://manager.bilibili.co"
        exit 1
    fi
}

main
