#!/bin/bash
# B站搜索干预自动投放系统 - 定时任务管理
# 管理 Cookie 检查和自动更新任务

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_NAME="bilibili-search-intervention-auto"
CRON_COMMENT="# ${SKILL_NAME}"

# 任务定义
CHECK_COOKIE_TASK="0 9,18 * * * ${SCRIPT_DIR}/check_cookie.sh >> /tmp/bili_cookie_check.log 2>&1 ${CRON_COMMENT}"

show_help() {
    cat << EOF
B站搜索干预自动投放系统 - 定时任务管理

用法: $0 [命令]

命令:
    install     安装定时任务（每天9点和18点检查Cookie）
    uninstall   卸载定时任务
    status      查看当前定时任务状态
    run-now     立即运行一次检查
    logs        查看最近检查日志
    help        显示帮助

EOF
}

install_cron() {
    echo "🔧 安装定时任务..."
    
    # 检查现有任务
    if crontab -l 2>/dev/null | grep -q "${SKILL_NAME}"; then
        echo "⚠️  定时任务已存在，先卸载再重新安装"
        uninstall_cron
    fi
    
    # 添加新任务
    (crontab -l 2>/dev/null || echo "") | grep -v "${SKILL_NAME}" > /tmp/crontab.tmp
    echo "${CHECK_COOKIE_TASK}" >> /tmp/crontab.tmp
    
    if crontab /tmp/crontab.tmp 2>&1; then
        rm /tmp/crontab.tmp
        echo "✅ 定时任务安装成功！"
        echo ""
        echo "📅 任务安排："
        echo "   每天 09:00 检查 Cookie"
        echo "   每天 18:00 检查 Cookie"
        echo ""
        echo "📝 查看日志：$0 logs"
    else
        echo "❌ 安装失败，请检查 crontab 权限"
        rm /tmp/crontab.tmp
        exit 1
    fi
}

uninstall_cron() {
    echo "🗑️  卸载定时任务..."
    
    (crontab -l 2>/dev/null || echo "") | grep -v "${SKILL_NAME}" > /tmp/crontab.tmp
    crontab /tmp/crontab.tmp 2>&1 || true
    rm -f /tmp/crontab.tmp
    
    echo "✅ 定时任务已卸载"
}

show_status() {
    echo "📊 定时任务状态"
    echo "================"
    echo ""
    
    if crontab -l 2>/dev/null | grep -q "${SKILL_NAME}"; then
        echo "✅ 定时任务: 已安装"
        echo ""
        echo "任务详情:"
        crontab -l | grep "${SKILL_NAME}" | sed 's/^/  /'
    else
        echo "❌ 定时任务: 未安装"
        echo ""
        echo "运行以下命令安装："
        echo "  $0 install"
    fi
    
    echo ""
    echo "📁 相关文件:"
    echo "  Cookie 文件: ${SCRIPT_DIR}/cookie.json"
    echo "  检查脚本:   ${SCRIPT_DIR}/check_cookie.sh"
    echo "  更新脚本:   ${SCRIPT_DIR}/auto_update_cookie.sh"
    echo "  日志文件:   /tmp/bili_cookie_check.log"
    
    echo ""
    echo "🔐 Cookie 状态:"
    if [ -f "${SCRIPT_DIR}/cookie.json" ]; then
        echo "  文件存在: 是"
        echo "  修改时间: $(stat -f "%Sm" -t "%Y-%m-%d %H:%M:%S" "${SCRIPT_DIR}/cookie.json" 2>/dev/null || stat -c "%y" "${SCRIPT_DIR}/cookie.json" 2>/dev/null || echo "未知")"
        
        # 简单验证
        if "${SCRIPT_DIR}/check_cookie.sh" >/dev/null 2>&1; then
            echo "  有效性:   ✅ 有效"
        else
            echo "  有效性:   ❌ 无效或过期"
        fi
    else
        echo "  文件存在: 否"
    fi
}

run_now() {
    echo "🚀 立即运行 Cookie 检查..."
    echo ""
    "${SCRIPT_DIR}/check_cookie.sh"
}

show_logs() {
    echo "📋 最近检查日志"
    echo "==============="
    echo ""
    
    if [ -f /tmp/bili_cookie_check.log ]; then
        tail -n 20 /tmp/bili_cookie_check.log
    else
        echo "暂无日志"
    fi
}

# 主逻辑
case "${1:-help}" in
    install)
        install_cron
        ;;
    uninstall)
        uninstall_cron
        ;;
    status)
        show_status
        ;;
    run-now)
        run_now
        ;;
    logs)
        show_logs
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo "❌ 未知命令: $1"
        echo ""
        show_help
        exit 1
        ;;
esac
