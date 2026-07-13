# -*- coding: utf-8 -*-
"""
CHQ Agnes Studio IDE v2.0.0 - 桌面应用入口
使用 Edge/Chrome --app 模式创建桌面窗口 + 本地 HTTP 服务器
HTTP 服务器同时托管 index.html 和 API 代理（避免 CORS 问题）
Copyright (c) 2026 Richard Chen Chenhongqiang. All Rights Reserved.
"""

import os
import sys
import json
import time
import socket
import subprocess
import threading
import mimetypes
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

from config import (
    APP_NAME,
    APP_VERSION,
    COMPANY_NAME,
    COPYRIGHT,
    USER_AGENT,
)
from api_client import AgnesClient


# ============================================================
# 资源路径（PyInstaller 兼容）
# ============================================================

def get_resource_path(relative_path: str = "") -> str:
    """获取资源路径，兼容 PyInstaller 打包"""
    if hasattr(sys, "_MEIPASS"):
        base = sys._MEIPASS
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    if relative_path:
        return os.path.join(base, relative_path)
    return base


# ============================================================
# 端口查找
# ============================================================

def find_free_port(start: int = 8765) -> int:
    """在指定范围内查找可用端口"""
    for port in range(start, start + 100):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return start


# ============================================================
# HTTP 服务器（静态文件 + API 代理）
# ============================================================

