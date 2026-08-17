# -*- coding: utf-8 -*-
"""
可编辑的预览表格组件。
基于 ttk.Treeview 实现：
- 双击任意单元格可编辑
- 空缺单元格显示"⚠待填"文字提示
- 改了辅助时长或加工时间后，完成时间自动重算
- 右键菜单：删除行、上方插入行、下方插入行
- 支持追加数据、清空表格
"""

import tkinter as tk
from tkinter import ttk, messagebox

from gui.constants import (
    HEADERS, COLUMN_WIDTHS,
    COLOR_NORMAL_BG,
    COL_INDEX_FUZHU, COL_INDEX_JIAGONG,
    FONT_DEFAULT
)


class PreviewTable:
    """预览表格组件，封装 ttk.Treeview 的可编辑逻辑"""

    def __init__(self, parent):
        self.parent = parent
        self.records = []
        self._entry = None

        self.frame = ttk.Frame(parent)

        self.tree = ttk.Treeview(
            self.frame,
            columns=HEADERS,
            show='headings',
            selectmode='extended'
        )

        for header in HEADERS:
            self.tree.heading(header, text=header)
            self.tree.column(header, width=COLUMN_WIDTHS.get(header, 100),
                             anchor='center', stretch=False)

        v_scrollbar = ttk.Scrollbar(self.frame, orient='vertical', command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(self.frame, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        self.frame.grid_rowconfigure(0, weight=1)
        self.frame.grid_columnconfigure(0, weight=1)

        self.tree.bind('<Double-1>', self._on_double_click)
        self.tree.bind('<Return>', self._on_double_click)
        self.tree.bind('<Button-3>', self._on_right_click)

        self._context_menu = tk.Menu(parent, tearoff=0)
        self._context_menu.add_command(label="删除此行", command=self._delete_selected_rows)
        self._context_menu.add_command(label="在上方插入空行", command=self._insert_row_above)
        self._context_menu.add_command(label="在下方插入空行", command=self._insert_row_below)

        self.tree.tag_configure('normal', background=COLOR_NORMAL_BG)

    # ============================================================
    # 数据操作
    # ============================================================
    def load_records(self, records):
        """加载 Record 列表（覆盖）"""
        self.records = list(records)
        self._refresh_display()

    def append_records(self, records):
        """追加 Record 列表到末尾"""
        self.records.extend(records)
        self._refresh_display()

    def clear_all(self):
        """清空所有数据"""
        self.records = []
        self._refresh_display()

    def _refresh_display(self):
        """刷新表格显示"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        for i, record in enumerate(self.records):
            values = record.to_list()
            empty_fields = record.get_empty_fields()
            for j, field_name in enumerate(HEADERS):
                if not values[j] and field_name in empty_fields:
                    values[j] = "⚠待填"
            self.tree.insert('', 'end', iid=str(i), values=values, tags=('normal',))

    # ============================================================
    # 双击编辑
    # ============================================================
    def _on_double_click(self, event):
        if self._entry:
            self._entry.destroy()
            self._entry = None

        item = self.tree.identify_row(event.y)
        col = self.tree.identify_column(event.x)

        if not item or not col:
            return

        col_index = int(col.replace('#', '')) - 1
        if col_index < 0 or col_index >= len(HEADERS):
            return

        bbox = self.tree.bbox(item, col)
        if not bbox:
            return

        x, y, width, height = bbox

        current_value = self.tree.set(item, column=HEADERS[col_index])
        if current_value == "⚠待填":
            current_value = ""

        self._entry = tk.Entry(self.tree, font=FONT_DEFAULT)
        self._entry.insert(0, current_value)
        self._entry.select_range(0, 'end')
        self._entry.focus_set()
        self._entry.place(x=x, y=y, width=width, height=height)

        self._edit_col_index = col_index
        self._edit_row_index = int(item)

        self._entry.bind('<Return>', lambda e: self._confirm_edit())
        self._entry.bind('<Escape>', lambda e: self._cancel_edit())
        self._entry.bind('<FocusOut>', lambda e: self._confirm_edit())

    def _confirm_edit(self):
        if not self._entry:
            return

        new_value = self._entry.get()
        self._entry.destroy()
        self._entry = None

        row_index = self._edit_row_index
        col_index = self._edit_col_index

        if row_index < 0 or row_index >= len(self.records):
            return

        record = self.records[row_index]
        field_name = HEADERS[col_index]
        setattr(record, field_name, new_value)

        if col_index in (COL_INDEX_FUZHU, COL_INDEX_JIAGONG):
            record.recompute_complete_time()

        self._refresh_display()

    def _cancel_edit(self):
        if self._entry:
            self._entry.destroy()
            self._entry = None

    # ============================================================
    # 右键菜单
    # ============================================================
    def _on_right_click(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self._context_menu.tk_popup(event.x_root, event.y_root)

    def _delete_selected_rows(self):
        selected = self.tree.selection()
        if not selected:
            return
        if not messagebox.askyesno("确认", f"确定删除选中的 {len(selected)} 行吗？"):
            return
        indices = sorted([int(s) for s in selected], reverse=True)
        for idx in indices:
            if 0 <= idx < len(self.records):
                self.records.pop(idx)
        self._refresh_display()

    def _insert_row_above(self):
        selected = self.tree.selection()
        if not selected:
            return
        from core.models import Record
        idx = int(selected[0])
        self.records.insert(idx, Record())
        self._refresh_display()

    def _insert_row_below(self):
        selected = self.tree.selection()
        if not selected:
            return
        from core.models import Record
        idx = int(selected[0])
        self.records.insert(idx + 1, Record())
        self._refresh_display()

    def add_empty_row(self):
        from core.models import Record
        self.records.append(Record())
        self._refresh_display()
        children = self.tree.get_children()
        if children:
            self.tree.see(children[-1])

    def get_record_count(self):
        return len(self.records)

    def get_empty_count(self):
        return sum(1 for r in self.records if r.get_empty_fields())

    def get_records(self):
        return self.records
