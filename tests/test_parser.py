# -*- coding: utf-8 -*-
"""
解析引擎测试脚本。
用用户提供的27条真实数据验证 parser 的正确性。
运行：python tests/test_parser.py
"""

import sys
import os

# 把项目根目录加入 sys.path，方便直接运行
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.parser import parse_records

# 用户提供的真实测试数据（27条）
RAW_DATA = """8/13 R电机安装板连接件  026X507M0010-16 周伟   1件 20 30
8/13 转角上盖 0126007M23-01  胡江波   3件 50  210
8/13 千分尺固定架 026507M8124  汪伟   1件 40  60
8/13 H模块壳体 0126003M03-41 核磁量产件 10件 20 430
8/13     下轴承压板     026X507M0012-03   1件   周伟     8/18  20   20
8/13   灯珠蒙板（0.5㎜）     ——     2件   孟凡慈     8/13    30   30
8/13    偏摆调节座    026X507M0011-18
  4件   周伟     8/18    40   100
8/13    千分尺挡块2.0    026507M6213
  1件   汪伟     8/15    50   60
8/13   H模块盖板   0126003M03-15  10件   核磁量产件     30   240
8/13   BBH模块盖板   0126003M03-13  10件   核磁量产件     30   120
8/13    调节工装2    026X507M0010-50
  1件   周伟     8/18    40   50
8/13  碳管上座3397M66--01  3件王永涛8/13  60  50
碳管下座3397M66--03  3件王永涛8/13   60  120
KF63管道压盖026507！M8522--1  6件孟令俊8/17  一序  40  90
8/13
0126007M18-01 QEN上平台  胡江波    30   360
0126007M23-03   限位导轨   胡江波   3件    60   150
012302M12-69   软包电池座5  徐春风   30   40
012302M68   软包电池座4   徐春风   30     40
012302M67   软包电池座3  徐春风   30     50
012302M66   软包电池座2  徐春风   30     20
8/13 底壳盖板   0126001M05-59  1 件 张文阔   30  80
8/13  限位挡块  0126007M23-04  胡江波 6件 8/17  40  130
8/13  千分尺转接板  026507M6222  汪伟 1件 8/15  30  60
8/13  焊接承插B  LS2026072006  赵永江 2件 8/7  30  80
8/13 光管安装楔形底座 026X507M2004.03 陈栋  2件 8/20  50  200
盖板 0126001M05-72 张文阔  2件 8/14  80 320
H模块壳体 0126003M03-41 核磁量产件 10件 20 450"""


def main():
    print("=" * 120)
    print("解析引擎测试 — 27条真实数据")
    print("=" * 120)

    records = parse_records(RAW_DATA, default_date="8/13", operator="沈涛")

    print(f"\n共解析出 {len(records)} 条记录\n")

    # 表头
    headers = ["日期", "名称", "图号", "需求数", "需求人", "需求日期", "辅助时长", "加工时间", "操作人员", "完成时间", "空缺字段"]
    col_widths = [6, 20, 22, 6, 12, 8, 8, 8, 8, 8, 20]

    # 打印表头
    header_line = "│".join(h.center(w) for h, w in zip(headers, col_widths))
    print(header_line)
    print("─" * len(header_line))

    # 打印每条记录
    for i, r in enumerate(records, 1):
        empty = r.get_empty_fields()
        empty_str = ",".join(empty) if empty else "—"
        row = [
            r.日期, r.名称, r.图号, r.需求数, r.需求人,
            r.需求日期, r.辅助时长, r.加工时间, r.操作人员, r.完成时间,
            empty_str
        ]
        # 截断过长的名称
        if len(row[1]) > 18:
            row[1] = row[1][:18] + ".."
        if len(row[2]) > 20:
            row[2] = row[2][:20] + ".."
        line = "│".join(str(v).center(w) for v, w in zip(row, col_widths))
        print(f"{i:2d} {line}")

    print("\n" + "=" * 120)
    print("验证要点：")
    print("=" * 120)

    checks = [
        ("记录总数应为27", len(records) == 27, f"实际: {len(records)}"),
        ("所有记录辅助时长不为空", all(r.辅助时长 for r in records), ""),
        ("所有记录加工时间不为空", all(r.加工时间 for r in records), ""),
        ("所有记录完成时间不为空", all(r.完成时间 for r in records), ""),
        ("所有记录操作人员=沈涛", all(r.操作人员 == "沈涛" for r in records), ""),
        ("所有记录日期不为空", all(r.日期 for r in records), ""),
        ("所有记录需求日期不为空", all(r.需求日期 for r in records), ""),
    ]

    all_pass = True
    for desc, result, detail in checks:
        status = "✅" if result else "❌"
        if not result:
            all_pass = False
        print(f"  {status} {desc} {detail}")

    print()
    if all_pass:
        print("🎉 基础检查全部通过！")
    else:
        print("⚠️  有检查未通过，请查看上面的输出。")

    # 额外验证几个关键字段
    print("\n关键字段抽查：")
    if len(records) >= 14:
        r = records[11]  # 碳管上座（名称图号粘连）
        print(f"  记录12 碳管上座: 名称='{r.名称}' 图号='{r.图号}' 需求人='{r.需求人}' → 名称图号粘连处理")
    if len(records) >= 15:
        r = records[14]  # QEN上平台（无件数）
        print(f"  记录15 QEN上平台: 需求数='{r.需求数}' 空缺={r.get_empty_fields()} → 无件数留空")
    if len(records) >= 1:
        r = records[3]  # H模块壳体 核磁量产件
        print(f"  记录4 H模块壳体: 需求人='{r.需求人}' → 核磁量产件当需求人")


if __name__ == "__main__":
    main()
