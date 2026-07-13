# -*- coding: utf-8 -*-
"""
CHQ Agnes Studio IDE - 工具函数模块
历史记录管理、文件管理等
Copyright © 2026 Richard Chen Chenhongqiang. All Rights Reserved.
"""

import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

from config import HISTORY_FILE, OUTPUT_DIR


# ============================================================
# 历史记录管理
# ============================================================

def load_history() -> list:
    """
    加载生成历史记录
    返回历史记录列表，每条记录包含模块、参数、结果、时间等信息
    """
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"[警告] 加载历史记录失败: {e}")
    return []


def save_history(history: list) -> None:
    """
    保存历史记录到文件
    最多保留最近 200 条记录
    """
    # 只保留最近 200 条
    history = history[-200:]
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except IOError as e:
        print(f"[警告] 保存历史记录失败: {e}")


def add_history_record(
    module: str,
    prompt: str,
    params: dict,
    result_files: list,
    status: str = "success",
    error_msg: str = "",
) -> dict:
    """
    添加一条历史记录
    :param module: 功能模块名称
    :param prompt: 使用的提示词
    :param params: 使用的参数
    :param result_files: 生成的文件列表
    :param status: 状态 (success/error)
    :param error_msg: 错误信息
    :return: 新增的记录
    """
    history = load_history()

    record = {
        "id": int(time.time() * 1000),
        "module": module,
        "module_display": get_module_display_name(module),
        "prompt": prompt[:500],  # 截断过长的提示词
        "params": params,
        "result_files": result_files,
        "status": status,
        "error_msg": error_msg[:300] if error_msg else "",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    history.append(record)
    save_history(history)
    return record


def clear_history() -> bool:
    """清空历史记录"""
    try:
        if HISTORY_FILE.exists():
            HISTORY_FILE.unlink()
        return True
    except Exception as e:
        print(f"[警告] 清空历史记录失败: {e}")
        return False


def get_module_display_name(module: str) -> str:
    """获取模块的中文名称"""
    names = {
        "text2img": "文生图",
        "img2img": "图生图",
        "text2video": "文生视频",
        "img2video": "图生视频",
        "keyframe": "多图关键帧动画",
    }
    return names.get(module, module)


def format_history_for_display(history: list, module_filter: str = None) -> list:
    """
    格式化历史记录用于界面显示
    :param history: 历史记录列表
    :param module_filter: 模块过滤（可选）
    :return: 格式化后的列表
    """
    display_list = []

    for record in reversed(history):  # 最新的在前
        if module_filter and record.get("module") != module_filter:
            continue

        status_icon = "✓" if record["status"] == "success" else "✗"
        files_info = record.get("result_files", [])
        files_str = ", ".join(Path(f).name for f in files_info) if files_info else "无文件"

        line = (
            f"[{status_icon}] {record['created_at']} | "
            f"{record.get('module_display', record['module'])} | "
            f"{record['prompt'][:80]}{'...' if len(record['prompt']) > 80 else ''} | "
            f"文件: {files_str}"
        )
        display_list.append(line)

    return display_list


# ============================================================
# 文件管理
# ============================================================

def get_output_files(file_type: str = None) -> list:
    """
    获取输出目录中的文件列表
    :param file_type: 文件类型过滤 (image/video/all)
    :return: 文件路径列表
    """
    if not OUTPUT_DIR.exists():
        return []

    image_exts = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
    video_exts = {".mp4", ".webm", ".avi", ".mov"}

    files = []
    for f in OUTPUT_DIR.iterdir():
        if f.is_file():
            if file_type == "image" and f.suffix.lower() in image_exts:
                files.append(str(f))
            elif file_type == "video" and f.suffix.lower() in video_exts:
                files.append(str(f))
            elif file_type is None or file_type == "all":
                if f.suffix.lower() in image_exts or f.suffix.lower() in video_exts:
                    files.append(str(f))

    return sorted(files, key=os.path.getmtime, reverse=True)


def clean_output_dir(keep_count: int = 50) -> int:
    """
    清理输出目录，保留最近的 N 个文件
    :param keep_count: 保留文件数量
    :return: 删除的文件数
    """
    files = get_output_files("all")
    deleted = 0

    if len(files) > keep_count:
        for f_path in files[keep_count:]:
            try:
                Path(f_path).unlink()
                deleted += 1
            except Exception:
                pass

    return deleted


def generate_output_filename(prefix: str, extension: str) -> str:
    """
    生成输出文件名
    :param prefix: 文件名前缀
    :param extension: 文件扩展名
    :return: 完整文件路径
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{prefix}_{timestamp}.{extension.lstrip('.')}"
    return str(OUTPUT_DIR / filename)


def get_file_size_str(file_path: str) -> str:
    """获取文件大小的可读字符串"""
    try:
        size = os.path.getsize(file_path)
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        else:
            return f"{size / (1024 * 1024):.1f} MB"
    except Exception:
        return "未知"


# ============================================================
# 提示词工具
# ============================================================

def truncate_prompt(prompt: str, max_length: int = 2000) -> str:
    """截断过长的提示词"""
    if len(prompt) <= max_length:
        return prompt
    return prompt[:max_length] + "... (已截断)"


def estimate_tokens(text: str) -> int:
    """粗略估算文本的 token 数量"""
    # 简单估算：英文约 4 字符/token，中文约 1.5 字符/token
    chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
    other_chars = len(text) - chinese_chars
    return int(chinese_chars / 1.5 + other_chars / 4)
