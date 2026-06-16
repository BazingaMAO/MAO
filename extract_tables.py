from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

# 创建工作簿
wb = Workbook()
wb.remove(wb.active)

# 定义样式
header_fill = PatternFill(start_color="00A1D6", end_color="00A1D6", fill_type="solid")
header_font = Font(color="FFFFFF", bold=True)
border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))

# 表格1: 项目基本信息
ws1 = wb.create_sheet("项目基本信息")
ws1.append(["项目", "内容"])
ws1.append(["综艺级别", "S+"])
ws1.append(["项目名称", "《哔哩哔哩大年初一联欢会》"])
ws1.append(["直播时间", "2月17日晚"])
ws1.append(["转点播时间", "2月18日"])
ws1.append(["宣发启动时间", "1月27日"])
ws1.append(["目标-主动预约量", "300万"])
ws1.append(["目标-VV", "5000万"])
ws1.append(["目标-PCU", "100万"])
ws1.append(["资源对标", "S+级"])
ws1.append(["运营方", "影娱内容中心-OGV综艺组-地球上的土星/影娱内容中心-娱乐区-水心"])

# 表格2: 时间周期配置
ws2 = wb.create_sheet("时间周期配置")
ws2.append(["周期阶段", "时间范围"])
ws2.append(["预热期", "1月27日10:00:00 ~ 2月17日18:29:59"])
ws2.append(["直播期", "2月17日18:30 ~ 2月17日22:30"])
ws2.append(["点播期", "2月17日22:30:01 ~ 3月17日23:59"])

# 表格3: 项目词配置
ws3 = wb.create_sheet("项目词配置")
ws3.append(["阶段", "平台", "位置", "配置内容", "物料ID"])
ws3.append(["预热期", "APP", "1位", "倒计时占高氛围图", "183048"])
ws3.append(["预热期", "APP", "①", "导航卡-专题页/征稿活动/10号加笑晚直播间", ""])
ws3.append(["预热期", "APP", "②", "inline-ogv+ugc-不定时更新", ""])
ws3.append(["预热期", "APP", "③", "up主卡-哔哩哔哩晚会", ""])
ws3.append(["预热期", "APP", "④", "播单-重点约稿（娱乐区）", ""])
ws3.append(["预热期", "Web", "1位", "特殊小卡-活动预约专题页", ""])
ws3.append(["预热期", "Web", "1位", "PGC卡", "137216"])
ws3.append(["预热期", "Web", "1位", "up主卡-官方账号", ""])
ws3.append(["预热期", "鸿蒙", "1位", "特殊小卡-预热专题", "162560"])
ws3.append(["预热期", "鸿蒙", "2位", "视频卡-不定时更新", ""])
ws3.append(["预热期", "鸿蒙", "3位", "UP主卡-官方账号", ""])
ws3.append(["直播期", "APP", "1位", "占高氛围图", "183050"])
ws3.append(["直播期", "APP", "①", "导航卡-专题页/征稿活动/舞台纯享合集/节目单", ""])
ws3.append(["直播期", "APP", "②", "直播inline", ""])
ws3.append(["直播期", "APP", "③", "up主卡-哔哩哔哩晚会", ""])
ws3.append(["直播期", "Web", "1位", "特殊小卡-直播间", "42413"])
ws3.append(["直播期", "Web", "1位", "PGC卡", "137216"])
ws3.append(["直播期", "Web", "1位", "up主卡-哔哩哔哩晚会", ""])
ws3.append(["直播期", "鸿蒙", "1位", "直播小卡", "163916"])
ws3.append(["直播期", "鸿蒙", "2位", "UP主卡-官方账号", ""])
ws3.append(["点播期", "APP", "1位", "氛围图 t+7 后顶bar", "183051/185413"])
ws3.append(["点播期", "APP", "①", "导航卡专题页/征稿活动/舞台直拍/约稿合集", ""])
ws3.append(["点播期", "APP", "②", "inline-ogv-正片", ""])
ws3.append(["点播期", "APP", "③", "合集卡-单品", ""])
ws3.append(["点播期", "APP", "④", "up主卡-哔哩哔哩晚会（折叠）", ""])
ws3.append(["点播期", "Web", "1位", "PGC卡", ""])
ws3.append(["点播期", "Web", "1位", "up主卡-哔哩哔哩晚会", ""])
ws3.append(["点播期", "鸿蒙", "1位", "PGC卡-26年笑晚剧集", ""])

