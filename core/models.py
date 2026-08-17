# -*- coding: utf-8 -*-
"""数据模型：一条解析后的加工记录"""


class Record:
    """一条加工记录，10个字段对应Excel的10列表头。
    空字段用空字符串表示，GUI预览时对空字段标红单元格。"""

    def __init__(self):
        self.日期 = ""
        self.名称 = ""
        self.图号 = ""
        self.需求数 = ""
        self.需求人 = ""
        self.需求日期 = ""
        self.辅助时长 = ""
        self.加工时间 = ""
        self.操作人员 = ""
        self.完成时间 = ""

    def get_empty_fields(self):
        """返回空缺的字段名列表（用于GUI只标红空缺单元格，不标整行）。
        日期、需求日期有默认填充不参与；辅助时长、加工时间、完成时间100%不为空也不参与。"""
        empty = []
        if not self.名称:
            empty.append("名称")
        if not self.图号:
            empty.append("图号")
        if not self.需求数:
            empty.append("需求数")
        if not self.需求人:
            empty.append("需求人")
        if not self.操作人员:
            empty.append("操作人员")
        return empty

    def to_list(self):
        """按Excel表头顺序返回10个字段的列表"""
        return [
            self.日期, self.名称, self.图号, self.需求数, self.需求人,
            self.需求日期, self.辅助时长, self.加工时间, self.操作人员, self.完成时间
        ]

    def recompute_complete_time(self):
        """重新计算完成时间 = 辅助时长 + 加工时间。
        用户在GUI改了辅助时长或加工时间后调用。"""
        try:
            a = int(self.辅助时长)
            b = int(self.加工时间)
            self.完成时间 = str(a + b)
        except (ValueError, TypeError):
            self.完成时间 = ""
