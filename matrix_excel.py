# -*- coding: utf-8 -*-
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

wb = Workbook()
ws = wb.active
ws.title = "2026笑晚搜索干预配置"

# 样式
header_fill = PatternFill(start_color="00A1D6", end_color="00A1D6", fill_type="solid")
header_font = Font(color="FFFFFF", bold=True, size=11)
phase_fill = PatternFill(start_color="E3F2FD", end_color="E3F2FD", fill_type="solid")
phase_font = Font(bold=True, size=11, color="00A1D6")
border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))

# 列宽
ws.column_dimensions['A'].width = 15  # 词包类型
ws.column_dimensions['B'].width = 80  # 词包query
ws.column_dimensions['C'].width = 25  # 预热期
ws.column_dimensions['D'].width = 25  # 直播期
ws.column_dimensions['E'].width = 25  # 点播期

# 表头
ws.append(["词包类型", "词包query", "预热期", "直播期", "点播期"])
for cell in ws[1]:
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = border

row = 2

def add_row(query_type, query_content, preheat, live, vod):
    global row
    ws.cell(row=row, column=1, value=query_type)
    ws.cell(row=row, column=2, value=query_content)
    ws.cell(row=row, column=3, value=preheat)
    ws.cell(row=row, column=4, value=live)
    ws.cell(row=row, column=5, value=vod)
    for c in range(1, 6):
        ws.cell(row=row, column=c).border = border
        ws.cell(row=row, column=c).alignment = Alignment(vertical='top', wrap_text=True)
    row += 1

# 项目词
project_query = "会;bilibili联欢晚会;2026b站联欢会;b站联欢会;哔哩哔哩联欢会;bilibili联欢会;2026b站联欢会;2026哔哩哔哩联欢会;2026bilibili联欢会;2026年b站联欢会;2026年哔哩哔哩联欢会;2026年bilibili联欢会;b站联欢会2026;哔哩哔哩联欢会2026;bilibili联欢会2026;b站联欢会2026年;哔哩哔哩联欢会2026年;bilibili联欢会2026年;大年初一联欢会;2026大年初一联欢会;大年初一联欢会2026;2026年大年初一联欢会;大年初一联欢会2026年;年初一联欢会;2026年初一联欢会;年初一联欢会2026;2026大年初一联欢会;年初一联欢会2026年;b站大年初一联欢会;哔哩哔哩大年初一联欢会;bilibili站大年初一联欢会;2026b站大年初一联欢会;2026哔哩哔哩大年初一联欢会;2026bilibili大年初一联欢会;2026年b站大年初一联欢会;2026年哔哩哔哩大年初一联欢会;2026年bilibili大年初一联欢会;b站大年初一联欢会2026;哔哩哔哩大年初一联欢会2026;bilibili站大年初一联欢会2026;b站大年初一联欢会2026年;哔哩哔哩大年初一联欢会2026年;bilibili站大年初一联欢会2026年"

add_row(
    "项目词",
    project_query,
    "APP:1位-氛围图(183048);①导航卡;②inline-ogv;③up主卡;④播单\\nWeb:1位-特殊小卡;PGC(137216);up主卡\\n鸿蒙:1位-特殊小卡(162560);2位-视频卡;3位-UP主卡",
    "APP:1位-氛围图(183050);①导航卡;②直播inline;③up主卡\\nWeb:1位-特殊小卡(42413);PGC(137216);up主卡\\n鸿蒙:1位-直播小卡(163916);2位-UP主卡",
    "APP:1位-氛围图(183051);①导航卡;②inline-ogv;③合集卡;④up主卡(折叠)\\nWeb:1位-PGC;up主卡\\n鸿蒙:1位-PGC"
)

# 晚会相关
party_query = "b站联欢晚会;哔哩哔哩联欢晚会;2026b站联欢晚会;2026哔哩哔哩联欢晚会;2026bilibili联欢晚会;2026年b站联欢晚会;2026年哔哩哔哩联欢晚会;2026年bilibili联欢晚会;b站联欢晚会2026;哔哩哔哩联欢晚会2026;bilibili联欢晚会2026;b站联欢晚会2026年;哔哩哔哩联欢晚会2026年;bilibili联欢晚会2026年;大年初一联欢晚会;2026大年初一联欢晚会;大年初一联欢晚会2026;2026年大年初一联欢晚会;大年初一联欢晚会2026年;年初一联欢晚会;2026年初一联欢晚会;年初一联欢晚会2026;2026大年初一联欢晚会;年初一联欢晚会2026年;b站大年初一联欢晚会;哔哩哔哩大年初一联欢晚会;bilibili站大年初一联欢晚会;2026b站大年初一联欢晚会;2026哔哩哔哩大年初一联欢晚会;2026bilibili大年初一联欢晚会;2026年b站大年初一联欢晚会;2026年哔哩哔哩大年初一联欢晚会;2026年bilibili大年初一联欢晚会;b站大年初一联欢晚会2026;哔哩哔哩大年初一联欢晚会2026;bilibili站大年初一联欢晚会2026;b站大年初一联欢晚会2026年;哔哩哔哩大年初一联欢晚会2026年;bilibili站大年初一联欢晚会2026年"

