# CHQ Agnes Studio IDE v1.1.0

CHQ Technologies Inc. | (c) 2026 Richard Chen Chenhongqiang. All Rights Reserved.

---

## 简介

**CHQ Agnes Studio IDE** 是一款基于 **Pollinations.ai** 免费 API 的 AI 图像生成桌面应用。

- 无需 API Key，开箱即用
- 真正的桌面应用（PyWebView + PyInstaller），不是浏览器
- 支持文生图、图生图、文生 GIF、图生 GIF、批量生成五大功能
- 深色科技感 UI，中文界面

---

## 文件结构

```
CHQ-Agnes-IDE/
├── main.py              # PyWebView 桌面应用主入口
├── index.html           # 内嵌 UI（单页面应用）
├── api_client.py        # Pollinations.ai API 封装
├── config.py            # 配置（版本、版权、默认参数）
├── requirements.txt     # Python 依赖
├── build.bat            # PyInstaller 打包脚本
├── version_info.txt     # Windows EXE 元数据
└── README.md            # 本文件
```

---

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行应用

```bash
python main.py
```

### 3. 打包为 EXE（可选）

```bash
build.bat
```

打包完成后，可执行文件位于 `dist/CHQ-Agnes-Studio-IDE.exe`。

---

## 功能说明

| 功能 | 说明 |
|------|------|
| **文生图** | 输入提示词，直接生成图片（前端 fetch 调用 Pollinations API） |
| **图生图** | 上传参考图片，基于图片生成新图（Python 后端代理，上传至临时图床） |
| **文生 GIF** | 输入提示词，生成动态 GIF（前端 fetch 调用） |
| **图生 GIF** | 上传参考图片，生成基于该图的 GIF（Python 后端代理） |
| **批量生成** | 输入提示词和数量，使用不同 seed 批量生成图片 |

---

## 技术栈

- **PyWebView**: 创建原生桌面窗口，加载本地 HTML
- **Pollinations.ai**: 免费 AI 图像生成 API（无需 Key，支持 CORS）
- **requests**: Python HTTP 客户端
- **PyInstaller**: 打包为独立 Windows EXE

---

## 注意事项

1. **网络连接**: 本应用需要联网访问 Pollinations.ai API
2. **图生图/图生GIF**: 需要上传图片到临时图床（0x0.st）以获取公开 URL，供 Pollinations 服务器访问
3. **生成时间**: 根据网络状况，图片生成可能需要 5-30 秒
4. **尺寸建议**: GIF 生成建议尺寸不超过 512x512，以保证速度和稳定性

---

## 版权

Copyright (c) 2026 Richard Chen Chenhongqiang. All Rights Reserved.

CHQ Technologies Inc.
