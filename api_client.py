# -*- coding: utf-8 -*-
"""
CHQ Agnes Studio IDE - Agnes AI API 客户端模块 v2.0.0
封装全部 Agnes API 调用:
  - 文生图 (images/generations)
  - 图生图 (images/generations + extra_body)
  - 文生视频 (videos 异步 + 轮询)
  - 图生视频 (videos + image)
  - AI 对话 (chat/completions)
  - AI 故事编剧 (chat/completions + 结构化输出)
  - 文件下载
支持 3 次重试、指数退避、User-Agent 头、异步轮询
Copyright (c) 2026 Richard Chen Chenhongqiang. All Rights Reserved.
"""

import os
import time
import json
import requests
from pathlib import Path

from config import (
    API_BASE,
    VIDEO_POLL_BASE,
    DEFAULT_API_KEY,
    IMAGE_MODEL,
    VIDEO_MODEL,
    CHAT_MODEL,
    MAX_RETRIES,
    RETRY_BACKOFF_BASE,
    REQUEST_TIMEOUT,
    VIDEO_REQUEST_TIMEOUT,
    VIDEO_POLL_INTERVAL,
    VIDEO_POLL_MAX_ATTEMPTS,
    USER_AGENT,
    OUTPUT_DIR,
)


class AgnesClient:
    """Agnes AI API 客户端 - 封装全部 API 调用"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or DEFAULT_API_KEY
        self.base_url = API_BASE.rstrip("/")
        self.poll_base_url = VIDEO_POLL_BASE.rstrip("/")
        self.max_retries = MAX_RETRIES
        self.timeout = REQUEST_TIMEOUT
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        }

    # ============================================================
    # 内部请求方法
    # ============================================================

    def _request(self, method: str, url: str, timeout: int = None,
                 is_json: bool = True, **kwargs) -> dict:
        """
        带重试机制的 HTTP 请求
        - 3 次重试，指数退避 (2^attempt 秒)
        - 自动添加认证头和 User-Agent
        """
        _timeout = timeout or self.timeout
        last_error = None

        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.request(
                    method,
                    url,
                    headers=self.headers,
                    timeout=_timeout,
                    **kwargs
                )
                response.raise_for_status()
                if is_json:
                    return response.json()
                else:
                    return response
            except requests.exceptions.HTTPError as e:
                status_code = e.response.status_code if e.response is not None else 0
                # 401/403 不重试
                if status_code in (401, 403):
                    raise Exception(f"认证失败 (HTTP {status_code})，请检查 API Key")
                last_error = e
            except requests.exceptions.ConnectionError as e:
                last_error = e
            except requests.exceptions.Timeout as e:
                last_error = e
            except Exception as e:
                last_error = e

            if attempt < self.max_retries:
                wait = RETRY_BACKOFF_BASE ** attempt
                time.sleep(wait)
            else:
                break

        raise Exception(f"请求失败（已重试 {self.max_retries} 次）: {last_error}")

    def _get(self, url: str, params: dict = None, timeout: int = None) -> dict:
        """GET 请求"""
        return self._request("GET", url, params=params, timeout=timeout)

    def _post(self, url: str, payload: dict, timeout: int = None) -> dict:
        """POST 请求 (JSON)"""
        return self._request("POST", url, json=payload, timeout=timeout)

    # ============================================================
    # 1. 文生图
    # ============================================================

    def text_to_image(self, prompt: str, size: str = "2K",
                      ratio: str = "16:9") -> list:
        """
        文生图 - POST /v1/images/generations
        :param prompt: 提示词
        :param size: 分辨率档位 (1K / 2K / 4K)
        :param ratio: 宽高比 (16:9 / 9:16 / 1:1 等)
        :return: 图片 URL 列表
        """
        payload = {
            "model": IMAGE_MODEL,
            "prompt": prompt,
            "size": size,
            "ratio": ratio,
        }
        data = self._post(f"{self.base_url}/images/generations", payload)
        urls = []
        for item in data.get("data", []):
            if "url" in item:
                urls.append(item["url"])
            elif "b64_json" in item:
                urls.append(f"data:image/png;base64,{item['b64_json']}")
        return urls

    # ============================================================
    # 2. 图生图
    # ============================================================

    def image_to_image(self, prompt: str, image_url: str,
                       size: str = "2K", ratio: str = "16:9") -> list:
        """
        图生图 - POST /v1/images/generations (带 extra_body)
        :param prompt: 提示词
        :param image_url: 参考图片 URL
        :param size: 分辨率档位
        :param ratio: 宽高比
        :return: 图片 URL 列表
        """
        payload = {
            "model": IMAGE_MODEL,
            "prompt": prompt,
            "size": size,
            "ratio": ratio,
            "extra_body": {
                "image": [image_url],
                "response_format": "url",
            },
        }
        data = self._post(f"{self.base_url}/images/generations", payload)
        urls = []
        for item in data.get("data", []):
            if "url" in item:
                urls.append(item["url"])
            elif "b64_json" in item:
                urls.append(f"data:image/png;base64,{item['b64_json']}")
        return urls

    # ============================================================
    # 3. 文生视频 (异步)
    # ============================================================

    def text_to_video(self, prompt: str, width: int = 1152, height: int = 768,
                      num_frames: int = 121, frame_rate: int = 24) -> str:
        """
        文生视频 - POST /v1/videos (异步)
        :return: 任务 ID (task_id)
        """
        # 验证 num_frames = 8n + 1
        if (num_frames - 1) % 8 != 0:
            raise ValueError(f"num_frames 必须是 8n+1，当前值 {num_frames} 不合法")

        payload = {
            "model": VIDEO_MODEL,
            "prompt": prompt,
            "width": width,
            "height": height,
            "num_frames": num_frames,
            "frame_rate": frame_rate,
        }
        data = self._post(f"{self.base_url}/videos", payload,
                          timeout=VIDEO_REQUEST_TIMEOUT)

        # 提取 task_id
        task_id = data.get("task_id") or data.get("id") or data.get("video_id")
        if not task_id and isinstance(data, str):
            task_id = data.strip().strip('"')
        if not task_id:
            task_id = data.get("data", {}).get("task_id") if isinstance(data.get("data"), dict) else None
        if not task_id:
            raise Exception(f"未获取到任务 ID，API 返回: {data}")
        return task_id

    # ============================================================
    # 4. 图生视频
    # ============================================================

    def image_to_video(self, prompt: str, image_url: str,
                       width: int = 1152, height: int = 768,
                       num_frames: int = 121, frame_rate: int = 24) -> str:
        """
        图生视频 - POST /v1/videos (带 image 字段，异步)
        :return: 任务 ID (task_id)
        """
        if (num_frames - 1) % 8 != 0:
            raise ValueError(f"num_frames 必须是 8n+1，当前值 {num_frames} 不合法")

        payload = {
            "model": VIDEO_MODEL,
            "prompt": prompt,
            "image": image_url,
            "width": width,
            "height": height,
            "num_frames": num_frames,
            "frame_rate": frame_rate,
        }
        data = self._post(f"{self.base_url}/videos", payload,
                          timeout=VIDEO_REQUEST_TIMEOUT)

        task_id = data.get("task_id") or data.get("id") or data.get("video_id")
        if not task_id and isinstance(data, str):
            task_id = data.strip().strip('"')
        if not task_id:
            task_id = data.get("data", {}).get("task_id") if isinstance(data.get("data"), dict) else None
        if not task_id:
            raise Exception(f"未获取到任务 ID，API 返回: {data}")
        return task_id

    # ============================================================
    # 视频状态轮询
    # ============================================================

    def get_video_status(self, task_id: str) -> dict:
        """
        查询视频生成状态 - GET /agnesapi?video_id=task_xxx
        :return: {
            "status": "processing" | "completed" | "failed",
            "url": str or None,
            "progress": int,
            "raw": dict
        }
        """
        params = {"video_id": task_id}
        data = self._get(f"{self.poll_base_url}", params=params,
                         timeout=REQUEST_TIMEOUT)

        # 解析状态
        status_raw = str(data.get("status", data.get("state", ""))).lower()
        video_url = data.get("url") or data.get("video_url") or data.get("video")
        progress = data.get("progress", 0)

        # 判断完成状态
        if video_url:
            status = "completed"
        elif "fail" in status_raw or "error" in status_raw:
            status = "failed"
        elif "success" in status_raw or "complete" in status_raw or "done" in status_raw:
            status = "completed"
            video_url = video_url or data.get("result", {}).get("url", "") if isinstance(data.get("result"), dict) else ""
        elif "process" in status_raw or "pending" in status_raw or "queue" in status_raw or "running" in status_raw:
            status = "processing"
        else:
            # 如果有 url 字段就认为完成了
            status = "completed" if video_url else "processing"

        return {
            "status": status,
            "url": video_url,
            "progress": int(progress) if progress else 0,
            "raw": data,
        }

    def wait_for_video(self, task_id: str, poll_interval: int = None,
                       max_attempts: int = None,
                       callback=None) -> dict:
        """
        阻塞式等待视频生成完成（轮询）
        :param callback: 回调函数 callback(attempt, status_dict)
        :return: 最终状态 dict
        """
        interval = poll_interval or VIDEO_POLL_INTERVAL
        attempts = max_attempts or VIDEO_POLL_MAX_ATTEMPTS

        for attempt in range(1, attempts + 1):
            try:
                result = self.get_video_status(task_id)
                if callback:
                    callback(attempt, result)
                if result["status"] == "completed":
                    return result
                if result["status"] == "failed":
                    raise Exception(f"视频生成失败: {result.get('raw', {})}")
            except Exception as e:
                if "认证失败" in str(e):
                    raise
                # 轮询中的临时错误不中断
                if callback:
                    callback(attempt, {"status": "error", "error": str(e)})

            time.sleep(interval)

        raise Exception(f"视频生成超时（已轮询 {attempts} 次，共 {attempts * interval} 秒）")

    # ============================================================
    # 5. AI 对话
    # ============================================================

    def chat(self, message: str, system_prompt: str = None,
             history: list = None) -> str:
        """
        AI 对话 - POST /v1/chat/completions
        :param message: 用户消息
        :param system_prompt: 系统提示词
        :param history: 历史消息列表 [{"role": "user/assistant", "content": "..."}]
        :return: AI 回复文本
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": message})

        payload = {
            "model": CHAT_MODEL,
            "messages": messages,
        }
        data = self._post(f"{self.base_url}/chat/completions", payload)
        return data["choices"][0]["message"]["content"]

    # ============================================================
    # 6. AI 故事编剧
    # ============================================================

    def generate_story(self, theme: str, scene_count: int = 5) -> dict:
        """
        AI 故事编剧 - 使用 agnes-2.0-flash 生成分镜剧本
        :param theme: 故事主题
        :param scene_count: 场景数量
        :return: {
            "title": str,
            "scenes": [{"id": int, "description": str, "image_prompt": str, "duration": int}]
        }
        """
        system_prompt = (
            "你是一位专业的视频编剧和分镜师。请根据用户提供的主题，创作一个分镜剧本。"
            "要求：\n"
            "1. 每个场景包含中文描述和英文图片生成提示词\n"
            "2. 图片提示词应包含风格、光线、构图等细节\n"
            "3. 请严格以 JSON 格式返回，不要包含 markdown 代码块标记\n"
            "4. JSON 格式如下：\n"
            '{"title": "故事标题", "scenes": [{"id": 1, "description": "中文场景描述", '
            '"image_prompt": "English prompt for AI image generation, detailed, cinematic", "duration": 5}]}\n'
            "5. 场景之间要有连贯的叙事"
        )

        user_message = f"主题：{theme}\n请生成 {scene_count} 个场景的分镜剧本。"

        reply = self.chat(user_message, system_prompt=system_prompt)

        # 尝试解析 JSON
        story = self._parse_story_json(reply)
        return story

    def _parse_story_json(self, text: str) -> dict:
        """从 AI 回复中解析 JSON 故事剧本"""
        # 去除可能的 markdown 代码块标记
        cleaned = text.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            # 去掉首尾的 ``` 行
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            cleaned = "\n".join(lines).strip()

        # 尝试直接解析
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        # 尝试提取 JSON 部分
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(cleaned[start:end + 1])
            except json.JSONDecodeError:
                pass

        # 解析失败，返回原始文本
        return {
            "title": "解析失败",
            "scenes": [],
            "raw": text,
        }

    # ============================================================
    # 文件下载
    # ============================================================

    def download_file(self, url: str, filename: str = None,
                      subdir: str = None) -> str:
        """
        下载图片/视频到本地
        :param url: 文件 URL
        :param filename: 文件名（不含路径）
        :param subdir: 子目录 (如 "images" / "videos")
        :return: 本地文件路径
        """
        if filename is None:
            ext = ".png"
            if ".mp4" in url.lower() or "video" in url.lower():
                ext = ".mp4"
            elif ".jpg" in url.lower() or ".jpeg" in url.lower():
                ext = ".jpg"
            elif ".webp" in url.lower():
                ext = ".webp"
            filename = f"agnes_{int(time.time())}_{hash(url) % 10000}{ext}"

        if subdir:
            target_dir = OUTPUT_DIR / subdir
        else:
            target_dir = OUTPUT_DIR
        target_dir.mkdir(parents=True, exist_ok=True)

        filepath = target_dir / filename

        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.get(
                    url,
                    headers={"User-Agent": self.headers["User-Agent"]},
                    timeout=self.timeout,
                    stream=True,
                )
                response.raise_for_status()
                with open(filepath, "wb") as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                return str(filepath)
            except Exception as e:
                if attempt < self.max_retries:
                    time.sleep(RETRY_BACKOFF_BASE ** attempt)
                else:
                    raise Exception(f"文件下载失败（已重试 {self.max_retries} 次）: {e}")

    # ============================================================
    # 工具方法
    # ============================================================

    @staticmethod
    def validate_num_frames(num_frames: int) -> bool:
        """验证 num_frames 是否为 8n+1"""
        return (num_frames - 1) % 8 == 0 and num_frames > 0

    @staticmethod
    def get_valid_num_frames(max_frames: int = 200) -> list:
        """获取所有合法的 num_frames 值"""
        return [n for n in range(9, max_frames + 1, 8)]

    def test_connection(self) -> dict:
        """测试 API 连接"""
        try:
            data = self._get(f"{self.base_url}/models", timeout=30)
            models = data.get("data", [])
            return {
                "success": True,
                "models": models,
                "count": len(models),
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }
