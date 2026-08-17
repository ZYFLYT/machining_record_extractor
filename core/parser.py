# -*- coding: utf-8 -*-
"""
零件加工记录解析引擎。

对外入口：
    parse_records(raw_text, default_date, operator) -> List[Record]

内部流程严格按《项目操作完全指南》第二章：
    Step1 文本预处理（清洗）
    Step2 末尾两个数字锚点切分独立记录
    Step3 单条记录内从末尾往前提取8个字段
    Step4 默认值填充
"""

import re
import json
import os
import sys

from core.models import Record


# ============================================================
# 资源路径（兼容 PyInstaller 打包环境）
# ============================================================
def _resource_path(relative_path):
    """获取资源文件路径，开发环境和打包后都能用。"""
    if getattr(sys, '_MEIPASS', None):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)


# ============================================================
# 加载配置（names.json），带缓存
# ============================================================
_config_cache = None


def _load_config():
    global _config_cache
    if _config_cache is None:
        config_path = _resource_path('config/names.json')
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                _config_cache = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            _config_cache = {"需求人名录": [], "仅有的噪音词": [], "中文数字件数映射": {}}
    return _config_cache


# 中文数字件数 → 阿拉伯数字件数
CHINESE_NUM_MAP = {
    '一件': '1件', '两件': '2件', '二件': '2件', '三件': '3件',
    '四件': '4件', '五件': '5件', '六件': '6件', '七件': '7件',
    '八件': '8件', '九件': '9件', '十件': '10件',
}


# ============================================================
# Step 1：文本预处理（清洗）
# ============================================================
def _preprocess(text):
    """Step1：文本预处理，按指南顺序做6件事。"""

    # 1.5 删除不可见特殊字符（微信复制常带）
    text = text.replace('\u200b', '').replace('\u200d', '').replace('\ufeff', '')
    # 删除控制字符（保留 \n \r \t）
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', text)

    # 1.1 全角空格 → 半角
    text = text.replace('\u3000', ' ')

    # 1.3 中文数字件数 → 阿拉伯数字件数
    for cn, ar in CHINESE_NUM_MAP.items():
        text = text.replace(cn, ar)

    # 1.4 删除括号及括号内所有内容（全角和半角）
    text = re.sub(r'\([^)]*\)', '', text)
    text = re.sub(r'（[^）]*）', '', text)

    # 1.2 连续多个空格/Tab → 合并成1个空格
    text = re.sub(r'[ \t]+', ' ', text)

    # 1.6 每行首尾去空格
    lines = [line.strip() for line in text.split('\n')]
    text = '\n'.join(lines)

    # 去掉首尾空行
    text = text.strip()

    return text


# ============================================================
# Step 2：末尾两个数字锚点切分独立记录
# ============================================================
def _split_records(text):
    """
    Step2：用"末尾两个纯数字"作为锚点切分记录。
    每条完整记录必定以 数字+空格+数字 结尾（辅助时长 + 加工时间）。
    没遇到这个锚点就一直把下一行拼上来（自动处理多行合并）。
    """
    # 匹配 "数字 空格 数字" 且后面紧跟 换行 或 文本结尾
    pattern = r'(\d+)\s+(\d+)(?=\s*\n|\s*$)'
    matches = list(re.finditer(pattern, text))

    records = []
    start = 0
    for match in matches:
        record_text = text[start:match.end()]
        # 换行符替换成空格（多行合并成单行）
        record_text = record_text.replace('\n', ' ').replace('\r', ' ')
        # 合并多余空格
        record_text = re.sub(r'\s+', ' ', record_text).strip()
        if record_text:
            records.append(record_text)
        # 下一条记录的开始位置：跳过当前匹配后的空白
        start = match.end()
        while start < len(text) and text[start] in ' \t\n\r':
            start += 1

    return records


# ============================================================
# 辅助函数
# ============================================================
def _contains_chinese(s):
    """字符串是否含中文字符"""
    return bool(re.search(r'[\u4e00-\u9fff]', s))


