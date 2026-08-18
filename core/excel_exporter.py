# -*- coding: utf-8 -*-
"""
Excel 导出模块。
用 openpyxl 生成 .xlsx 文件，不依赖用户电脑装 Office。

关键：写入时做类型转换，确保 Excel 能正确识别数字和日期。
- 数字列写入 int 类型 → Excel 能求和/筛选
- 日期列写入 datetime.date 类型 → Excel 能按日期筛选
- 其他列写入 str 类型
"""

import re
from datetime import date

import openpyxl
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter

from core.models import Record

# 10列表头（严格按此顺序和名称，不可改）
HEADERS = [
    "日期", "名称", "图号", "需求数", "需求人",
    "需求日期", "辅助时长", "加工时间", "操作人员", "完成时间"
]

# 每列的宽度
COLUMN_WIDTHS = [10, 30, 22, 8, 14, 10, 10, 10, 12, 10]

# 数字列（写入时转 int）
NUMERIC_COLS = {"需求数", "辅助时长", "加工时间", "完成时间"}

# 日期列（写入时转 datetime.date）
DATE_COLS = {"日期", "需求日期"}

# 日期默认年份（解析 M/D 格式时用）
DEFAULT_YEAR = 2026


def _parse_date_to_cell(value, year=DEFAULT_YEAR):
    """把 '8/13' 格式字符串转为 datetime.date 对象。
    解析失败返回原字符串（避免丢数据）。"""
    if not value or not isinstance(value, str) or not value.strip():
        return None
    value = value.strip()
    m = re.match(r'^(\d{1,2})/(\d{1,2})$', value)
    if m:
        try:
            return date(year, int(m.group(1)), int(m.group(2)))
        except ValueError:
            pass
    # 已经是 date 对象
    if isinstance(value, date):
        return value
    return value


def _parse_number_to_cell(value):
    """把数字字符串转为 int。空值或非数字返回 None（不写入）。"""
    if not value or not isinstance(value, str) or not value.strip():
        return None
    value = value.strip()
    try:
        return int(value)
    except ValueError:
        try:
            return int(float(value))
        except ValueError:
            return None


def _convert_value_for_excel(value, header_name):
    """根据列名把值转成 Excel 能识别的类型。"""
    if header_name in DATE_COLS:
        return _parse_date_to_cell(value)
    elif header_name in NUMERIC_COLS:
        return _parse_number_to_cell(value)
    else:
        return value if value else None


def export_to_excel(records, save_path, year=DEFAULT_YEAR):
    """
    把 Record 列表导出为 Excel 文件。

    参数：
        records:   List[Record]
        save_path: 保存路径（含文件名，.xlsx 结尾）
        year:      日期解析时用的年份，默认 2026
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "登记表"

    # 样式定义
    header_font = Font(bold=True, size=11)
    header_fill = PatternFill(start_color="D9D9D9", end_color="D9D9D9", fill_type="solid")
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    center_align = Alignment(horizontal='center', vertical='center')

    # 数字列右对齐（符合会计习惯，也方便看求和栏）
    right_align = Alignment(horizontal='right', vertical='center')

    # 写表头（第1行）
    for col_idx, header in enumerate(HEADERS, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin_border
        cell.alignment = center_align

    # 写数据（第2行开始），关键：类型转换
    for row_idx, record in enumerate(records, 2):
        values = record.to_list()
        for col_idx, (header, raw_value) in enumerate(zip(HEADERS, values), 1):
            cell_value = _convert_value_for_excel(raw_value, header)
            cell = ws.cell(row=row_idx, column=col_idx, value=cell_value)
            cell.border = thin_border
            # 日期列设置显示格式为 M/D（如 8/13，与现有 Excel 一致）
            if header in DATE_COLS and cell_value is not None:
                cell.number_format = 'M/D'
            # 数字列右对齐，其他居中
            if header in NUMERIC_COLS:
                cell.alignment = right_align
            else:
                cell.alignment = center_align

    # 设置列宽
    for col_idx, width in enumerate(COLUMN_WIDTHS, 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    # 冻结首行（表头始终可见）
    ws.freeze_panes = 'A2'

    # 保存
    wb.save(save_path)
