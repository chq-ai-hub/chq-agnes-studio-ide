# -*- coding: utf-8 -*-
"""
CHQ Agnes Studio IDE - 配置管理模块
管理 API Key、默认参数等配置信息
Copyright © 2026 Richard Chen Chenhongqiang. All Rights Reserved.
"""

import base64
import json
import os
from pathlib import Path

# ============================================================
# 品牌信息
# ============================================================
APP_NAME = "CHQ Agnes Studio IDE"
APP_VERSION = "v1.0.0"
COMPANY_NAME = "CHQ Technologies Inc."
COPYRIGHT = "© 2026 Richard Chen Chenhongqiang. All Rights Reserved."

# ============================================================
# API 配置
# ============================================================
API_BASE_URL = "https://api.agnes-ai.com/v1"

# 预设 API Key（标识信息）
PRESET_API_KEYS = {
    "Agnes AI-chenhongqiang": "sk-JT0XkzYm5gRzUU9MfAQSS02Qfn9XHXNgPHrMFGvJVZ7wxRmQ",
    "Agnes AI-hongqiang.chen": "sk-ZTwz7c1uwUleQJLezJc6ruxjJURBf0r7Tz3LOlP7ezI2XyFy",
}

# ============================================================
# 默认生成参数
# ============================================================
DEFAULT_PARAMS = {
    # 文生图默认参数
    "text2img": {
        "size": "1024x1024",
        "quality": "standard",
        "style": "natural",
        "n": 1,
    },
    # 图生图默认参数
    "img2img": {
        "size": "1024x1024",
        "strength": 0.7,
        "style": "natural",
        "n": 1,
    },
    # 文生视频默认参数
    "text2video": {
        "duration": 10,
        "resolution": "1080p",
        "fps": 24,
        "audio_prompt": "",
    },
    # 图生视频默认参数
    "img2video": {
        "duration": 10,
        "resolution": "1080p",
        "fps": 24,
        "motion_strength": 0.5,
    },
    # 多图关键帧动画默认参数
    "keyframe": {
        "duration": 10,
        "resolution": "1080p",
        "fps": 24,
        "transition_style": "smooth",
    },
}

# 可选尺寸列表
IMAGE_SIZES = ["512x512", "768x768", "1024x1024", "1024x1792", "1792x1024", "1152x896", "896x1152"]

# 可选视频分辨率
VIDEO_RESOLUTIONS = ["720p", "1080p", "2k", "4k"]

# 可选视频时长
VIDEO_DURATIONS = [5, 10, 15, 20, 30]

# 可选帧率
VIDEO_FPS = [24, 30, 60]

# 可选风格
IMAGE_STYLES = ["natural", "vivid", "anime", "digital-art", "cinematic", "photographic"]

# ============================================================
# 路径配置
# ============================================================
# 项目根目录
PROJECT_ROOT = Path(__file__).parent

# 配置文件路径
CONFIG_FILE = PROJECT_ROOT / "config.json"

# 输出目录
OUTPUT_DIR = PROJECT_ROOT / "output"

# 历史记录文件
HISTORY_FILE = PROJECT_ROOT / "history.json"

# 确保输出目录存在
OUTPUT_DIR.mkdir(exist_ok=True)


def encode_key(api_key: str) -> str:
    """简单 Base64 编码 API Key"""
    return base64.b64encode(api_key.encode("utf-8")).decode("utf-8")


def decode_key(encoded_key: str) -> str:
    """Base64 解码 API Key"""
    return base64.b64decode(encoded_key.encode("utf-8")).decode("utf-8")


def load_config() -> dict:
    """
    从配置文件加载配置
    返回包含所有配置项的字典
    """
    default_config = {
        "active_api_key": "",
        "active_api_key_label": "Agnes AI-chenhongqiang",
        "custom_api_keys": {},
        "last_params": {},
    }

    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
            # 合并默认配置
            default_config.update(saved)
            # 解码保存的 API Key
            if default_config.get("active_api_key"):
                try:
                    default_config["active_api_key"] = decode_key(default_config["active_api_key"])
                except Exception:
                    pass
        except (json.JSONDecodeError, IOError):
            pass

    return default_config


def save_config(config: dict) -> None:
    """
    保存配置到文件
    API Key 会被 Base64 编码后保存
    """
    config_to_save = config.copy()
    # 编码 API Key
    if config_to_save.get("active_api_key"):
        try:
            config_to_save["active_api_key"] = encode_key(config_to_save["active_api_key"])
        except Exception:
            pass
    # 编码自定义 Key
    if "custom_api_keys" in config_to_save:
        encoded_custom = {}
        for label, key in config_to_save["custom_api_keys"].items():
            try:
                encoded_custom[label] = encode_key(key)
            except Exception:
                encoded_custom[label] = key
        config_to_save["custom_api_keys"] = encoded_custom

    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config_to_save, f, ensure_ascii=False, indent=2)
    except IOError as e:
        print(f"[警告] 保存配置文件失败: {e}")


def get_all_api_keys() -> dict:
    """
    获取所有可用的 API Key（预设 + 自定义）
    返回 {标签: Key} 字典
    """
    config = load_config()
    all_keys = dict(PRESET_API_KEYS)
    # 加载自定义 Key
    if "custom_api_keys" in config:
        for label, encoded_key in config["custom_api_keys"].items():
            try:
                all_keys[label] = decode_key(encoded_key) if encoded_key else ""
            except Exception:
                all_keys[label] = encoded_key
    return all_keys


def get_active_api_key() -> str:
    """获取当前活跃的 API Key"""
    config = load_config()
    key = config.get("active_api_key", "")
    if not key:
        # 使用第一个预设 Key
        first_key = list(PRESET_API_KEYS.values())[0]
        config["active_api_key"] = first_key
        config["active_api_key_label"] = list(PRESET_API_KEYS.keys())[0]
        save_config(config)
        return first_key
    return key


def set_active_api_key(label: str, key: str = None) -> None:
    """设置当前活跃的 API Key"""
    config = load_config()
    if key is None:
        # 从预设或自定义中查找
        all_keys = get_all_api_keys()
        key = all_keys.get(label, "")
    config["active_api_key"] = key
    config["active_api_key_label"] = label
    save_config(config)


def get_default_params(module: str) -> dict:
    """获取指定模块的默认参数"""
    return DEFAULT_PARAMS.get(module, {}).copy()


def save_last_params(module: str, params: dict) -> None:
    """保存上次使用的参数"""
    config = load_config()
    if "last_params" not in config:
        config["last_params"] = {}
    config["last_params"][module] = params
    save_config(config)


def get_last_params(module: str) -> dict:
    """获取上次使用的参数"""
    config = load_config()
    last = config.get("last_params", {}).get(module, {})
    default = get_default_params(module)
    default.update(last)
    return default


def get_welcome_message() -> str:
    """获取欢迎信息"""
    return (
        f"欢迎使用 {APP_NAME} {APP_VERSION}\n"
        f"{COMPANY_NAME}\n"
        f"{COPYRIGHT}\n"
        f"{'=' * 40}\n"
        f"本程序基于 Agnes AI API 提供 AI 图像与视频生成能力。\n"
        f"支持功能：文生图、图生图、文生视频、图生视频、多图关键帧动画\n"
    )
