# -*- coding: utf-8 -*-
"""
主窗口：整体布局 + 事件绑定。

布局从上到下：
1. 全局参数区（默认日期 + 操作人员 两个输入框）
2. 原始数据粘贴区（大文本框 + 解析/清空按钮）
3. 预览表格区（10列可编辑表格 + 新增/删除按钮）
4. 导出按钮 + 状态栏
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from datetime import datetime

from gui.constants import (
    HEADERS, FONT_DEFAULT, FONT_HEADER, FONT_TITLE,
    COLOR_BTN_BG, COLOR_BTN_FG, COLOR_BTN_BG_RED, COLOR_STATUS_BAR,
    WINDOW_WIDTH, WINDOW_HEIGHT
)
from gui.preview_table import PreviewTable
from core.parser import parse_records
from core.excel_exporter import export_to_excel


class AppWindow:
    """主窗口"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("零件加工记录提取工具")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(900, 500)

        # 设置字体样式（全局默认）
        self.root.option_add("*Font", FONT_DEFAULT)

        self._build_ui()

    def _build_ui(self):
        """构建界面"""
        root = self.root

        # ===== 1. 标题 =====
        title_frame = ttk.Frame(root)
        title_frame.pack(fill='x', padx=10, pady=(10, 5))
        ttk.Label(title_frame, text="零件加工记录提取工具", font=FONT_TITLE).pack()

        # ===== 2. 全局参数区 =====
        param_frame = ttk.LabelFrame(root, text="全局参数", padding=10)
        param_frame.pack(fill='x', padx=10, pady=5)

        ttk.Label(param_frame, text="默认日期：").grid(row=0, column=0, sticky='w')
        self.default_date_var = tk.StringVar(value="8/13")
        ttk.Entry(param_frame, textvariable=self.default_date_var, width=15).grid(row=0, column=1, padx=5)

        ttk.Label(param_frame, text="操作人员：").grid(row=0, column=2, padx=(20, 0), sticky='w')
        self.operator_var = tk.StringVar()
        ttk.Entry(param_frame, textvariable=self.operator_var, width=15).grid(row=0, column=3, padx=5)

        # ===== 3. 原始数据粘贴区 =====
        paste_frame = ttk.LabelFrame(root, text="原始数据粘贴区（直接把微信消息复制粘贴到这里）", padding=10)
        paste_frame.pack(fill='both', expand=False, padx=10, pady=5)

        self.text_input = tk.Text(paste_frame, height=6, font=FONT_DEFAULT, wrap='none')
        text_scroll = ttk.Scrollbar(paste_frame, orient='vertical', command=self.text_input.yview)
        self.text_input.configure(yscrollcommand=text_scroll.set)
        self.text_input.pack(side='left', fill='both', expand=True)
        text_scroll.pack(side='right', fill='y')

        # 解析和清空按钮
        btn_frame1 = ttk.Frame(root)
        btn_frame1.pack(fill='x', padx=10, pady=(5, 5))

        self.btn_parse = tk.Button(btn_frame1, text="🔍 解析数据", font=FONT_DEFAULT,
                                   fg=COLOR_BTN_FG, bg=COLOR_BTN_BG,
                                   padx=20, pady=3, command=self._on_parse)
        self.btn_parse.pack(side='left', padx=(0, 10))

        self.btn_clear = tk.Button(btn_frame1, text="🗑 清空粘贴区", font=FONT_DEFAULT,
                                   padx=15, pady=3, command=self._on_clear_paste)
        self.btn_clear.pack(side='left')

        # ===== 4. 预览表格区 =====
        table_frame = ttk.LabelFrame(root, text="预览表格（双击单元格可编辑，空缺单元格标红）", padding=5)
        table_frame.pack(fill='both', expand=True, padx=10, pady=5)

        self.preview_table = PreviewTable(table_frame)
        self.preview_table.frame.pack(fill='both', expand=True)

        # 表格操作按钮
        btn_frame2 = ttk.Frame(root)
        btn_frame2.pack(fill='x', padx=10, pady=(0, 5))

        self.btn_add = tk.Button(btn_frame2, text="➕ 新增一行", font=FONT_DEFAULT,
                                 padx=15, pady=3, command=self._on_add_row)
        self.btn_add.pack(side='left', padx=(0, 10))

        self.btn_delete = tk.Button(btn_frame2, text="❌ 删除选中行", font=FONT_DEFAULT,
                                    fg=COLOR_BTN_FG, bg=COLOR_BTN_BG_RED,
                                    padx=15, pady=3, command=self._on_delete_rows)
        self.btn_delete.pack(side='left', padx=(0, 10))

        self.btn_clear_table = tk.Button(btn_frame2, text="🗑 清空表格", font=FONT_DEFAULT,
                                        padx=15, pady=3, command=self._on_clear_table)
        self.btn_clear_table.pack(side='left')

        # ===== 5. 导出按钮 =====
        export_frame = ttk.Frame(root)
        export_frame.pack(fill='x', padx=10, pady=(0, 5))

        self.btn_export = tk.Button(export_frame, text="📊 导出 Excel", font=FONT_HEADER,
                                    fg=COLOR_BTN_FG, bg=COLOR_BTN_BG,
                                    padx=30, pady=5, command=self._on_export)
        self.btn_export.pack()

        # ===== 6. 状态栏 =====
        self.status_var = tk.StringVar(value="就绪。请填好默认日期和操作人员，粘贴数据后点【解析数据】")
        status_bar = tk.Label(root, textvariable=self.status_var, font=FONT_DEFAULT,
                              bg=COLOR_STATUS_BAR, anchor='w', padx=10, pady=3)
        status_bar.pack(fill='x', side='bottom')

    # ============================================================
    # 事件处理
    # ============================================================
    def _on_parse(self):
        """点解析数据按钮"""
        raw_text = self.text_input.get("1.0", "end-1c")
        if not raw_text.strip():
            messagebox.showwarning("提示", "请先在粘贴区输入数据")
            return

        default_date = self.default_date_var.get().strip()
        operator = self.operator_var.get().strip()

        # 解析
        try:
            records = parse_records(raw_text, default_date, operator)
        except Exception as e:
            messagebox.showerror("解析出错", f"解析过程中出现错误：\n{e}")
            return

        # 追加到预览表格后面（不覆盖已有数据）
        self.preview_table.append_records(records)

        # 更新状态栏
        total_new = len(records)
        total_all = self.preview_table.get_record_count()
        empty_count = self.preview_table.get_empty_count()
        if total_new == 0:
            self.status_var.set("解析完成，但未识别出任何记录（检查数据末尾是否有两个数字）")
        elif empty_count > 0:
            self.status_var.set(f"新增 {total_new} 条，当前共 {total_all} 条，其中 {empty_count} 条有空缺字段（⚠待填）")
        else:
            self.status_var.set(f"新增 {total_new} 条，当前共 {total_all} 条，全部字段完整")

    def _on_clear_paste(self):
        """清空粘贴区"""
        self.text_input.delete("1.0", "end")

    def _on_add_row(self):
        """新增一行"""
        self.preview_table.add_empty_row()
        self.status_var.set(f"已新增一行，当前共 {self.preview_table.get_record_count()} 条记录")

    def _on_delete_rows(self):
        """删除选中行"""
        selected = self.preview_table.tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先在表格中选择要删除的行")
            return
        self.preview_table._delete_selected_rows()
        self.status_var.set(f"已删除，当前共 {self.preview_table.get_record_count()} 条记录")

    def _on_clear_table(self):
        """清空预览表格"""
        count = self.preview_table.get_record_count()
        if count == 0:
            messagebox.showinfo("提示", "表格已经是空的了")
            return
        if not messagebox.askyesno("确认", f"确定清空表格中的 {count} 条记录吗？"):
            return
        self.preview_table.clear_all()
        self.status_var.set("已清空表格")

    def _on_export(self):
        """导出Excel"""
        records = self.preview_table.get_records()
        if not records:
            messagebox.showwarning("提示", "没有数据可导出，请先解析数据")
            return

        # 默认文件名
        default_name = f"加工记录表_{datetime.now().strftime('%Y-%m-%d')}.xlsx"

        # 弹出另存为对话框
        save_path = filedialog.asksaveasfilename(
            title="保存Excel文件",
            defaultextension=".xlsx",
            filetypes=[("Excel文件", "*.xlsx"), ("所有文件", "*.*")],
            initialfile=default_name
        )

        if not save_path:
            return  # 用户取消

        try:
            export_to_excel(records, save_path)
            self.status_var.set(f"导出成功！共 {len(records)} 条记录 → {save_path}")

            # 询问是否打开所在文件夹
            if messagebox.askyesno("导出成功", f"已导出 {len(records)} 条记录。\n\n是否打开所在文件夹？"):
                folder = os.path.dirname(save_path)
                os.startfile(folder)
        except Exception as e:
            messagebox.showerror("导出失败", f"导出过程中出现错误：\n{e}")

    # ============================================================
    # 启动
    # ============================================================
    def run(self):
        self.root.mainloop()
