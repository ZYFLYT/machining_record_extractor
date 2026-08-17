# -*- coding: utf-8 -*-
"""
Excel 导出模块。
用 openpyxl 生成 .xlsx 文件，不依赖用户电脑装 Office。
"""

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


def export_to_excel(records, save_path):
    """
    把 Record 列表导出为 Excel 文件。

    参数：
        records:   List[Record]
        save_path: 保存路径（含文件名，.xlsx 结尾）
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

    # 写表头（第1行）
    for col_idx, header in enumerate(HEADERS, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin_border
        cell.alignment = center_align

    # 写数据（第2行开始）
    for row_idx, record in enumerate(records, 2):
        values = record.to_list()
        for col_idx, value in enumerate(values, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.border = thin_border
            cell.alignment = center_align

    # 设置列宽
    for col_idx, width in enumerate(COLUMN_WIDTHS, 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    # 冻结首行（表头始终可见）
    ws.freeze_panes = 'A2'

    # 保存
    wb.save(save_path)
