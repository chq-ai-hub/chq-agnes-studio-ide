# CHQ Agnes Studio IDE

> AI 图像与视频生成桌面应用

**版本**: v1.0.0
**公司**: CHQ Technologies Inc.
**版权**: © 2026 Richard Chen Chenhongqiang. All Rights Reserved.

---

## 功能介绍

CHQ Agnes Studio IDE 是一款基于 [Gradio](https://gradio.app) 构建的 AI 创作桌面应用，通过 Agnes AI API 提供以下功能：

| 功能 | 说明 |
|------|------|
| **文生图** (Text to Image) | 输入文字描述，AI 生成对应图片 |
| **图生图** (Image to Image) | 上传图片并输入提示词，AI 对图片进行编辑变换 |
| **文生视频** (Text to Video) | 输入文字描述，AI 生成视频 |
| **图生视频** (Image to Video) | 上传图片，AI 将静态图片转化为动态视频 |
| **多图关键帧动画** (Keyframe Animation) | 上传多张关键帧图片，AI 自动生成过渡动画视频 |

### 主要特性

- 深色主题 UI，舒适的创作体验
- API Key 预设切换 + 自定义输入
- 生成历史记录自动保存
- 参数记忆（下次打开自动恢复上次参数）
- API Key 本地加密存储（Base64）
- 生成结果自动下载到本地 `output/` 目录
- 支持错误重试（最多 3 次）
- 视频生成支持异步任务轮询

---

## 系统要求

- **Python**: 3.9 或更高版本
- **操作系统**: Windows 10/11、macOS、Linux
- **网络**: 需要互联网连接（调用 Agnes AI API）

---

## 安装步骤

### 1. 克隆或下载项目

```bash
cd CHQ-Agnes-IDE
```

### 2. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

依赖包括：
- `gradio>=5.0.0` - Web UI 框架
- `requests>=2.31.0` - HTTP 请求
- `Pillow>=10.0.0` - 图像处理

### 3. 运行应用

```bash
python app.py
```

启动后浏览器会自动打开 http://localhost:7860

---

## 使用方法

### 启动应用

```bash
python app.py
```

控制台会显示欢迎信息，浏览器自动打开 Web 界面。

### 选择 API Key

在界面顶部的 **API Key 设置** 区域：
- 从下拉菜单选择预设的 API Key
- 或在自定义输入框中填写以 `sk-` 开头的 API Key

### 使用功能模块

左侧 Tab 切换不同功能：

1. **文生图**: 输入提示词 -> 选择尺寸/风格 -> 点击「生成图片」
2. **图生图**: 上传图片 -> 输入提示词(可选) -> 调整参数 -> 点击「生成图片」
3. **文生视频**: 输入视频描述 -> 设置时长/分辨率 -> 点击「生成视频」
4. **图生视频**: 上传图片 -> 设置运动参数 -> 点击「生成视频」
5. **多图关键帧动画**: 上传多张图片 -> 设置过渡风格 -> 点击「生成动画」
6. **历史记录**: 查看/筛选/清空生成历史

### 查看生成结果

- 图片/视频直接在界面中预览
- 文件自动保存到项目 `output/` 目录
- 支持从界面下载

---

## 打包为 EXE（Windows）

### 一键打包

双击运行 `build.bat`，或在命令行执行：

```bash
build.bat
```

打包完成后，可执行文件位于 `dist\CHQ-Agnes-Studio-IDE.exe`

### 手动打包

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "CHQ-Agnes-Studio-IDE" --icon assets/icon.ico app.py
```

---

## 项目结构

```
CHQ-Agnes-IDE/
├── app.py              # 主程序入口（Gradio 界面）
├── api_client.py       # Agnes AI API 客户端封装
├── config.py           # 配置管理（API Key、默认参数等）
├── utils.py            # 工具函数（历史记录、文件管理等）
├── requirements.txt    # Python 依赖清单
├── README.md           # 项目说明文档
├── build.bat           # Windows 一键打包脚本
├── config.json         # 运行时配置（自动生成）
├── history.json        # 生成历史记录（自动生成）
├── output/             # 生成文件输出目录（自动生成）
└── assets/
    └── icon.ico        # 应用图标
```

---

## API 信息

- **API Base URL**: `https://api.agnes-ai.com/v1`
- **协议**: OpenAI 兼容格式
- **认证**: Bearer Token (API Key)

### 接口端点

| 功能 | 方法 | 端点 |
|------|------|------|
| 文生图 | POST | `/images/generations` |
| 图生图 | POST | `/images/edits` |
| 文生视频 | POST | `/videos/generations` |
| 图生视频 | POST | `/videos/edits` |
| 多图动画 | POST | `/videos/generations` |

---

## 关于 CHQ Technologies Inc.

**CHQ Technologies Inc.** 致力于 AI 创作工具的开发与推广，让每个人都能轻松使用 AI 技术进行图像与视频创作。

- 产品名：CHQ Agnes Studio IDE
- 版本：v1.0.0
- 开发者：Richard Chen (Chenhongqiang)
- 许可：All Rights Reserved

---

## 许可声明

© 2026 Richard Chen Chenhongqiang. All Rights Reserved.

本软件仅供学习和研究使用。使用本软件调用第三方 API 时，请遵守对应 API 的服务条款和使用政策。