# Query表格
ws4 = wb.create_sheet("项目词Query")
ws4.append(["词包类型", "Query内容"])
ws4.append(["项目词", "见下方长文本"])

ws5 = wb.create_sheet("晚会相关Query")
ws5.append(["词包类型", "Query内容"])
ws5.append(["晚会相关", "见下方长文本"])

ws6 = wb.create_sheet("笑晚简称Query")
ws6.append(["词包类型", "Query内容"])
ws6.append(["笑晚简称", "见下方长文本"])

ws7 = wb.create_sheet("2.19新增Query")
ws7.append(["新增日期", "Query内容"])
ws7.append(["2.19（初二）", "见下方长文本"])

# 泛词配置
ws8 = wb.create_sheet("泛词1配置")
ws8.append(["时间段", "平台", "配置内容", "物料ID"])
ws8.append(["1.27-2.2笑晚", "APP", "顶bar rk1:图文导航卡-春晚/笑晚/拜年纪", "183055"])
ws8.append(["1.27-2.2笑晚", "APP", "rk2:ogv聚合卡-笑晚/2025剧集页", "183324"])
ws8.append(["1.27-2.2笑晚", "APP", "rk3:播单卡-拜年纪", ""])
ws8.append(["1.27-2.2笑晚", "Web", "1位:特殊小卡-笑晚专题", ""])
ws8.append(["1.27-2.2笑晚", "Web", "1-3位:PGC-2026/笑晚/2025剧集页", ""])
ws8.append(["1.27-2.2笑晚", "Web", "1位:视频卡-2025拜年纪", ""])
ws8.append(["1.27-2.2笑晚", "鸿蒙", "1位:特殊小卡-笑晚专题", ""])
ws8.append(["1.27-2.2笑晚", "鸿蒙", "2位:PGC-笑晚", ""])
ws8.append(["1.27-2.2笑晚", "鸿蒙", "3位:视频卡-2026拜年纪", ""])
ws8.append(["2.3-2.16", "APP", "顶bar rk1:图文导航卡-春晚/笑晚/拜年纪", "183055"])
ws8.append(["2.3-2.16", "APP", "rk2:ogv聚合卡-笑晚/2025剧集页", "183324"])
ws8.append(["2.3-2.16", "APP", "rk3:播单卡-拜年纪", ""])
ws8.append(["2.3-2.16", "APP", "2位:视频卡-笑晚视频", ""])
ws8.append(["2.3-2.16", "Web", "1位:特殊小卡-春晚专题", ""])
ws8.append(["2.3-2.16", "Web", "1-3位:PGC-2026/笑晚/2025剧集页", ""])
ws8.append(["2.3-2.16", "Web", "1位:视频卡-2025拜年纪/笑晚视频", ""])
ws8.append(["2.3-2.16", "鸿蒙", "1位:特殊小卡-春晚专题", ""])
ws8.append(["2.3-2.16", "鸿蒙", "2位:PGC笑晚", ""])
ws8.append(["2.3-2.16", "鸿蒙", "3位:视频卡-2025拜年纪", ""])
ws8.append(["2.3-2.16", "鸿蒙", "4位:视频卡:笑晚", ""])
ws8.append(["除夕-初一", "APP", "顶bar rk1:图文导航卡-春晚/笑晚/拜年纪", "183055"])
ws8.append(["除夕-初一", "APP", "rk2:直播inline【拜年纪19点-20点/春晚20点-次日1点/笑晚17日19:30-22:30】", "183324"])
ws8.append(["除夕-初一", "APP", "视频inline【笑晚17日1点-19点30分】", ""])
ws8.append(["除夕-初一", "Web", "1位:直播小卡", "42417"])
ws8.append(["除夕-初一", "鸿蒙", "1位:直播小卡", "163917"])

# 更多Query
ws9 = wb.create_sheet("泛词1Query")
ws9.append(["词包类型", "Query内容"])
ws9.append(["泛词1", "见下方长文本"])

ws10 = wb.create_sheet("节目单Query")
ws10.append(["词包类型", "Query内容"])
ws10.append(["节目单", "见下方长文本"])

ws11 = wb.create_sheet("二创征稿Query")
ws11.append(["词包类型", "Query内容"])
ws11.append(["二创征稿活动", "见下方长文本"])

