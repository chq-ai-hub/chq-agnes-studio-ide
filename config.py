# -*- coding: utf-8 -*-
"""
CHQ Agnes Studio IDE - 配置管理模块
管理版本、版权、默认参数等配置信息
Copyright © 2026 Richard Chen Chenhongqiang. All Rights Reserved.
"""

import os
from pathlib import Path

# ============================================================
# 品牌信息
# ============================================================
APP_NAME = "CHQ Agnes Studio IDE"
APP_VERSION = "v1.1.0"
COMPANY_NAME = "CHQ Technologies Inc."
COPYRIGHT = "© 2026 Richard Chen Chenhongqiang. All Rights Reserved."

# ============================================================
# Pollinations API 配置
# ============================================================
POLLINATIONS_IMAGE_API = "https://image.pollinations.ai/prompt/"
POLLINATIONS_TIMEOUT = 120  # 秒

# ============================================================
# 默认生成参数
# ============================================================
DEFAULT_PARAMS = {
    "width": 1024,
    "height": 1024,
    "seed": 42,
}

# 可选尺寸列表 (显示名, width, height)
IMAGE_SIZES = [
    ("512 x 512", 512, 512),
    ("768 x 768", 768, 768),
    ("1024 x 1024", 1024, 1024),
    ("1024 x 1792", 1024, 1792),
    ("1792 x 1024", 1792, 1024),
    ("1280 x 720 (HD)", 1280, 720),
    ("1920 x 1080 (FHD)", 1920, 1080),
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
        f"本程序基于 Pollinations.ai 免费 API 提供 AI 图像生成能力。\n"
        f"支持功能：文生图、图生图、文生 GIF、图生 GIF、批量生成\n"
        f"无需 API Key，开箱即用！\n"
    )
