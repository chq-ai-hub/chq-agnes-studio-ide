# -*- coding: utf-8 -*-
"""
CHQ Agnes Studio IDE - Agnes AI API 客户端模块
封装 Agnes API 调用（images/generations, chat/completions, models）
支持 3 次重试、图片下载、User-Agent 设置
Copyright (c) 2026 Richard Chen Chenhongqiang. All Rights Reserved.
"""

import os
import time
import requests
from pathlib import Path

from config import API_BASE, DEFAULT_API_KEY, IMAGE_MODEL, CHAT_MODEL, OUTPUT_DIR


class AgnesClient:
    """Agnes AI API 客户端"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or DEFAULT_API_KEY
        self.base_url = API_BASE.rstrip("/")
        self.max_retries = 3
        self.timeout = 120
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "CHQ-Agnes-Studio-IDE/1.2.0 (Windows; DesktopApp)",
        }

    def _request(self, method: str, endpoint: str, **kwargs) -> dict:
        """带重试机制的 HTTP 请求"""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        last_error = None

        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.request(
                    method,
                    url,
                    headers=self.headers,
                    timeout=self.timeout,
                    **kwargs
                )
                response.raise_for_status()
                return response.json()
            except Exception as e:
                last_error = e
                if attempt < self.max_retries:
                    time.sleep(2 ** attempt)  # 指数退避
                else:
                    break

        raise Exception(f"请求失败（已重试{self.max_retries}次）: {last_error}")

    def text_to_image(self, prompt: str, size: str = "1024x1024", n: int = 1) -> list:
        """
        文生图 - POST /images/generations
        :return: 图片 URL 列表
        """
        payload = {
            "model": IMAGE_MODEL,
            "prompt": prompt,
            "n": n,
            "size": size,
        }
        data = self._request("POST", "/images/generations", json=payload)
        return [item["url"] for item in data.get("data", [])]

    def chat(self, message: str, system_prompt: str = None) -> str:
        """
        AI 对话 - POST /chat/completions
        :return: AI 回复文本
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": message})

        payload = {
            "model": CHAT_MODEL,
            "messages": messages,
        }
        data = self._request("POST", "/chat/completions", json=payload)
        return data["choices"][0]["message"]["content"]

    def list_models(self) -> list:
        """
        模型列表 - GET /models
        :return: 模型信息列表
        """
        data = self._request("GET", "/models")
        return data.get("data", [])

    def download_image(self, url: str, filename: str = None) -> str:
        """
        下载生成的图片到本地
        :return: 本地文件路径
        """
        if filename is None:
            filename = f"agnes_{int(time.time())}.png"

        filepath = OUTPUT_DIR / filename

        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.get(
                    url,
                    headers={"User-Agent": self.headers["User-Agent"]},
                    timeout=self.timeout
                )
                response.raise_for_status()
                with open(filepath, "wb") as f:
                    f.write(response.content)
                return str(filepath)
            except Exception as e:
                if attempt < self.max_retries:
                    time.sleep(2)
                else:
                    raise Exception(f"图片下载失败（已重试{self.max_retries}次）: {e}")

    def batch_text_to_image(self, prompt: str, size: str = "1024x1024", count: int = 4) -> list:
        """
        批量文生图
        :return: 结果列表，每项为 {"success": bool, "url": str or None, "error": str or None}
        """
        results = []
        for i in range(count):
            try:
                urls = self.text_to_image(prompt, size, n=1)
                results.append({
                    "success": True,
                    "url": urls[0] if urls else None,
                    "error": None
                })
            except Exception as e:
                results.append({
                    "success": False,
                    "url": None,
                    "error": str(e)
                })
        return results