# 嘉宾配置
ws12 = wb.create_sheet("嘉宾-有up主卡")
ws12.append(["平台", "位置", "配置内容", "时间"])
ws12.append(["APP", "1位", "up主卡", ""])
ws12.append(["APP", "3位", "视频-单人cut（T+7）", ""])
ws12.append(["APP", "4位", "PGC卡-2025剧集页（T+3）", ""])
ws12.append(["Web", "1位", "up主卡", ""])
ws12.append(["Web", "1位", "PGC卡-剧集页（T+3）", ""])
ws12.append(["Web", "2位", "视频-单人cut（T+7）", ""])
ws12.append(["鸿蒙", "1位", "PGC卡", ""])

ws13 = wb.create_sheet("嘉宾-无up主卡")
ws13.append(["平台", "位置", "配置内容", "时间"])
ws13.append(["APP", "3位", "视频-艺人单品cut（T+7）", ""])
ws13.append(["APP", "4位", "PGC卡-剧集页（T+3）", ""])
ws13.append(["Web", "1位", "PGC卡-剧集页（T+3）", ""])
ws13.append(["Web", "2位", "视频-艺人单品cut（T+7）", ""])
ws13.append(["鸿蒙", "1位", "PGC卡", ""])

# 嘉宾名单
ws14 = wb.create_sheet("嘉宾名单")
ws14.append(["嘉宾姓名"])
guests = ["刘旸", "刘旸教主", "教主刘旸", "松天硕", "李治良", "王建华", "徐浩伦", "谭湘文", "徐浩伦谭湘文", "漫才兄弟", "付航", "付航脱口秀", "飞扯喜剧", "李川", "锤娜丽莎", "张维威", "吕严", "土豆", "朱时茂", "秦艺桐", "窦晨光", "杨雨光", "杨叔叔", "张兴朝", "李嘉诚", "张兴朝作品", "李嘉诚作品", "牛爷爷", "王小利", "杨迪", "浩鑫YOYO", "四士同堂", "四士同堂作品", "郑健", "侯林林", "李鸣宇", "冯巩", "川锤威", "土豆吕严", "土豆吕严作品", "土吕", "胖达人", "毛晓彤", "程潇", "外星从", "外星雨", "外星从作品", "张兴朝李嘉诚", "秦海璐", "宋小宝", "文松", "宋晓峰", "东北F4", "赵家班", "宋小宝小品", "赵家班小品", "本山传媒"]
for g in guests:
    ws14.append([g])

# 特企配置
ws15 = wb.create_sheet("特企-有up主卡")
ws15.append(["平台", "位置", "配置内容", "时间"])
ws15.append(["APP", "1位", "up主卡", ""])
ws15.append(["APP", "2位", "特殊小卡（官宣T+3、直播T-3，其余时间4位）", ""])
ws15.append(["APP", "3位", "视频-特企（T+7）【2月7号UP主发稿开始】", ""])
ws15.append(["Web", "1位", "UP主卡：艺人or艺人工作室账号", ""])
ws15.append(["Web", "1位", "特殊小卡", ""])
ws15.append(["Web", "2位", "视频-特企（T+7）【2月7号UP主发稿开始】", ""])
ws15.append(["鸿蒙", "1位", "特殊小卡-专题页", ""])

ws16 = wb.create_sheet("特企-无up主卡")
ws16.append(["平台", "位置", "配置内容", "时间"])
ws16.append(["APP", "1位", "特殊小卡（官宣T+3、直播T-3，其余时间4位）", ""])
ws16.append(["APP", "2位", "视频-特企（T+7）【2月7号UP主发稿开始】", ""])
ws16.append(["Web", "1位", "特殊小卡（T+3、直播T-3，其余时间4位）", ""])
ws16.append(["Web", "2位", "视频-特企（T+7）【2月7号UP主发稿开始】", ""])
ws16.append(["鸿蒙", "1位", "特殊小卡-专题页", ""])

# 应用样式
for ws in wb.worksheets:
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = border
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical='top', wrap_text=True)
            cell.border = border
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if cell.value and len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 80)
        ws.column_dimensions[column_letter].width = adjusted_width

output_path = "/Users/mao/.openclaw/workspace/综艺S+《哔哩哔哩大年初一联欢会》搜索干预方案-表格提取.xlsx"
wb.save(output_path)
print(f"Excel文件已保存至: {output_path}")
