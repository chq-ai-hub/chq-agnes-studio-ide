@echo off
chcp 65001 >nul 2>&1
echo ============================================================
echo  CHQ Agnes Studio IDE - Build Script
echo  CHQ Technologies Inc. (c) 2026 Richard Chen Chenhongqiang
echo ============================================================
echo.

echo [1/4] Checking Python environment...
python --version
if %errorlevel% neq 0 (
    echo [ERROR] Python not found! Please install Python 3.9+
    pause
    exit /b 1
)
echo.

echo [2/4] Installing dependencies...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn
if %errorlevel% neq 0 (
    echo [WARN] Some deps may already be installed, continuing...
)
echo.

echo [3/4] Installing PyInstaller...
pip install pyinstaller -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn
if %errorlevel% neq 0 (
    echo [WARN] PyInstaller may already be installed, continuing...
)
echo.

echo [4/4] Building EXE with CHQ company metadata...
python -m PyInstaller --onefile --windowed --name "CHQ-Agnes-Studio-IDE" --version-file version_info.txt --add-data "index.html;." main.py

if %errorlevel% neq 0 (
    echo [ERROR] Build failed!
    pause
    exit /b 1
)

echo.
echo ============================================================
echo  Build Complete!
echo  Output: dist\CHQ-Agnes-Studio-IDE.exe
echo  Company: CHQ Technologies Inc.
echo  Copyright: (c) 2026 Richard Chen Chenhongqiang
echo ============================================================
pause
