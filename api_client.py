# -*- coding: utf-8 -*-
"""
CHQ Agnes Studio IDE - API 客户端模块
封装 Agnes AI API 所有调用，支持重试和异步轮询
Copyright © 2026 Richard Chen Chenhongqiang. All Rights Reserved.
"""

import time
import json
import base64
import requests
from pathlib import Path
from typing import Optional, Union

from config import API_BASE_URL, OUTPUT_DIR


class AgnesAIClient:
    """Agnes AI API 客户端"""

    def __init__(self, api_key: str = None, base_url: str = API_BASE_URL):
        """
        初始化 API 客户端
        :param api_key: API Key，如果为空则从配置获取
        :param base_url: API 基础 URL
        """
        self.base_url = base_url.rstrip("/")
        if api_key is None:
            from config import get_active_api_key
            api_key = get_active_api_key()
        self.api_key = api_key
        self.max_retries = 3
        self.retry_delay = 2  # 重试等待秒数
        self.poll_interval = 5  # 异步任务轮询间隔（秒）
        self.max_poll_time = 600  # 最大轮询时间（秒）

    @property
    def headers(self) -> dict:
        """获取请求头"""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def _request(
        self,
        method: str,
        endpoint: str,
        payload: dict = None,
        files: dict = None,
        timeout: int = 120,
    ) -> dict:
        """
        发送 HTTP 请求，带重试机制
        :param method: HTTP 方法
        :param endpoint: API 端点
        :param payload: 请求体（JSON）
        :param files: 上传文件
        :param timeout: 超时秒数
        :return: 响应 JSON
        :raises: Exception 请求失败时抛出
        """
        url = f"{self.base_url}{endpoint}"
        last_error = None

        for attempt in range(1, self.max_retries + 1):
            try:
                if files:
                    # 文件上传模式，使用 multipart/form-data
                    headers = {"Authorization": f"Bearer {self.api_key}"}
                    response = requests.request(
                        method, url, headers=headers, data=payload, files=files, timeout=timeout
                    )
                else:
                    response = requests.request(
                        method, url, headers=self.headers, json=payload, timeout=timeout
                    )

                # 检查 HTTP 状态码
                if response.status_code == 200:
                    try:
                        return response.json()
                    except json.JSONDecodeError:
                        return {"raw_content": response.content, "status_code": 200}

                elif response.status_code == 429:
                    last_error = f"请求过于频繁 (HTTP 429)，请稍后再试"
                    wait_time = self.retry_delay * attempt
                    print(f"[重试 {attempt}/{self.max_retries}] {last_error}，等待 {wait_time}s...")
                    time.sleep(wait_time)
                    continue

                elif response.status_code == 401:
                    raise Exception("API Key 无效或已过期，请在设置中检查您的 API Key")

                elif response.status_code == 402:
                    raise Exception("API 额度不足，请检查账户余额")

                elif 500 <= response.status_code < 600:
                    last_error = f"服务器错误 (HTTP {response.status_code})"
                    print(f"[重试 {attempt}/{self.max_retries}] {last_error}，等待 {self.retry_delay}s...")
                    time.sleep(self.retry_delay)
                    continue

                else:
                    try:
                        error_data = response.json()
                        error_msg = error_data.get("error", {}).get("message", str(error_data))
                    except Exception:
                        error_msg = response.text[:500] if response.text else f"HTTP {response.status_code}"
                    raise Exception(f"API 请求失败: {error_msg}")

            except requests.exceptions.Timeout:
                last_error = f"请求超时 ({timeout}s)"
                print(f"[重试 {attempt}/{self.max_retries}] {last_error}，等待 {self.retry_delay}s...")
                time.sleep(self.retry_delay)
                continue

            except requests.exceptions.ConnectionError as e:
                last_error = f"连接失败: {str(e)[:200]}"
                print(f"[重试 {attempt}/{self.max_retries}] {last_error}，等待 {self.retry_delay}s...")
                time.sleep(self.retry_delay)
                continue

            except Exception as e:
                # 对于非网络/HTTP 错误，直接抛出
                if "API Key" in str(e) or "额度" in str(e) or "API 请求失败" in str(e):
                    raise
                last_error = str(e)
                print(f"[重试 {attempt}/{self.max_retries}] 未知错误: {last_error}")
                time.sleep(self.retry_delay)
                continue

        raise Exception(f"请求失败（已重试 {self.max_retries} 次）: {last_error}")

    def _poll_task(self, task_id: str, progress_callback=None) -> dict:
        """
        轮询异步任务状态，直到完成或超时
        :param task_id: 任务 ID
        :param progress_callback: 进度回调函数
        :return: 最终结果
        """
        start_time = time.time()

        while time.time() - start_time < self.max_poll_time:
            try:
                result = self._request("GET", f"/tasks/{task_id}", timeout=30)

                status = result.get("status", "unknown")
                if progress_callback:
                    progress_val = result.get("progress", 0)
                    progress_callback(progress_val, status)

                if status in ("completed", "succeeded", "success", "done"):
                    return result
                elif status in ("failed", "error", "cancelled", "canceled"):
                    error_msg = result.get("error", {}).get("message", result.get("error_message", "任务失败"))
                    raise Exception(f"任务失败: {error_msg}")

                # 仍然在进行中
                print(f"  任务 {task_id} 状态: {status}，继续轮询...")
                time.sleep(self.poll_interval)

            except Exception as e:
                if "任务失败" in str(e):
                    raise
                # 轮询请求失败，继续重试
                print(f"  轮询出错: {str(e)[:100]}，继续...")
                time.sleep(self.poll_interval)

        raise Exception(f"任务超时（等待超过 {self.max_poll_time}s）")

    def _download_file(self, url: str, save_path: Union[str, Path]) -> str:
        """
        下载文件到本地
        :param url: 文件 URL
        :param save_path: 保存路径
        :return: 本地文件路径
        """
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)

        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.get(url, timeout=120, stream=True)
                response.raise_for_status()

                with open(save_path, "wb") as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)

                return str(save_path)

            except Exception as e:
                if attempt < self.max_retries:
                    print(f"  下载重试 {attempt}/{self.max_retries}: {str(e)[:100]}")
                    time.sleep(2)
                else:
                    raise Exception(f"文件下载失败: {str(e)[:200]}")

    # ========================================================
    # 文生图 (Text to Image)
    # ========================================================
    def text_to_image(
        self,
        prompt: str,
        size: str = "1024x1024",
        quality: str = "standard",
        style: str = "natural",
        n: int = 1,
    ) -> dict:
        """
        文生图
        :param prompt: 提示词
        :param size: 图片尺寸
        :param quality: 图片质量
        :param style: 图片风格
        :param n: 生成数量
        :return: API 响应
        """
        payload = {
            "prompt": prompt,
            "size": size,
            "quality": quality,
            "style": style,
            "n": n,
        }
        return self._request("POST", "/images/generations", payload=payload)

    # ========================================================
    # 图生图 (Image to Image)
    # ========================================================
    def image_to_image(
        self,
        image_path: str,
        prompt: str = "",
        size: str = "1024x1024",
        strength: float = 0.7,
        style: str = "natural",
        n: int = 1,
    ) -> dict:
        """
        图生图
        :param image_path: 输入图片路径
        :param prompt: 提示词（可选）
        :param size: 输出尺寸
        :param strength: 变化强度 0-1
        :param style: 风格
        :param n: 生成数量
        :return: API 响应
        """
        # 读取图片并转为 base64
        with open(image_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode("utf-8")

        # 获取文件扩展名
        ext = Path(image_path).suffix.lower().lstrip(".")
        mime_map = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png", "webp": "webp", "gif": "gif"}
        mime_type = mime_map.get(ext, "png")

        payload = {
            "prompt": prompt if prompt else "keep the main content, enhance quality",
            "image": f"data:image/{mime_type};base64,{image_data}",
            "size": size,
            "strength": strength,
            "style": style,
            "n": n,
        }
        return self._request("POST", "/images/edits", payload=payload)

    # ========================================================
    # 文生视频 (Text to Video)
    # ========================================================
    def text_to_video(
        self,
        prompt: str,
        duration: int = 10,
        resolution: str = "1080p",
        fps: int = 24,
        audio_prompt: str = "",
        progress_callback=None,
    ) -> dict:
        """
        文生视频
        :param prompt: 视频描述
        :param duration: 视频时长（秒）
        :param resolution: 分辨率
        :param fps: 帧率
        :param audio_prompt: 音频提示（可选）
        :param progress_callback: 进度回调
        :return: API 响应
        """
        payload = {
            "prompt": prompt,
            "duration": duration,
            "resolution": resolution,
            "fps": fps,
        }
        if audio_prompt:
            payload["audio_prompt"] = audio_prompt

        result = self._request("POST", "/videos/generations", payload=payload, timeout=180)

        # 如果返回的是异步任务，轮询等待
        if "id" in result and result.get("status") in ("pending", "processing", "queued"):
            return self._poll_task(result["id"], progress_callback)

        return result

    # ========================================================
    # 图生视频 (Image to Video)
    # ========================================================
    def image_to_video(
        self,
        image_path: str,
        prompt: str = "",
        duration: int = 10,
        resolution: str = "1080p",
        fps: int = 24,
        motion_strength: float = 0.5,
        progress_callback=None,
    ) -> dict:
        """
        图生视频
        :param image_path: 输入图片路径
        :param prompt: 运动描述（可选）
        :param duration: 视频时长
        :param resolution: 分辨率
        :param fps: 帧率
        :param motion_strength: 运动强度 0-1
        :param progress_callback: 进度回调
        :return: API 响应
        """
        # 读取图片并转为 base64
        with open(image_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode("utf-8")

        ext = Path(image_path).suffix.lower().lstrip(".")
        mime_map = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png", "webp": "webp", "gif": "gif"}
        mime_type = mime_map.get(ext, "png")

        payload = {
            "image": f"data:image/{mime_type};base64,{image_data}",
            "duration": duration,
            "resolution": resolution,
            "fps": fps,
            "motion_strength": motion_strength,
        }
        if prompt:
            payload["prompt"] = prompt

        result = self._request("POST", "/videos/edits", payload=payload, timeout=180)

        # 异步轮询
        if "id" in result and result.get("status") in ("pending", "processing", "queued"):
            return self._poll_task(result["id"], progress_callback)

        return result

    # ========================================================
    # 多图关键帧动画 (Multi-Image Keyframe Animation)
    # ========================================================
    def keyframe_animation(
        self,
        image_paths: list,
        prompt: str = "",
        duration: int = 10,
        resolution: str = "1080p",
        fps: int = 24,
        transition_style: str = "smooth",
        progress_callback=None,
    ) -> dict:
        """
        多图关键帧动画
        :param image_paths: 关键帧图片路径列表
        :param prompt: 动画描述
        :param duration: 总时长
        :param resolution: 分辨率
        :param fps: 帧率
        :param transition_style: 过渡风格 (smooth, cut, fade, morph)
        :param progress_callback: 进度回调
        :return: API 响应
        """
        images_b64 = []
        for img_path in image_paths:
            with open(img_path, "rb") as f:
                data = base64.b64encode(f.read()).decode("utf-8")
            ext = Path(img_path).suffix.lower().lstrip(".")
            mime_map = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png", "webp": "webp", "gif": "gif"}
            mime_type = mime_map.get(ext, "png")
            images_b64.append(f"data:image/{mime_type};base64,{data}")

        payload = {
            "prompt": prompt if prompt else "Smooth transition animation between keyframes",
            "images": images_b64,
            "duration": duration,
            "resolution": resolution,
            "fps": fps,
            "transition_style": transition_style,
        }

        result = self._request("POST", "/videos/generations", payload=payload, timeout=180)

        # 异步轮询
        if "id" in result and result.get("status") in ("pending", "processing", "queued"):
            return self._poll_task(result["id"], progress_callback)

        return result

    # ========================================================
    # 下载生成的文件
    # ========================================================
    def download_result(self, result: dict, prefix: str = "output") -> list:
        """
        从 API 结果中下载生成的文件
        :param result: API 响应
        :param prefix: 文件名前缀
        :return: 下载的文件路径列表
        """
        downloaded = []

        # 提取数据/URL
        data_list = result.get("data", [])
        if not data_list:
            # 检查是否有直接的 url 字段
            if "url" in result:
                data_list = [{"url": result["url"]}]
            elif "output" in result:
                output = result["output"]
                if isinstance(output, list):
                    data_list = [{"url": item} for item in output if isinstance(item, str)]
                elif isinstance(output, str):
                    data_list = [{"url": output}]

        for idx, item in enumerate(data_list):
            # base64 数据
            b64_data = item.get("b64_json", "")
            if b64_data:
                ext = "png"
                if "url" in item:
                    # 从 URL 推断格式
                    if ".jpg" in item["url"] or ".jpeg" in item["url"]:
                        ext = "jpg"
                    elif ".webp" in item["url"]:
                        ext = "webp"
                filename = f"{prefix}_{idx + 1}.{ext}"
                save_path = OUTPUT_DIR / filename
                try:
                    file_data = base64.b64decode(b64_data)
                    save_path.write_bytes(file_data)
                    downloaded.append(str(save_path))
                except Exception as e:
                    print(f"  解码 base64 失败: {e}")
                continue

            # URL 下载
            url = item.get("url", "")
            if not url:
                continue

            # 判断文件类型
            if ".mp4" in url or "/video" in url:
                ext = "mp4"
            elif ".webm" in url:
                ext = "webm"
            elif ".gif" in url:
                ext = "gif"
            elif ".png" in url:
                ext = "png"
            elif ".jpg" in url or ".jpeg" in url:
                ext = "jpg"
            else:
                ext = "png"

            filename = f"{prefix}_{idx + 1}.{ext}"
            save_path = OUTPUT_DIR / filename
            try:
                local_path = self._download_file(url, save_path)
                downloaded.append(local_path)
            except Exception as e:
                print(f"  下载失败: {e}")

        return downloaded
