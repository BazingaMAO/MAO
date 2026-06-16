# -*- coding: utf-8 -*-
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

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
ws.column_dimensions['A'].width = 20
ws.column_dimensions['B'].width = 10
ws.column_dimensions['C'].width = 10
ws.column_dimensions['D'].width = 60
ws.column_dimensions['E'].width = 20

# 表头
ws.append(["阶段", "平台", "位次", "配置内容", "物料ID/时间"])
for cell in ws[1]:
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = border

row = 2

def add_phase(phase_name):
    global row
    ws.merge_cells(f'A{row}:E{row}')
    cell = ws.cell(row=row, column=1, value=phase_name)
    cell.fill = phase_fill
    cell.font = phase_font
    cell.alignment = Alignment(horizontal='left', vertical='center')
    cell.border = border
    for c in range(2, 6):
        ws.cell(row=row, column=c).border = border
    row += 1

def add_row(phase, platform, position, content, note=""):
    global row
    ws.cell(row=row, column=1, value=phase)
    ws.cell(row=row, column=2, value=platform)
    ws.cell(row=row, column=3, value=position)
    ws.cell(row=row, column=4, value=content)
    ws.cell(row=row, column=5, value=note)
    for c in range(1, 6):
        ws.cell(row=row, column=c).border = border
        ws.cell(row=row, column=c).alignment = Alignment(vertical='top', wrap_text=True)
    row += 1

def add_query_row(query_type, query_content, period):
    global row
    ws.cell(row=row, column=1, value=query_type)
    ws.cell(row=row, column=2, value="Query")
    ws.cell(row=row, column=3, value="-")
    ws.cell(row=row, column=4, value=query_content)
    ws.cell(row=row, column=5, value=period)
    for c in range(1, 6):
        ws.cell(row=row, column=c).border = border
        ws.cell(row=row, column=c).alignment = Alignment(vertical='top', wrap_text=True)
    row += 1

# 预热期
add_phase("预热期（1.27-2.16 18:29）")
add_row("预热期", "APP", "1位", "倒计时占高氛围图", "183048")
add_row("预热期", "APP", "①", "导航卡-专题页（锚点）/征稿活动/10号加笑晚直播间", "tab×3")
add_row("预热期", "APP", "②", "inline-ogv+ugc-不定时更新", "")
add_row("预热期", "APP", "③", "up主卡-哔哩哔哩晚会", "")
add_row("预热期", "APP", "④", "播单-重点约稿（娱乐区）", "")
add_row("预热期", "Web", "1位", "特殊小卡-活动预约专题页", "")
add_row("预热期", "Web", "1位", "PGC卡", "137216")
add_row("预热期", "Web", "1位", "up主卡-官方账号", "")
add_row("预热期", "鸿蒙", "1位", "特殊小卡-预热专题", "162560")
add_row("预热期", "鸿蒙", "2位", "视频卡-不定时更新", "")
add_row("预热期", "鸿蒙", "3位", "UP主卡-官方账号", "")

# 直播期
add_phase("直播期（2.17 18:30-22:30）")
add_row("直播期", "APP", "1位", "占高氛围图", "183050")
add_row("直播期", "APP", "①", "导航卡-专题页/征稿活动/舞台纯享合集/节目单", "tab×4")
add_row("直播期", "APP", "②", "直播inline", "")
add_row("直播期", "APP", "③", "up主卡-哔哩哔哩晚会", "")
add_row("直播期", "Web", "1位", "特殊小卡-直播间", "42413")
add_row("直播期", "Web", "1位", "PGC卡", "137216")
add_row("直播期", "Web", "1位", "up主卡-哔哩哔哩晚会", "")
add_row("直播期", "鸿蒙", "1位", "直播小卡", "163916")
add_row("直播期", "鸿蒙", "2位", "UP主卡-官方账号", "")

# 点播期
add_phase("点播期（2.17 22:30-3.17）")
add_row("点播期", "APP", "1位", "氛围图 t+7 后顶bar", "183051/185413")
add_row("点播期", "APP", "①", "导航卡-专题页/征稿活动/舞台直拍/约稿合集", "tab×4")
add_row("点播期", "APP", "②", "inline-ogv-正片", "")
add_row("点播期", "APP", "③", "合集卡-单品", "")
add_row("点播期", "APP", "④", "up主卡-哔哩哔哩晚会（折叠）", "T+7折叠")
add_row("点播期", "Web", "1位", "PGC卡", "")
add_row("点播期", "Web", "1位", "up主卡-哔哩哔哩晚会", "")
add_row("点播期", "鸿蒙", "1位", "PGC卡-26年笑晚剧集", "")

# 泛词1
add_phase("泛词1-1.27-2.2（笑晚主导期）")
add_row("泛词1", "APP", "rk1", "图文导航卡-春晚、笑晚、拜年纪", "183055（顶bar）")
add_row("泛词1", "APP", "rk2", "ogv聚合卡-笑晚/2025剧集页【笑晚直播期inline】", "183324")
add_row("泛词1", "APP", "rk3", "播单卡-拜年纪", "")
add_row("泛词1", "Web", "1位", "特殊小卡-笑晚专题", "")
add_row("泛词1", "Web", "1-3位", "PGC-2026/笑晚/2025剧集页", "")
add_row("泛词1", "Web", "1位", "视频卡-2025拜年纪", "")
add_row("泛词1", "鸿蒙", "1位", "特殊小卡-笑晚专题", "")
add_row("泛词1", "鸿蒙", "2位", "PGC-笑晚", "")
add_row("泛词1", "鸿蒙", "3位", "视频卡-2026拜年纪", "")

add_phase("泛词1-2.3-2.16（春节主导期）")
add_row("泛词1", "APP", "rk1", "图文导航卡-春晚、笑晚、拜年纪", "183055（顶bar）")
add_row("泛词1", "APP", "rk2", "ogv聚合卡-笑晚/2025剧集页", "183324")
add_row("泛词1", "APP", "rk3", "播单卡-拜年纪", "")
add_row("泛词1", "APP", "2位", "视频卡-笑晚视频", "")
add_row("泛词1", "Web", "1位", "特殊小卡-春晚专题", "")
add_row("泛词1", "Web", "1-3位", "PGC-2026/笑晚/2025剧集页", "")
add_row("泛词1", "Web", "1位", "视频卡-2025拜年纪、笑晚视频", "")
add_row("泛词1", "鸿蒙", "1位", "特殊小卡-春晚专题", "")
add_row("泛词1", "鸿蒙", "2位", "PGC笑晚", "")
add_row("泛词1", "鸿蒙", "3位", "视频卡-2025拜年纪", "")
add_row("泛词1", "鸿蒙", "4位", "视频卡:笑晚", "")

add_phase("泛词1-除夕-初一（直播冲突期）")
add_row("泛词1", "APP", "rk1", "图文导航卡-春晚、笑晚、拜年纪", "183055（顶bar）")
add_row("泛词1", "APP", "rk2", "直播inline【拜年纪19点-20点、春晚20点-次日1点、笑晚17日19:30-22:30】", "183324")
add_row("泛词1", "APP", "-", "视频inline【笑晚17日1点-19点30分】", "")
add_row("泛词1", "Web", "1位", "直播小卡【拜纪19点-20点/春晚20点-次日1点/笑晚17日19:30-22:30】", "42417")
add_row("泛词1", "鸿蒙", "1位", "直播小卡【拜纪19点-20点/春晚20点-次日1点/笑晚17日19:30-22:30】", "163917")

# 节目单
add_phase("节目单（官宣后）")
add_row("节目单", "APP", "1位", "倒计时占高氛围图", "预计2月17日")
add_row("节目单", "APP", "①", "特殊小卡", "")
add_row("节目单", "Web", "1位", "特殊小卡", "")
add_row("节目单", "鸿蒙", "1位", "特殊小卡", "")

# 二创征稿
add_phase("二创征稿活动")
add_row("二创征稿", "APP", "1位", "特殊小卡", "1月27日上午12点")
add_row("二创征稿", "Web", "1位", "特殊小卡", "")
add_row("二创征稿", "鸿蒙", "1位", "特殊小卡", "")