class DesktopHTTPRequestHandler(BaseHTTPRequestHandler):
    """自定义 HTTP 请求处理器：静态文件服务 + API 代理"""

    # 全局变量，由 main() 设置
    agnes_client = None
    resource_dir = ""

    def log_message(self, format, *args):
        """静默日志（开发时可打开）"""
        pass

    def _set_cors_headers(self):
        """设置 CORS 头（本地服务，允许所有来源）"""
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, data: dict, status: int = 200):
        """发送 JSON 响应"""
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self._set_cors_headers()
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, filepath: str):
        """发送 HTML 文件"""
        try:
            with open(filepath, "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
            self._set_cors_headers()
            self.end_headers()
            self.wfile.write(body)
        except FileNotFoundError:
            self._send_json({"error": "index.html not found"}, 404)

    def _read_json_body(self) -> dict:
        """读取 POST 请求的 JSON body"""
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length == 0:
            return {}
        body = self.rfile.read(content_length)
        return json.loads(body.decode("utf-8"))

    def do_OPTIONS(self):
        """处理 CORS 预检请求"""
        self.send_response(200)
        self._set_cors_headers()
        self.end_headers()

    # ============================================================
    # GET 路由
    # ============================================================

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        # 首页
        if path in ("/", "/index.html"):
            html_path = os.path.join(self.resource_dir, "index.html")
            self._send_html(html_path)
            return

        # API: 视频状态查询
        if path == "/api/video_status":
            params = parse_qs(parsed.query)
            task_id = params.get("task_id", [""])[0]
            if not task_id:
                self._send_json({"success": False, "error": "缺少 task_id 参数"}, 400)
                return
            try:
                result = self.agnes_client.get_video_status(task_id)
                self._send_json({"success": True, **result})
            except Exception as e:
                self._send_json({"success": False, "error": str(e)}, 500)
            return

        # API: 测试连接
        if path == "/api/test":
            result = self.agnes_client.test_connection()
            self._send_json(result)
            return

        # API: 应用信息
        if path == "/api/app_info":
            self._send_json({
                "success": True,
                "app_name": APP_NAME,
                "app_version": APP_VERSION,
                "company": COMPANY_NAME,
                "copyright": COPYRIGHT,
            })
            return

        # 其他静态文件
        file_path = os.path.join(self.resource_dir, path.lstrip("/"))
        if os.path.isfile(file_path):
            mime_type, _ = mimetypes.guess_type(file_path)
            if mime_type is None:
                mime_type = "application/octet-stream"
            with open(file_path, "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", mime_type)
            self.send_header("Content-Length", str(len(body)))
            self._set_cors_headers()
            self.end_headers()
            self.wfile.write(body)
            return

        self._send_json({"error": f"Not found: {path}"}, 404)

    # ============================================================
    # POST 路由
    # ============================================================

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            body = self._read_json_body()
        except json.JSONDecodeError:
            self._send_json({"success": False, "error": "无效的 JSON 请求"}, 400)
            return

        # ---- 文生图 ----
        if path == "/api/text2img":
            prompt = body.get("prompt", "").strip()
            if not prompt:
                self._send_json({"success": False, "error": "提示词不能为空"}, 400)
                return
            size = body.get("size", "2K")
            ratio = body.get("ratio", "16:9")
            try:
                urls = self.agnes_client.text_to_image(prompt, size, ratio)
                self._send_json({"success": True, "urls": urls})
            except Exception as e:
                self._send_json({"success": False, "error": str(e)}, 500)
            return

        # ---- 图生图 ----
        if path == "/api/img2img":
            prompt = body.get("prompt", "").strip()
            image_url = body.get("image_url", "").strip()
            if not prompt:
                self._send_json({"success": False, "error": "提示词不能为空"}, 400)
                return
            if not image_url:
                self._send_json({"success": False, "error": "图片 URL 不能为空"}, 400)
                return
            size = body.get("size", "2K")
            ratio = body.get("ratio", "16:9")
            try:
                urls = self.agnes_client.image_to_image(prompt, image_url, size, ratio)
                self._send_json({"success": True, "urls": urls})
            except Exception as e:
                self._send_json({"success": False, "error": str(e)}, 500)
            return

        # ---- 文生视频 ----
        if path == "/api/text2video":
            prompt = body.get("prompt", "").strip()
            if not prompt:
                self._send_json({"success": False, "error": "提示词不能为空"}, 400)
                return
            width = int(body.get("width", 1152))
            height = int(body.get("height", 768))
            num_frames = int(body.get("num_frames", 121))
            frame_rate = int(body.get("frame_rate", 24))
            try:
                task_id = self.agnes_client.text_to_video(
                    prompt, width, height, num_frames, frame_rate
                )
                self._send_json({"success": True, "task_id": task_id})
            except Exception as e:
                self._send_json({"success": False, "error": str(e)}, 500)
            return

        # ---- 图生视频 ----
        if path == "/api/img2video":
            prompt = body.get("prompt", "").strip()
            image_url = body.get("image", "").strip()
            if not image_url:
                self._send_json({"success": False, "error": "图片 URL 不能为空"}, 400)
                return
            width = int(body.get("width", 1152))
            height = int(body.get("height", 768))
            num_frames = int(body.get("num_frames", 121))
            frame_rate = int(body.get("frame_rate", 24))
            try:
                task_id = self.agnes_client.image_to_video(
                    prompt, image_url, width, height, num_frames, frame_rate
                )
                self._send_json({"success": True, "task_id": task_id})
            except Exception as e:
                self._send_json({"success": False, "error": str(e)}, 500)
            return

        # ---- AI 对话 ----
        if path == "/api/chat":
            message = body.get("message", "").strip()
            if not message:
                self._send_json({"success": False, "error": "消息不能为空"}, 400)
                return
            system_prompt = body.get("system_prompt")
            history = body.get("history", [])
            try:
                reply = self.agnes_client.chat(message, system_prompt, history)
                self._send_json({"success": True, "reply": reply})
            except Exception as e:
                self._send_json({"success": False, "error": str(e)}, 500)
            return

        # ---- AI 故事编剧 ----
        if path == "/api/story":
            theme = body.get("theme", "").strip()
            if not theme:
                self._send_json({"success": False, "error": "故事主题不能为空"}, 400)
                return
            scene_count = int(body.get("scene_count", 5))
            try:
                story = self.agnes_client.generate_story(theme, scene_count)
                self._send_json({"success": True, "story": story})
            except Exception as e:
                self._send_json({"success": False, "error": str(e)}, 500)
            return

        # ---- 文件下载 ----
        if path == "/api/download":
            url = body.get("url", "").strip()
            if not url:
                self._send_json({"success": False, "error": "URL 不能为空"}, 400)
                return
            filename = body.get("filename")
            subdir = body.get("subdir")
            try:
                filepath = self.agnes_client.download_file(url, filename, subdir)
                self._send_json({"success": True, "path": filepath})
            except Exception as e:
                self._send_json({"success": False, "error": str(e)}, 500)
            return

        self._send_json({"error": f"Unknown API endpoint: {path}"}, 404)


# ============================================================
# 浏览器查找
# ============================================================

def find_browser() -> str:
    """查找 Edge 或 Chrome 浏览器可执行文件路径"""
    paths = [
        os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%LocalAppData%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
    ]
    for p in paths:
        if os.path.exists(p):
            return p
    return None


# ============================================================
# 主函数
# ============================================================

def main():
    print(f"{'=' * 55}")
    print(f"  {APP_NAME} {APP_VERSION}")
    print(f"  {COMPANY_NAME}")
    print(f"  {COPYRIGHT}")
    print(f"{'=' * 55}")
    print()

    # 初始化 API 客户端
    print("[1/4] 初始化 Agnes AI API 客户端...")
    agnes_client = AgnesClient()
    print(f"      API Base: {agnes_client.base_url}")
    print(f"      图片模型: {agnes_client.headers.get('User-Agent', '')}")
    print()

    # 设置资源目录
    resource_dir = get_resource_path("")
    html_path = os.path.join(resource_dir, "index.html")
    if not os.path.exists(html_path):
        print(f"[ERROR] index.html not found at: {html_path}")
        input("Press Enter to exit...")
        return

    # 查找可用端口
    port = find_free_port()
    url = f"http://127.0.0.1:{port}/index.html"
    print(f"[2/4] 本地服务器端口: {port}")
    print(f"      访问地址: {url}")
    print()

    # 配置全局处理器
    DesktopHTTPRequestHandler.agnes_client = agnes_client
    DesktopHTTPRequestHandler.resource_dir = resource_dir

    # 启动 HTTP 服务器（守护线程）
    print("[3/4] 启动本地 HTTP 服务器...")
    server = HTTPServer(("127.0.0.1", port), DesktopHTTPRequestHandler)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    time.sleep(0.5)
    print("      服务器已启动")
    print()

    # 查找浏览器
    print("[4/4] 启动桌面窗口...")
    browser = find_browser()
    if not browser:
        print("[ERROR] 未找到 Edge/Chrome 浏览器！")
        print(f"  请手动打开: {url}")
        input("Press Enter to exit...")
        return

    browser_name = "Edge" if "edge" in browser.lower() else "Chrome"
    print(f"      使用浏览器: {browser_name}")

    cmd = [
        browser, f"--app={url}",
        "--window-size=1440,960",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-features=TranslateUI",
        "--disable-sync",
        "--disable-extensions",
        "--disable-popup-blocking",
    ]
    proc = subprocess.Popen(cmd)

    print()
    print(f"  {APP_NAME} 已启动！")
    print(f"  关闭窗口即可退出应用。")
    print(f"{'=' * 55}")
    print()

    try:
        proc.wait()
    except KeyboardInterrupt:
        pass
    finally:
        proc.terminate()
        server.shutdown()
        print("应用已退出。")


if __name__ == "__main__":
    main()