def _has_letter_and_digit(s):
    """字符串是否同时含字母和数字"""
    return bool(re.search(r'[a-zA-Z]', s)) and bool(re.search(r'\d', s))


# ============================================================
# Step 3.4：提取图号
# ============================================================
def _extract_figure_number(tokens):
    """
    从 token 列表中提取图号。
    规则①：不含中文 + 同时含字母和数字 → 是图号
    规则②：以 LS 开头（大小写不敏感）+ 含字母和数字 → 是图号
    规则③：含中文时，在 token 内部找"不含中文+含字母数字"的子串作为图号，
            剩余部分留给名称（处理"碳管上座3397M66--01"这种粘连情况）

    返回：(图号, 去掉图号后的token列表)
    """
    for i, token in enumerate(tokens):
        # 规则①：不含中文 + 有字母 + 有数字
        if not _contains_chinese(token) and _has_letter_and_digit(token):
            return token, tokens[:i] + tokens[i + 1:]

        # 规则②：以 LS 开头
        if token.upper().startswith('LS') and _has_letter_and_digit(token):
            return token, tokens[:i] + tokens[i + 1:]

        # 规则③：含中文，在内部找不含中文的、含字母+数字的子串
        if _contains_chinese(token):
            # 找所有非中文的字母数字符号子串
            subs = re.findall(r'[a-zA-Z0-9！\-_.]+', token)
            valid_subs = [s for s in subs if _has_letter_and_digit(s)]
            if valid_subs:
                # 优先选有横杠或点的，其次选最长的
                with_dash = [s for s in valid_subs if '-' in s or '.' in s]
                if with_dash:
                    fig = max(with_dash, key=len)
                else:
                    fig = max(valid_subs, key=len)
                # 从 token 中删掉图号子串，剩余部分留给名称
                remainder = token.replace(fig, '', 1)
                new_tokens = tokens[:i] + ([remainder] if remainder else []) + tokens[i + 1:]
                return fig, new_tokens

    # 没找到图号
    return "", tokens