# 嘉宾
add_phase("嘉宾-宣之后（有up主卡）")
add_row("嘉宾-有卡", "APP", "1位", "up主卡", "")
add_row("嘉宾-有卡", "APP", "3位", "视频-单人cut", "T+7")
add_row("嘉宾-有卡", "APP", "4位", "PGC卡-2025剧集页", "T+3")
add_row("嘉宾-有卡", "Web", "1位", "up主卡", "")
add_row("嘉宾-有卡", "Web", "1位", "PGC卡-剧集页", "T+3")
add_row("嘉宾-有卡", "Web", "2位", "视频-单人cut", "T+7")
add_row("嘉宾-有卡", "鸿蒙", "1位", "PGC卡", "")

add_phase("嘉宾-宣之后（无up主卡）")
add_row("嘉宾-无卡", "APP", "3位", "视频-艺人单品cut", "T+7")
add_row("嘉宾-无卡", "APP", "4位", "PGC卡-剧集页", "T+3")
add_row("嘉宾-无卡", "Web", "1位", "PGC卡-剧集页", "T+3")
add_row("嘉宾-无卡", "Web", "2位", "视频-艺人单品cut", "T+7")
add_row("嘉宾-无卡", "鸿蒙", "1位", "PGC卡", "")

# Query词包 - 完整不拆开
project_query = """会;bilibili联欢晚会;2026b站联欢会;b站联欢会;哔哩哔哩联欢会;bilibili联欢会;2026b站联欢会;2026哔哩哔哩联欢会;2026bilibili联欢会;2026年b站联欢会;2026年哔哩哔哩联欢会;2026年bilibili联欢会;b站联欢会2026;哔哩哔哩联欢会2026;bilibili联欢会2026;b站联欢会2026年;哔哩哔哩联欢会2026年;bilibili联欢会2026年;大年初一联欢会;2026大年初一联欢会;大年初一联欢会2026;2026年大年初一联欢会;大年初一联欢会2026年;年初一联欢会;2026年初一联欢会;年初一联欢会2026;2026大年初一联欢会;年初一联欢会2026年;b站大年初一联欢会;哔哩哔哩大年初一联欢会;bilibili站大年初一联欢会;2026b站大年初一联欢会;2026哔哩哔哩大年初一联欢会;2026bilibili大年初一联欢会;2026年b站大年初一联欢会;2026年哔哩哔哩大年初一联欢会;2026年bilibili大年初一联欢会;b站大年初一联欢会2026;哔哩哔哩大年初一联欢会2026;bilibili站大年初一联欢会2026;b站大年初一联欢会2026年;哔哩哔哩大年初一联欢会2026年;bilibili站大年初一联欢会2026年"""

party_query = """b站联欢晚会;哔哩哔哩联欢晚会;2026b站联欢晚会;2026哔哩哔哩联欢晚会;2026bilibili联欢晚会;2026年b站联欢晚会;2026年哔哩哔哩联欢晚会;2026年bilibili联欢晚会;b站联欢晚会2026;哔哩哔哩联欢晚会2026;bilibili联欢晚会2026;b站联欢晚会2026年;哔哩哔哩联欢晚会2026年;bilibili联欢晚会2026年;大年初一联欢晚会;2026大年初一联欢晚会;大年初一联欢晚会2026;2026年大年初一联欢晚会;大年初一联欢晚会2026年;年初一联欢晚会;2026年初一联欢晚会;年初一联欢晚会2026;2026大年初一联欢晚会;年初一联欢晚会2026年;b站大年初一联欢晚会;哔哩哔哩大年初一联欢晚会;bilibili站大年初一联欢晚会;2026b站大年初一联欢晚会;2026哔哩哔哩大年初一联欢晚会;2026bilibili大年初一联欢晚会;2026年b站大年初一联欢晚会;2026年哔哩哔哩大年初一联欢晚会;2026年bilibili大年初一联欢晚会;b站大年初一联欢晚会2026;哔哩哔哩大年初一联欢晚会2026;bilibili站大年初一联欢晚会2026;b站大年初一联欢晚会2026年;哔哩哔哩大年初一联欢晚会2026年;bilibili站大年初一联欢晚会2026年"""

