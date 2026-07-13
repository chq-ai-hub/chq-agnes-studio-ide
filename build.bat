@echo off
chcp 65001 >nul 2>&1
echo ============================================================
echo  CHQ Agnes Studio IDE v2.0.0 - Build Script
echo  CHQ Technologies Inc. (c) 2026 Richard Chen Chenhongqiang
echo ============================================================
echo.

echo [1/5] Checking Python environment...
python --version
if %errorlevel% neq 0 (
    echo [ERROR] Python not found! Please install Python 3.9+
    pause
    exit /b 1
)
echo.

echo [2/5] Installing dependencies...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn
if %errorlevel% neq 0 (
    echo [WARN] Some deps may already be installed, continuing...
)
echo.

echo [3/5] Installing PyInstaller...
pip install pyinstaller -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn
if %errorlevel% neq 0 (
    echo [WARN] PyInstaller may already be installed, continuing...
)
echo.

echo [4/5] Building EXE with PyInstaller...
echo       Adding index.html as resource...
python -m PyInstaller --onefile --windowed ^
    --name "CHQ-Agnes-Studio-IDE" ^
    --version-file version_info.txt ^
    --add-data "index.html;." ^
    main.py

if %errorlevel% neq 0 (
    echo [ERROR] PyInstaller build failed!
    pause
    exit /b 1
)

echo.
echo       EXE built: dist\CHQ-Agnes-Studio-IDE.exe
echo.

echo [5/5] Checking for NSIS installer...
where makensis >nul 2>&1
if %errorlevel% equ 0 (
    echo       NSIS found! Building installer...
    makensis installer.nsi
    if %errorlevel% neq 0 (
        echo [WARN] NSIS build failed. EXE is still available in dist\
    ) else (
        echo.
        echo       Installer built: CHQ-Agnes-Studio-IDE-Setup.exe
    )
) else (
    echo       NSIS not found in PATH.
    echo       Checking common install locations...
    set "NSIS_PATH=C:\Program Files\NSIS\makensis.exe"
    if exist "%NSIS_PATH%" (
        echo       NSIS found at: %NSIS_PATH%
        "%NSIS_PATH%" installer.nsi
        if %errorlevel% neq 0 (
            echo [WARN] NSIS build failed. EXE is still available in dist\
        ) else (
            echo.
            echo       Installer built: CHQ-Agnes-Studio-IDE-Setup.exe
        )
    ) else (
        set "NSIS_PATH86=C:\Program Files (x86)\NSIS\makensis.exe"
        if exist "%NSIS_PATH86%" (
            echo       NSIS found at: %NSIS_PATH86%
            "%NSIS_PATH86%" installer.nsi
            if %errorlevel% neq 0 (
                echo [WARN] NSIS build failed. EXE is still available in dist\
            ) else (
                echo.
                echo       Installer built: CHQ-Agnes-Studio-IDE-Setup.exe
            )
        ) else (
            echo [INFO] NSIS not installed. Skipping installer build.
            echo        To build installer, install NSIS from https://nsis.sourceforge.io/
            echo        Then run: makensis installer.nsi
        )
    )
)

echo.
echo ============================================================
echo  Build Complete!
echo  Output:
echo    EXE:       dist\CHQ-Agnes-Studio-IDE.exe
echo    Installer: CHQ-Agnes-Studio-IDE-Setup.exe (if NSIS available)
echo  Company: CHQ Technologies Inc.
echo  Copyright: (c) 2026 Richard Chen Chenhongqiang
echo ============================================================
pause
