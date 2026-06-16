#!/bin/bash
# 一键更新 B站 Cookie 并测试

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🔄 B站 Cookie 一键更新"
echo "======================="
echo ""
echo "步骤："
echo "1. 在 Chrome 中打开 https://manager.bilibili.co"
echo "2. 如果已登录，先退出再重新登录"
echo "3. 登录成功后，按回车继续..."
echo ""
read -p "按回车继续 (或 Ctrl+C 取消)..."

echo ""
echo "📱 正在从 Chrome 提取 Cookie..."
python3 "$SCRIPT_DIR/extract_chrome_cookie.py"

echo ""
echo "🔍 测试 Cookie 有效性..."
python3 << 'PYEOF'
import json
import requests
import urllib3
urllib3.disable_warnings()

with open('cookie.json', 'r') as f:
    cookies = json.load(f)

# 测试 API
test_url = 'https://manager.bilibili.co/x/admin/feed/card/navigation/list?pn=1&ps=5'
headers = {
    'referer': 'https://manager.bilibili.co/',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
}

try:
    resp = requests.get(test_url, headers=headers, cookies=cookies, timeout=10, verify=False)
    result = resp.json()
    
    if result.get('code') == 0:
        print("✅ Cookie 有效！可以开始自动创建导航卡了")
        exit(0)
    else:
        print(f"❌ Cookie 无效: {result.get('message')} (code: {result.get('code')})")
        print("请确认已在 Chrome 中登录并刷新页面")
        exit(1)
except Exception as e:
    print(f"❌ 测试失败: {e}")
    exit(1)
PYEOF

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 Cookie 更新成功！"
    echo ""
    echo "现在可以运行:"
    echo "  cd materials && python3 auto_create_navigation.py"
else
    echo ""
    echo "⚠️ Cookie 更新失败，请重试"
fi
