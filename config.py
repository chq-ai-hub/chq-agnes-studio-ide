# -*- coding: utf-8 -*-
"""
CHQ Agnes Studio IDE - 配置管理模块 v2.0.0
管理版本、版权、API 配置、模型、视频参数等信息
Copyright (c) 2026 Richard Chen Chenhongqiang. All Rights Reserved.
"""

import os
from pathlib import Path

# ============================================================
# 品牌信息
# ============================================================
APP_NAME = "CHQ Agnes Studio IDE"
APP_VERSION = "v2.0.0"
APP_VERSION_NUM = "2.0.0"
COMPANY_NAME = "CHQ Technologies Inc."
COPYRIGHT = "(c) 2026 Richard Chen Chenhongqiang. All Rights Reserved."

# ============================================================
# Agnes AI API 配置
# ============================================================
API_BASE = "https://apihub.agnes-ai.com/v1"
VIDEO_POLL_BASE = "https://apihub.agnes-ai.com/agnesapi"

API_KEYS = [
    {"name": "Agnes AI-chenhongqiang", "key": "sk-JT0XkzYm5gRzUU9MfAQSS02Qfn9XHXNgPHrMFGvJVZ7wxRmQ"},
    {"name": "Agnes AI-hongqiang.chen", "key": "sk-ZTwz7c1uwUleQJLezJc6ruxjJURBf0r7Tz3LOlP7ezI2XyFy"},
]

DEFAULT_API_KEY = API_KEYS[0]["key"]

# ============================================================
# 模型配置
# ============================================================
IMAGE_MODEL = "agnes-image-2.1-flash"
VIDEO_MODEL = "agnes-video-v2.0"
CHAT_MODEL = "agnes-2.0-flash"

# ============================================================
# 图片生成参数
# ============================================================
IMAGE_SIZES = [
    ("1K", "1K"),
    ("2K (推荐)", "2K"),
    ("4K", "4K"),
]

IMAGE_RATIOS = [
    ("1:1 正方形", "1:1"),
    ("16:9 横屏", "16:9"),
    ("9:16 竖屏", "9:16"),
    ("4:3 横屏", "4:3"),
    ("3:4 竖屏", "3:4"),
    ("3:2 横屏", "3:2"),
    ("2:3 竖屏", "2:3"),
]

DEFAULT_IMAGE_SIZE = "2K"
DEFAULT_IMAGE_RATIO = "16:9"

# ============================================================
# 视频生成参数
# ============================================================
# 分辨率预设 (名称, 宽, 高)
VIDEO_RESOLUTIONS = [
    ("1152x768 (3:2 默认)", 1152, 768),
    ("768x1152 (2:3 竖屏)", 768, 1152),
    ("1280x720 (16:9 HD)", 1280, 720),
    ("720x1280 (9:16 竖屏)", 720, 1280),
    ("1920x1080 (16:9 FHD)", 1920, 1080),
    ("1080x1920 (9:16 竖屏FHD)", 1080, 1920),
]

# num_frames 必须是 8n+1
# 常用帧数 (帧数, 24fps时长描述)
VIDEO_NUM_FRAMES = [
    ("49 帧 (~2秒)", 49),
    ("73 帧 (~3秒)", 73),
    ("97 帧 (~4秒)", 97),
    ("121 帧 (~5秒 推荐)", 121),
    ("145 帧 (~6秒)", 145),
    ("169 帧 (~7秒)", 169),
    ("193 帧 (~8秒)", 193),
]

VIDEO_FRAME_RATES = [24, 30]

DEFAULT_VIDEO_WIDTH = 1152
DEFAULT_VIDEO_HEIGHT = 768
DEFAULT_VIDEO_NUM_FRAMES = 121
DEFAULT_VIDEO_FRAME_RATE = 24

# 视频轮询配置
VIDEO_POLL_INTERVAL = 10       # 每10秒轮询一次
VIDEO_POLL_MAX_ATTEMPTS = 60   # 最多轮询60次 (10分钟)

# ============================================================
# 请求配置
# ============================================================
MAX_RETRIES = 3
RETRY_BACKOFF_BASE = 2         # 指数退避基数
REQUEST_TIMEOUT = 120           # 普通请求超时(秒)
VIDEO_REQUEST_TIMEOUT = 300     # 视频请求超时(秒)

USER_AGENT = "CHQ-Agnes-Studio-IDE/2.0.0 (Windows; DesktopApp; CHQ-Technologies)"

# ============================================================
# 路径配置
# ============================================================
PROJECT_ROOT = Path(__file__).parent
OUTPUT_DIR = PROJECT_ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)


def get_welcome_message() -> str:
    """获取欢迎信息"""
    return (
        f"{'=' * 55}\n"
        f"  {APP_NAME} {APP_VERSION}\n"
        f"  {COMPANY_NAME}\n"
        f"  {COPYRIGHT}\n"
        f"{'=' * 55}\n"
        f"  功能模块:\n"
        f"    1. 文生图 (agnes-image-2.1-flash)\n"
        f"    2. 图生图 (extra_body image)\n"
        f"    3. 文生视频 (agnes-video-v2.0 异步轮询)\n"
        f"    4. 图生视频 (image -> video)\n"
        f"    5. 多图关键帧动画\n"
        f"    6. AI 故事编剧 (agnes-2.0-flash)\n"
        f"    7. 故事视频生成\n"
        f"{'=' * 55}\n"
    )
