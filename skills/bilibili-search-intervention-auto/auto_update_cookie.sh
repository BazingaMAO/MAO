#!/bin/bash
# 自动更新 Cookie 主脚本
# 先尝试从 Chrome 提取，失败则提示手动更新

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COOKIE_FILE="$SCRIPT_DIR/cookie.json"

echo "🔄 B 站 Cookie 自动更新"
echo "========================"
echo ""

# 方法 1: 尝试从 Chrome 自动提取
if command -v python3 >/dev/null 2>&1; then
    echo "📱 尝试从 Chrome 自动提取 Cookie..."
    
    if python3 "$SCRIPT_DIR/extract_chrome_cookie.py" 2>/tmp/extract_error.log; then
        echo ""
        echo "✅ 自动提取成功！"
        
        # 验证新 cookie
        if "$SCRIPT_DIR/check_cookie.sh"; then
            exit 0
        else
            echo "⚠️ 提取成功但验证失败，尝试手动更新..."
        fi
    else
        echo "⚠️ 自动提取失败:"
        cat /tmp/extract_error.log | head -5
        echo ""
    fi
else
    echo "⚠️ 未安装 Python3，跳过自动提取"
fi

# 方法 2: 手动更新
echo ""
echo "📝 手动更新 Cookie"
echo "-------------------"
echo "请按以下步骤操作："
echo ""
echo "1. 在 Chrome 中打开 https://manager.bilibili.co"
echo "2. 按 F12 打开开发者工具 → Network 标签"
echo "3. 刷新页面，找到一个请求（如 feed/card）"
echo "4. 右键请求 → Copy → Copy as cURL (bash)"
echo ""
echo "粘贴复制的 curl 命令（按 Ctrl+D 结束）:"
echo ""

# 读取用户输入
INPUT=$(cat)

# 提取 cookie 部分
COOKIE_STR=""
if echo "$INPUT" | grep -q "\-b "; then
    COOKIE_STR=$(echo "$INPUT" | grep -oE "\-b '[^']+'" | head -1 | sed "s/-b '//;s/'$//")
elif echo "$INPUT" | grep -q "\--cookie "; then
    COOKIE_STR=$(echo "$INPUT" | grep -oE "\--cookie '[^']+'" | head -1 | sed "s/--cookie '//;s/'$//")
fi

if [ -z "$COOKIE_STR" ]; then
    echo "❌ 未找到 cookie"
    exit 1
fi

# 解析并保存 cookie
python3 << PYEOF
import json
import re

cookie_str = '''$COOKIE_STR'''
cookies = {}

for item in cookie_str.split(';'):
    item = item.strip()
    if '=' in item:
        key, value = item.split('=', 1)
        key = key.strip()
        value = value.strip()
        if key and value:
            cookies[key] = value

# 保存
with open('$COOKIE_FILE', 'w') as f:
    json.dump(cookies, f, indent=2, ensure_ascii=False)

print(f"✅ 已保存 {len(cookies)} 个 cookie")
PYEOF

echo ""
"$SCRIPT_DIR/check_cookie.sh"
