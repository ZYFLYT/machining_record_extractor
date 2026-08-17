# -*- coding: utf-8 -*-
"""GUI 界面常量定义：表头、列宽、颜色、字体"""

# 10列表头（严格按此顺序和名称，和Excel导出完全一致）
HEADERS = [
    "日期", "名称", "图号", "需求数", "需求人",
    "需求日期", "辅助时长", "加工时间", "操作人员", "完成时间"
]

# 每列宽度（像素，用于Treeview列宽）
COLUMN_WIDTHS = {
    "日期": 70,
    "名称": 220,
    "图号": 180,
    "需求数": 60,
    "需求人": 100,
    "需求日期": 80,
    "辅助时长": 80,
    "加工时间": 80,
    "操作人员": 90,
    "完成时间": 80,
}

# 颜色
COLOR_EMPTY_CELL = "#FFCCCC"      # 空缺单元格的标红背景色（浅红）
COLOR_HEADER_BG = "#D9D9D9"       # 表头背景色（浅灰）
COLOR_NORMAL_BG = "#FFFFFF"       # 正常单元格背景色（白）
COLOR_BTN_BG = "#4CAF50"          # 主按钮背景色（绿）
COLOR_BTN_FG = "#FFFFFF"          # 主按钮文字色（白）
COLOR_BTN_BG_RED = "#F44336"      # 删除按钮背景色（红）
COLOR_STATUS_BAR = "#F0F0F0"      # 状态栏背景色

# 字体
FONT_DEFAULT = ("Microsoft YaHei", 10)    # 默认字体（微软雅黑，兼容中文）
FONT_HEADER = ("Microsoft YaHei", 10, "bold")  # 表头字体（加粗）
FONT_TITLE = ("Microsoft YaHei", 14, "bold")   # 标题字体

# 窗口尺寸
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 750

# 辅助时长列索引（0-based，用于改完后自动重算完成时间）
COL_INDEX_FUZHU = 6   # 辅助时长
COL_INDEX_JIAGONG = 7  # 加工时间
COL_INDEX_WANCHENG = 8  # 完成时间
COL_INDEX_CAOZUO = 8    # 操作人员（注意：完成时间在操作人员之后）
# 实际顺序：日期0 名称1 图号2 需求数3 需求人4 需求日期5 辅助时长6 加工时间7 操作人员8 完成时间9
COL_INDEX_FUZHU = 6
COL_INDEX_JIAGONG = 7
COL_INDEX_CAOZUO = 8
COL_INDEX_WANCHENG = 9

# 需要检查空缺的字段索引（用于标红）
EMPTY_CHECK_COL_INDICES = [1, 2, 3, 4, 8]  # 名称、图号、需求数、需求人、操作人员
