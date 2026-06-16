#!/bin/bash
# Cookie 更新脚本 - 从浏览器复制的 curl 命令中提取 cookie

COOKIE_FILE="$HOME/.openclaw/workspace/skills/bilibili-search-intervention-auto/cookie.json"

echo "请将浏览器的 curl 命令粘贴到这里 (以 -b 或 --cookie 开头的 cookie 字符串)，然后按 Ctrl+D："
echo ""

# 读取用户输入
INPUT=$(cat)

# 提取 cookie 字符串
COOKIE_STR=""
if echo "$INPUT" | grep -q "\-b "; then
    COOKIE_STR=$(echo "$INPUT" | grep -oE "\-b '[^']+'" | sed "s/-b '//;s/'$//")
elif echo "$INPUT" | grep -q "\--cookie "; then
    COOKIE_STR=$(echo "$INPUT" | grep -oE "\--cookie '[^']+'" | sed "s/--cookie '//;s/'$//")
fi

if [ -z "$COOKIE_STR" ]; then
    echo "❌ 未找到 cookie，请确保复制了包含 -b 或 --cookie 的 curl 命令"
    exit 1
fi

# 解析并格式化 cookie
echo "$COOKIE_STR" | tr ';' '\n' | while read -r line; do
    line=$(echo "$line" | sed 's/^ *//;s/ *$//')
    if [ -n "$line" ]; then
        key=$(echo "$line" | cut -d'=' -f1)
        value=$(echo "$line" | cut -d'=' -f2-)
        echo "  \"$key\": \"$value\""
    fi
done | jq -s 'add' > "$COOKIE_FILE"

echo ""
echo "✅ Cookie 已更新到: $COOKIE_FILE"
echo ""

# 验证
~/.openclaw/workspace/skills/bilibili-search-intervention-auto/check_cookie.sh