add_row(
    "晚会相关",
    party_query,
    "直播后T+7配置",
    "直播后T+7配置",
    "直播后T+7配置"
)

# 笑晚简称
xiaowan_query = "年联欢会;笑晚;2026笑晚;笑晚2026;2026年笑晚;b站笑晚;2026b站笑晚;2026年b站笑晚;bilibili笑晚;2026bilibili笑晚;2026年bilibili笑晚;哔哩哔哩笑晚;2026哔哩哔哩笑晚;2026年哔哩哔哩笑晚;2026 笑晚;笑晚 2026;2026年 笑晚;b站 笑晚;2026 b站笑晚;2026年 b站笑晚;bilibili 笑晚;2026bilibili 笑晚;2026年 bilibili笑晚;哔哩哔哩 笑晚;2026哔哩哔哩 笑晚;2026年哔哩哔哩笑晚;bilibili大年初一联欢会;bilibili大年初一联欢会2026;bilibili大年初一联欢会2026年;bilibili大年初一联欢晚会;bilibili大年初一联欢晚会2026;bilibili大年初一联欢晚会2026年"

add_row(
    "笑晚简称",
    xiaowan_query,
    "T+7配置",
    "T+7配置",
    "T+7配置"
)

# 2.19新增
new_query = "2026哔哩哔哩跨年晚会;哔哩哔哩大年初一联欢会;哔哩哔哩跨年晚会2026;B站跨年晚会;哔站晚会2026;哔哩哔哩联欢会;B站联欢会;跨年晚会2026;b站春晚小品;bilibili2026跨年晚会;bilibili春节晚会;跨年晚会;联欢会;哔站春节晚会;春节晚会2026;哔哩哔哩晚会;跨年2026晚会bilibili;b站晚会;2026哔哩哔哩新年晚会;B站春晚小品;哔哩哔哩跨年晚会;哔哩哔哩春节晚会;2026跨年晚会哔哩哔哩;2026哔哩哔哩跨年晚会纯享版;2026bilibili晚会;bilibili春节联欢晚会;b站跨年晚会2026;bilibili跨年晚会2026"

add_row(
    "2.19新增",
    new_query,
    "初二新增",
    "初二新增",
    "初二新增"
)

# 泛词1
fan_query = "春节;b站春晚;b站春晚2026;2026b站春晚;晚会;2026晚会;2026年晚会;b站春晚2026年;2026年b站春晚;2026春节;2026年春节;26年春节;2026 春节;2026 年春节;26 年春节;哔哩哔哩春晚;哔哩哔哩2026春晚;bilibili春晚;2026哔哩哔哩春晚;2026bilibili春晚;2026年哔哩哔哩春晚;2026年bilibili春晚"

add_row(
    "泛词1",
    fan_query,
    "APP:rk1-导航卡(183055);rk2-ogv聚合(183324);rk3-播单\\nWeb:1位-特殊小卡;1-3位-PGC;1位-视频卡\\n鸿蒙:1位-特殊小卡;2位-PGC;3位-视频卡",
    "APP:rk1-导航卡(183055);rk2-ogv聚合(183324);rk3-播单;2位-视频卡\\nWeb:1位-特殊小卡;1-3位-PGC;1位-视频卡\\n鸿蒙:1位-特殊小卡;2位-PGC;3位-视频卡;4位-视频卡",
    "低效退场"
)

# 节目单
program_query = "b站联欢会节目单;bilibili联欢会节目单;联欢会节目单;bilibili大年初一联欢会节目单;b站大年初一联欢会节目单;大年初一联欢会节目单;2026b站联欢会节目单;2026bilibili联欢会节目单;2026联欢会节目单;2026bilibili大年初一联欢会节目单;2026b站大年初一联欢会节目单;2026大年初一联欢会节目单;2026年b站联欢会节目单;2026年bilibili联欢会节目单;2026年联欢会节目单;2026年bilibili大年初一联欢会节目单;2026年b站大年初一联欢会节目单;2026年大年初一联欢会节目单"

add_row(
    "节目单",
    program_query,
    "APP:1位-氛围图;①特殊小卡\\nWeb:1位-特殊小卡\\n鸿蒙:1位-特殊小卡",
    "同预热期",
    "同预热期"
)

# 二创征稿
erchuang_query = "b站联欢会征稿;联欢会征稿活动;大联欢征稿;大年初一联欢会来整活;我在b站re初一联欢会;初一联欢会我要这样玩;初一联欢会我来神剪辑;全民一起聊初一联欢会"

add_row(
    "二创征稿",
    erchuang_query,
    "APP:1位-特殊小卡(1.27上午12点)\\nWeb:1位-特殊小卡\\n鸿蒙:1位-特殊小卡",
    "同预热期",
    "同预热期"
)

# 保存
output_path = "/Users/mao/.openclaw/workspace/2026笑晚搜索干预表-矩阵版.xlsx"
wb.save(output_path)
print(f"已生成: {output_path}")
print(f"总行数: {row-1}")
