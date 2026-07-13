# -*- coding: utf-8 -*-
"""
CHQ Agnes Studio IDE - Desktop Launcher
True desktop app using Edge/Chrome --app mode
Copyright (c) 2026 Richard Chen Chenhongqiang. All Rights Reserved.
"""

import os
import sys
import time
import socket
import shutil
import subprocess
import threading
from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler

# ============================================================
# Config
# ============================================================
APP_NAME = "CHQ Agnes Studio IDE"
APP_VERSION = "v1.1.0"
COMPANY_NAME = "CHQ Technologies Inc."
COPYRIGHT = "(c) 2026 Richard Chen Chenhongqiang. All Rights Reserved."

# ============================================================
# Resource path helper (PyInstaller compatible)
# ============================================================
def get_resource_path(relative_path: str) -> str:
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

# ============================================================
# Find an available port
# ============================================================
def find_free_port(start=8765):
    for port in range(start, start + 100):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return start

# ============================================================
# HTTP Server
# ============================================================
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Suppress console output

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        super().end_headers()

def start_server(port, directory):
    os.chdir(directory)
    server = HTTPServer(("127.0.0.1", port), QuietHandler)
    server.serve_forever()

# ============================================================
# Find browser executable
# ============================================================
def find_browser():
    # Edge (preferred)
    edge_paths = [
        os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%LocalAppData%\Microsoft\Edge\Application\msedge.exe"),
    ]
    for p in edge_paths:
        if os.path.exists(p):
            return p

    # Chrome
    chrome_paths = [
        os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
    ]
    for p in chrome_paths:
        if os.path.exists(p):
            return p

    return None

# ============================================================
# Main
# ============================================================
def main():
    print(f"=" * 50)
    print(f"  {APP_NAME} {APP_VERSION}")
    print(f"  {COMPANY_NAME}")
    print(f"  {COPYRIGHT}")
    print(f"=" * 50)

    # Get resource directory
    res_dir = get_resource_path("")

    # Find port
    port = find_free_port()
    url = f"http://127.0.0.1:{port}/index.html"

    # Start HTTP server in background thread
    server_thread = threading.Thread(
        target=start_server,
        args=(port, res_dir),
        daemon=True
    )
    server_thread.start()
    time.sleep(0.5)

    # Find browser
    browser = find_browser()
    if not browser:
        print("[ERROR] No supported browser found (Edge or Chrome required)")
        print(f"Please open {url} manually in your browser")
        input("Press Enter to exit...")
        return

    print(f"[INFO] Starting desktop window...")
    print(f"[INFO] Browser: {browser}")
    print(f"[INFO] URL: {url}")

    # Launch browser in app mode (borderless window like desktop app)
    cmd = [
        browser,
        f"--app={url}",
        "--window-size=1400,900",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-features=TranslateUI",
        "--disable-sync",
        "--disable-extensions",
    ]

    proc = subprocess.Popen(cmd)

    print("[INFO] Desktop app launched. Close the window to exit.")

    # Wait for browser to close
    try:
        proc.wait()
    except KeyboardInterrupt:
        pass
    finally:
        proc.terminate()
        print("[INFO] Exiting...")


if __name__ == "__main__":
    main()
