# -*- coding: utf-8 -*-
"""
CHQ Agnes Studio IDE - 配置管理模块
管理版本、版权、API 配置等信息
Copyright (c) 2026 Richard Chen Chenhongqiang. All Rights Reserved.
"""

import os
from pathlib import Path

# ============================================================
# 品牌信息
# ============================================================
APP_NAME = "CHQ Agnes Studio IDE"
APP_VERSION = "v1.2.0"
COMPANY_NAME = "CHQ Technologies Inc."
COPYRIGHT = "(c) 2026 Richard Chen Chenhongqiang. All Rights Reserved."

# ============================================================
# Agnes AI API 配置
# ============================================================
API_BASE = "https://apihub.agnes-ai.com/v1"
API_KEYS = [
    {"name": "Agnes AI-chenhongqiang", "key": "sk-JT0XkzYm5gRzUU9MfAQSS02Qfn9XHXNgPHrMFGvJVZ7wxRmQ"},
    {"name": "Agnes AI-hongqiang.chen", "key": "sk-ZTwz7c1uwUleQJLezJc6ruxjJURBf0r7Tz3LOlP7ezI2XyFy"},
]

# 默认使用第一个 Key
DEFAULT_API_KEY = API_KEYS[0]["key"]

# 可用模型
IMAGE_MODEL = "agnes-image-2.1-flash"
CHAT_MODEL = "agnes-2.0-flash"

# ============================================================
# 默认生成参数
# ============================================================
DEFAULT_PARAMS = {
    "size": "1024x1024",
    "n": 1,
}

# 可选尺寸列表 (显示名, size 字符串)
IMAGE_SIZES = [
    ("512 x 512", "512x512"),
    ("768 x 768", "768x768"),
    ("1024 x 1024", "1024x1024"),
    ("1024 x 1792", "1024x1792"),
    ("1792 x 1024", "1792x1024"),
    ("1280 x 720 (HD)", "1280x720"),
    ("1920 x 1080 (FHD)", "1920x1080"),
]

# 批量生成限制
BATCH_MIN_COUNT = 1
BATCH_MAX_COUNT = 16
BATCH_DEFAULT_COUNT = 4

# ============================================================
# 路径配置
# ============================================================
PROJECT_ROOT = Path(__file__).parent
OUTPUT_DIR = PROJECT_ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)


def get_welcome_message() -> str:
    """获取欢迎信息"""
    return (
        f"欢迎使用 {APP_NAME} {APP_VERSION}\n"
        f"{COMPANY_NAME}\n"
        f"{COPYRIGHT}\n"
        f"{'=' * 40}\n"
        f"本程序基于 Agnes AI API 提供 AI 图像生成与对话能力。\n"
        f"支持功能：文生图、AI 对话、图生图(Canvas 降级)、批量文生图、模型信息\n"
    )
