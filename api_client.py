# -*- coding: utf-8 -*-
"""
CHQ Agnes Studio IDE - Pollinations API 客户端模块
封装 Pollinations.ai 所有调用，支持图片上传代理
Copyright © 2026 Richard Chen Chenhongqiang. All Rights Reserved.
"""

import os
import base64
import urllib.parse
import tempfile
import requests
from pathlib import Path

from config import POLLINATIONS_IMAGE_API, POLLINATIONS_TIMEOUT


class PollinationsClient:
    """Pollinations.ai API 客户端"""

    def __init__(self):
        self.timeout = POLLINATIONS_TIMEOUT
        self.max_retries = 3

    def _build_url(self, prompt: str, width: int, height: int, seed: int, **extra) -> str:
        """构建 Pollinations API URL"""
        encoded_prompt = urllib.parse.quote(prompt)
        url = (
            f"{POLLINATIONS_IMAGE_API}{encoded_prompt}"
            f"?width={width}&height={height}&seed={seed}&nologo=true"
        )
        for key, value in extra.items():
            if value is not None:
                url += f"&{key}={urllib.parse.quote(str(value))}"
        return url

    def text_to_image(self, prompt: str, width: int = 1024, height: int = 1024, seed: int = 42) -> bytes:
        """文生图 - 返回图片二进制数据"""
        url = self._build_url(prompt, width, height, seed)
        last_error = None
        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.get(url, timeout=self.timeout)
                response.raise_for_status()
                return response.content
            except Exception as e:
                last_error = e
                if attempt < self.max_retries:
                    import time
                    time.sleep(2)
        raise Exception(f"文生图请求失败（已重试{self.max_retries}次）: {last_error}")

    def text_to_gif(self, prompt: str, width: int = 512, height: int = 512, seed: int = 42) -> bytes:
        """文生 GIF - 返回 GIF 二进制数据"""
        url = self._build_url(prompt, width, height, seed, format="gif")
        last_error = None
        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.get(url, timeout=self.timeout)
                response.raise_for_status()
                return response.content
            except Exception as e:
                last_error = e
                if attempt < self.max_retries:
                    import time
                    time.sleep(2)
        raise Exception(f"文生GIF请求失败（已重试{self.max_retries}次）: {last_error}")

    def upload_image_to_0x0st(self, image_path: str) -> str:
        """
        上传图片到 0x0.st 获取临时公开 URL
        0x0.st 是一个匿名文件托管服务，无需 API Key
        """
        try:
            with open(image_path, "rb") as f:
                response = requests.post(
                    "https://0x0.st",
                    files={"file": f},
                    timeout=60,
                )
            response.raise_for_status()
            url = response.text.strip()
            if url.startswith("http"):
                return url
            raise Exception(f"上传返回无效 URL: {url[:200]}")
        except requests.exceptions.ConnectionError:
            raise Exception("无法连接到 0x0.st 上传服务，请检查网络")
        except Exception as e:
            raise Exception(f"图片上传失败: {e}")

    def image_to_image(
        self,
        image_path: str,
        prompt: str = "",
        width: int = 1024,
        height: int = 1024,
        seed: int = 42,
    ) -> bytes:
        """图生图 - 上传参考图到临时托管，再调用 Pollinations"""
        # 1. 上传图片获取公开 URL
        public_url = self.upload_image_to_0x0st(image_path)

        # 2. 调用 Pollinations 图生图
        use_prompt = prompt if prompt.strip() else "enhance quality, detailed, high resolution"
        url = self._build_url(use_prompt, width, height, seed, image=public_url)

        last_error = None
        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.get(url, timeout=self.timeout)
                response.raise_for_status()
                return response.content
            except Exception as e:
                last_error = e
                if attempt < self.max_retries:
                    import time
                    time.sleep(2)
        raise Exception(f"图生图请求失败（已重试{self.max_retries}次）: {last_error}")

    def image_to_gif(
        self,
        image_path: str,
        prompt: str = "",
        width: int = 512,
        height: int = 512,
        seed: int = 42,
    ) -> bytes:
        """图生 GIF - 上传参考图到临时托管，再调用 Pollinations"""
        public_url = self.upload_image_to_0x0st(image_path)
        use_prompt = prompt if prompt.strip() else "animated, motion, looping"
        url = self._build_url(use_prompt, width, height, seed, format="gif", image=public_url)

        last_error = None
        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.get(url, timeout=self.timeout)
                response.raise_for_status()
                return response.content
            except Exception as e:
                last_error = e
                if attempt < self.max_retries:
                    import time
                    time.sleep(2)
        raise Exception(f"图生GIF请求失败（已重试{self.max_retries}次）: {last_error}")

    def batch_generate(
        self,
        prompt: str,
        count: int,
        width: int,
        height: int,
        start_seed: int = 42,
    ) -> list:
        """
        批量生成图片
        返回列表，每个元素为 {"success": bool, "data": bytes or None, "seed": int, "error": str or None}
        """
        results = []
        for i in range(count):
            seed = start_seed + i
            try:
                data = self.text_to_image(prompt, width, height, seed)
                results.append({"success": True, "data": data, "seed": seed, "error": None})
            except Exception as e:
                results.append({"success": False, "data": None, "seed": seed, "error": str(e)})
        return results


def save_base64_to_temp(base64_data: str, suffix: str = ".png") -> str:
    """
    将 base64 图片数据保存到临时文件
    :param base64_data: 可能包含 data URI 前缀的 base64 字符串
    :param suffix: 文件后缀
    :return: 临时文件路径
    """
    # 去除 data URI 前缀，如 data:image/png;base64,
    if "," in base64_data:
        base64_data = base64_data.split(",")[1]
    data = base64.b64decode(base64_data)
    fd, path = tempfile.mkstemp(suffix=suffix, prefix="agnes_")
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    return path
