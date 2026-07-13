# CHQ Agnes Studio IDE v1.2.0

CHQ Technologies Inc. | (c) 2026 Richard Chen Chenhongqiang. All Rights Reserved.

---

## 简介

**CHQ Agnes Studio IDE** 是一款基于 **Agnes AI API** 的 AI 创意桌面应用。

- 基于 Agnes AI 官方 API (apihub.agnes-ai.com)
- 真正的桌面应用（PyWebView + PyInstaller）
- 支持文生图、AI 对话、图生图(Canvas 降级)、批量文生图、模型信息五大功能
- 深色科技感 UI，中文界面

---

## 文件结构

```
CHQ-Agnes-IDE/
├── main.py              # PyWebView 桌面应用主入口
├── index.html           # 内嵌 UI（单页面应用）
├── api_client.py        # Agnes AI API 封装（images/generations, chat/completions, models）
├── config.py            # 配置（版本 v1.2.0、版权、API Key、模型配置）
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
| **文生图** | 输入提示词，调用 Agnes `images/generations` 生成图片 |
| **AI 对话** | 与 Agnes `chat/completions` 进行多轮对话 |
| **图生图** | Agnes `/images/edits` 暂不可用，使用 Canvas 滤镜作为降级方案 |
| **批量文生图** | 批量调用 API 生成多张图片 |
| **模型信息** | 调用 `GET /models` 查看可用模型列表 |

---

## Agnes API 配置

- **Base URL**: `https://apihub.agnes-ai.com/v1`
- **文生图模型**: `agnes-image-2.1-flash`
- **对话模型**: `agnes-2.0-flash`
- **API Keys**: 已内置 2 个 Key（config.py 中配置）

---

## 技术栈

- **PyWebView**: 创建原生桌面窗口，加载本地 HTML
- **Agnes AI API**: 官方图像生成与对话 API
- **requests**: Python HTTP 客户端，带 3 次重试机制
- **PyInstaller**: 打包为独立 Windows EXE

---

## 注意事项

1. **网络连接**: 本应用需要联网访问 Agnes AI API
2. **图生图**: 由于 Agnes `/images/edits` 返回 422，当前版本使用 Canvas 滤镜作为降级方案
3. **生成时间**: 根据网络状况，图片生成可能需要 10-60 秒
4. **批量生成**: 建议数量不超过 8 张，以免请求时间过长

---

## 版权

Copyright (c) 2026 Richard Chen Chenhongqiang. All Rights Reserved.

CHQ Technologies Inc.