xiaowan_query = """年联欢会;笑晚;2026笑晚;笑晚2026;2026年笑晚;b站笑晚;2026b站笑晚;2026年b站笑晚;bilibili笑晚;2026bilibili笑晚;2026年bilibili笑晚;哔哩哔哩笑晚;2026哔哩哔哩笑晚;2026年哔哩哔哩笑晚;2026 笑晚;笑晚 2026;2026年 笑晚;b站 笑晚;2026 b站笑晚;2026年 b站笑晚;bilibili 笑晚;2026bilibili 笑晚;2026年 bilibili笑晚;哔哩哔哩 笑晚;2026哔哩哔哩 笑晚;2026年哔哩哔哩笑晚;bilibili大年初一联欢会;bilibili大年初一联欢会2026;bilibili大年初一联欢会2026年;bilibili大年初一联欢晚会;bilibili大年初一联欢晚会2026;bilibili大年初一联欢晚会2026年"""

new_query = """2026哔哩哔哩跨年晚会;哔哩哔哩大年初一联欢会;哔哩哔哩跨年晚会2026;B站跨年晚会;哔站晚会2026;哔哩哔哩联欢会;B站联欢会;跨年晚会2026;b站春晚小品;bilibili2026跨年晚会;bilibili春节晚会;跨年晚会;联欢会;哔站春节晚会;春节晚会2026;哔哩哔哩晚会;跨年2026晚会bilibili;b站晚会;2026哔哩哔哩新年晚会;B站春晚小品;哔哩哔哩跨年晚会;哔哩哔哩春节晚会;2026跨年晚会哔哩哔哩;2026哔哩哔哩跨年晚会纯享版;2026bilibili晚会;bilibili春节联欢晚会;b站跨年晚会2026;bilibili跨年晚会2026"""

fan_query = """春节;b站春晚;b站春晚2026;2026b站春晚;晚会;2026晚会;2026年晚会;b站春晚2026年;2026年b站春晚;2026春节;2026年春节;26年春节;2026 春节;2026 年春节;26 年春节;哔哩哔哩春晚;哔哩哔哩2026春晚;bilibili春晚;2026哔哩哔哩春晚;2026bilibili春晚;2026年哔哩哔哩春晚;2026年bilibili春晚"""

program_query = """b站联欢会节目单;bilibili联欢会节目单;联欢会节目单;bilibili大年初一联欢会节目单;b站大年初一联欢会节目单;大年初一联欢会节目单;2026b站联欢会节目单;2026bilibili联欢会节目单;2026联欢会节目单;2026bilibili大年初一联欢会节目单;2026b站大年初一联欢会节目单;2026大年初一联欢会节目单;2026年b站联欢会节目单;2026年bilibili联欢会节目单;2026年联欢会节目单;2026年bilibili大年初一联欢会节目单;2026年b站大年初一联欢会节目单;2026年大年初一联欢会节目单"""

erchuang_query = """b站联欢会征稿;联欢会征稿活动;大联欢征稿;大年初一联欢会来整活;我在b站re初一联欢会;初一联欢会我要这样玩;初一联欢会我来神剪辑;全民一起聊初一联欢会"""

add_phase("Query词包-项目词（T+30）")
add_query_row("Query-项目词", project_query, "T+30")

add_phase("Query词包-晚会相关（直播后T+7）")
add_query_row("Query-晚会相关", party_query, "直播后T+7")

add_phase("Query词包-笑晚简称（T+7）")
add_query_row("Query-笑晚简称", xiaowan_query, "T+7")

add_phase("Query词包-2.19新增（初二）")
add_query_row("Query-2.19新增", new_query, "初二新增")

add_phase("Query词包-泛词1（T+7）")
add_query_row("Query-泛词1", fan_query, "T+7")

add_phase("Query词包-节目单（T+7）")
add_query_row("Query-节目单", program_query, "T+7")

add_phase("Query词包-二创征稿（T+7）")
add_query_row("Query-二创征稿", erchuang_query, "T+7")

# 保存
output_path = "/Users/mao/.openclaw/workspace/2026笑晚搜索干预表-最终版.xlsx"
wb.save(output_path)
print(f"已生成: {output_path}")
print(f"总行数: {row-1}")
