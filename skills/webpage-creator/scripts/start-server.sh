#!/bin/bash
# 启动本地 HTTP 服务器用于手机预览

PORT=${1:-8080}
DIR=${2:-.}

echo "启动 HTTP 服务器..."
echo "端口: $PORT"
echo "目录: $DIR"
echo ""

cd "$DIR" || exit 1

# 尝试不同的方式启动服务器
if command -v python3 &> /dev/null; then
    python3 -m http.server $PORT
elif command -v python &> /dev/null; then
    python -m http.server $PORT
elif command -v npx &> /dev/null; then
    npx serve -p $PORT
else
    echo "错误: 无法启动服务器。请安装 Python 或 Node.js"
    exit 1
fi