# ============================================================
# Step 3 + Step 4：解析单条记录
# ============================================================
def _parse_single_record(record_text, default_date, operator):
    """解析一条记录，返回填充好的 Record 对象。"""
    record = Record()
    s = record_text

    # -------------------------------------------------
    # Step 3.1：抓末尾两个纯数字 → 辅助时长、加工时间
    # -------------------------------------------------
    match = re.search(r'(\d+)\s+(\d+)$', s)
    if match:
        record.辅助时长 = match.group(1)
        record.加工时间 = match.group(2)
        record.完成时间 = str(int(match.group(1)) + int(match.group(2)))
        s = s[:match.start()].strip()
    # 如果没匹配到，说明 Step2 切分有问题，但不崩溃，继续往下走

    # -------------------------------------------------
    # Step 3.2：抓所有日期 → 日期、需求日期
    # -------------------------------------------------
    dates = re.findall(r'\d{1,2}/\d{1,2}', s)
    if len(dates) >= 2:
        record.日期 = dates[0]
        record.需求日期 = dates[1]
    elif len(dates) == 1:
        # 只有一个日期，判断位置
        pos = s.find(dates[0])
        if pos <= len(s) * 0.3:  # 在开头附近 → 输入日期
            record.日期 = dates[0]
            record.需求日期 = ""
        else:  # 在末尾附近 → 需求日期
            record.日期 = ""
            record.需求日期 = dates[0]
    else:
        record.日期 = ""
        record.需求日期 = ""
    # 从字符串中删除所有日期
    s = re.sub(r'\d{1,2}/\d{1,2}', '', s)
    s = re.sub(r'\s+', ' ', s).strip()

    # -------------------------------------------------
    # Step 3.3：抓 X件 → 需求数
    # -------------------------------------------------
    match = re.search(r'(\d+)\s*件', s)
    if match:
        record.需求数 = match.group(1)
        s = s[:match.start()] + s[match.end():]
        s = re.sub(r'\s+', ' ', s).strip()
    else:
        record.需求数 = ""

    # -------------------------------------------------
    # Step 3.4：抓图号
    # -------------------------------------------------
    tokens = s.split()
    fig, remaining_tokens = _extract_figure_number(tokens)
    record.图号 = fig
    s = ' '.join(remaining_tokens)
    s = re.sub(r'\s+', ' ', s).strip()

    # -------------------------------------------------
    # Step 3.5：跳过仅有的几个噪音词 + 纯横杠token（——表示无图号）
    # -------------------------------------------------
    config = _load_config()
    noise_words = config.get('仅有的噪音词', [])
    noise_words_lower = [w.lower() for w in noise_words]
    tokens = s.split()
    filtered = []
    for token in tokens:
        if token.lower() in noise_words_lower:
            continue
        if re.match(r'^[-—]+$', token):  # 纯横杠（—— 或 —）
            continue
        filtered.append(token)
    s = ' '.join(filtered)
    s = re.sub(r'\s+', ' ', s).strip()

    # -------------------------------------------------
    # Step 3.6：抓需求人
    # -------------------------------------------------
    name_list = config.get('需求人名录', [])
    tokens = s.split()
    record.需求人 = ""
    remaining_tokens = []

    # 第一轮：精确匹配人名库
    for token in tokens:
        if not record.需求人 and token in name_list:
            record.需求人 = token
        else:
            remaining_tokens.append(token)

    # 第二轮：人名库没匹配到 → 短中文(2-3字)优先当需求人
    # 规则：短的更像人名（"核磁"2字），长的更像产品名（"定制焊片"4字）
    if not record.需求人:
        # 先按长度排序：短的在前
        indexed_tokens = [(i, t) for i, t in enumerate(remaining_tokens)]
        indexed_tokens.sort(key=lambda x: len(x[1]))  # 按token长度排序
        for idx, token in indexed_tokens:
            if re.match(r'^[\u4e00-\u9fff]{2,6}$', token):
                record.需求人 = token
                remaining_tokens.pop(idx)
                break

    s = ' '.join(remaining_tokens)

    # -------------------------------------------------
    # Step 3.7：剩余含中文的token → 名称
    # -------------------------------------------------
    name_tokens = [t for t in s.split() if _contains_chinese(t)]
    record.名称 = ''.join(name_tokens)

    # -------------------------------------------------
    # Step 3.8：操作人员 = GUI输入框的值
    # -------------------------------------------------
    record.操作人员 = operator if operator else ""

    # -------------------------------------------------
    # Step 4：默认值填充
    # -------------------------------------------------
    if not record.日期:
        record.日期 = default_date
    if not record.需求日期:
        record.需求日期 = default_date
    if not record.操作人员 and operator:
        record.操作人员 = operator

    # 完成时间已在 Step 3.1 算好，如果辅助时长或加工时间为空则重算
    if not record.完成时间 and record.辅助时长 and record.加工时间:
        record.recompute_complete_time()

    return record


# ============================================================
# 主入口
# ============================================================
def parse_records(raw_text, default_date="", operator=""):
    """
    解析原始文本，返回 Record 列表。

    参数：
        raw_text:     用户粘贴的原始文本
        default_date: GUI顶部填的默认日期（如 "8/13"）
        operator:     GUI顶部填的操作人员（如 "沈涛"）

    返回：
        List[Record]
    """
    if not raw_text or not raw_text.strip():
        return []

    # Step 1：文本预处理
    text = _preprocess(raw_text)

    # Step 2：锚点切分
    record_texts = _split_records(text)

    # Step 3 + 4：逐条解析
    records = []
    for rt in record_texts:
        record = _parse_single_record(rt, default_date, operator)
        records.append(record)

    return records
