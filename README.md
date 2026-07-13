# CHQ Agnes Studio IDE v2.0.0

CHQ Technologies Inc. | (c) 2026 Richard Chen Chenhongqiang. All Rights Reserved.

---

## 简介

**CHQ Agnes Studio IDE** 是一款基于 **Agnes AI API** 的 AI 创意桌面应用，集图像生成、视频生成、AI 对话、故事创作于一体。

- 基于 Agnes AI 官方 API (apihub.agnes-ai.com)
- 真正的桌面应用（Edge/Chrome --app 模式 + 本地 HTTP 服务器）
- 7 大功能模块：文生图、图生图、文生视频、图生视频、多图关键帧动画、AI 故事编剧、故事视频生成
- 深色科技感 UI，中文界面
- 支持 PyInstaller 打包为独立 EXE + NSIS 安装包

---

## 文件结构

```
CHQ-Agnes-IDE/
├── main.py              # 桌面应用入口（Edge --app 模式 + 本地 HTTP 服务器）
├── index.html           # 完整 UI（7 个功能模块，单页面应用）
├── api_client.py        # Agnes API Python 封装（文生图/图生图/文生视频/图生视频/对话/故事编剧）
├── config.py            # v2.0.0 配置（品牌、API、模型、视频参数）
├── requirements.txt     # Python 依赖
├── build.bat            # PyInstaller + NSIS 安装包构建脚本
├── version_info.txt     # Windows EXE 元数据
├── installer.nsi        # NSIS 安装脚本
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

应用将自动启动本地 HTTP 服务器并用 Edge/Chrome --app 模式打开桌面窗口。

### 3. 打包为 EXE + 安装包

```bash
build.bat
```

打包完成后：
- EXE 文件：`dist\CHQ-Agnes-Studio-IDE.exe`
- 安装包：`CHQ-Agnes-Studio-IDE-Setup.exe`（需要安装 NSIS）

---

## 功能模块（7 个）

### 1. 文生图
- 模型：`agnes-image-2.1-flash`
- API：`POST /v1/images/generations`
- 参数：分辨率 (1K/2K/4K)、宽高比 (16:9/9:16/1:1 等)
- 生成图片可直接用于图生图、图生视频或关键帧动画

### 2. 图生图
- 模型：`agnes-image-2.1-flash` (带 `extra_body`)
- API：`POST /v1/images/generations` (带 `extra_body.image`)
- 输入参考图片 URL + 提示词，生成新图片

### 3. 文生视频（异步）
- 模型：`agnes-video-v2.0`
- API：`POST /v1/videos` (异步)
- 轮询：`GET /agnesapi?video_id=task_xxx` (每 10 秒一次，最多 60 次)
- 参数：分辨率、帧数 (8n+1)、帧率
- 支持进度条显示

### 4. 图生视频
- 模型：`agnes-video-v2.0` (带 `image` 字段)
- API：`POST /v1/videos` (带 `image`)
- 输入图片 URL + 提示词，生成视频

### 5. 多图关键帧动画
- 添加多张图片作为关键帧
- 设置显示时长和过渡时长
- Canvas 渲染交叉淡入淡出动画
- 支持导出为 WebM 视频（MediaRecorder API）

### 6. AI 故事编剧
- 模型：`agnes-2.0-flash`
- API：`POST /v1/chat/completions`
- 输入主题 + 场景数量，AI 自动生成分镜剧本
- 每个场景包含中文描述和英文图片生成提示词
- 可直接发送到故事视频模块

### 7. 故事视频生成
- 根据剧本自动生成完整故事视频
- 阶段 1：为每个场景生成图片（文生图）
- 阶段 2：为每个场景图片生成视频片段（图生视频 + 异步轮询）
- 显示整体进度和每个场景的状态

---

## Agnes API 配置

- **Base URL**: `https://apihub.agnes-ai.com/v1`
- **视频轮询**: `https://apihub.agnes-ai.com/agnesapi?video_id=task_xxx`
- **图片模型**: `agnes-image-2.1-flash`
- **视频模型**: `agnes-video-v2.0`
- **对话模型**: `agnes-2.0-flash`
- **API Keys**: 已内置 2 个 Key（config.py 中配置）

### API 调用示例

**文生图：**
```json
POST /v1/images/generations
{"model":"agnes-image-2.1-flash","prompt":"...","size":"2K","ratio":"16:9"}
```

**图生图：**
```json
POST /v1/images/generations
{"model":"agnes-image-2.1-flash","prompt":"...","size":"2K","ratio":"16:9",
 "extra_body":{"image":["https://url"],"response_format":"url"}}
```

**文生视频：**
```json
POST /v1/videos
{"model":"agnes-video-v2.0","prompt":"...","width":1152,"height":768,"num_frames":121,"frame_rate":24}
```
> num_frames 必须是 8n+1（如 49, 73, 97, 121, 145, 169, 193）

**图生视频：**
```json
POST /v1/videos
{"model":"agnes-video-v2.0","prompt":"...","image":"https://url","width":1152,"height":768,"num_frames":121,"frame_rate":24}
```

**AI 对话：**
```json
POST /v1/chat/completions
{"model":"agnes-2.0-flash","messages":[{"role":"user","content":"..."}]}
```

---

## 技术架构

### 本地 HTTP 服务器
`main.py` 启动一个自定义 HTTP 服务器，同时处理：
- 静态文件服务（`index.html`）
- API 代理（`/api/*` 端点转发到 Agnes API，避免 CORS 问题）

### API 端点
| 路径 | 方法 | 功能 |
|------|------|------|
| `/api/text2img` | POST | 文生图 |
| `/api/img2img` | POST | 图生图 |
| `/api/text2video` | POST | 文生视频（提交任务） |
| `/api/img2video` | POST | 图生视频（提交任务） |
| `/api/video_status` | GET | 查询视频生成状态 |
| `/api/chat` | POST | AI 对话 |
| `/api/story` | POST | AI 故事编剧 |
| `/api/download` | POST | 下载文件到本地 |

### 特性
- **3 次重试机制**：所有 API 调用支持自动重试，指数退避
- **User-Agent 头**：避免 403 拦截
- **异步轮询**：视频生成支持每 10 秒轮询，最多 60 次
- **文件下载**：支持下载图片/视频到本地 output 目录

---

## 技术栈

- **Python**: 后端 HTTP 服务器 + API 客户端
- **HTML/CSS/JS**: 前端单页面应用（深色科技感 UI）
- **Edge/Chrome --app**: 桌面窗口模式
- **Agnes AI API**: 图像生成、视频生成、AI 对话
- **PyInstaller**: 打包为独立 Windows EXE
- **NSIS**: Windows 安装包

---

## 注意事项

1. **网络连接**：本应用需要联网访问 Agnes AI API
2. **浏览器要求**：需要安装 Microsoft Edge 或 Google Chrome
3. **视频生成时间**：视频生成通常需要 1-5 分钟，请耐心等待
4. **num_frames 限制**：视频帧数必须是 8n+1（49/73/97/121/145/169/193）
5. **故事视频**：故事视频生成涉及多步骤（生图+生视频），耗时较长
6. **关键帧动画导出**：需要浏览器支持 MediaRecorder API

---

## 打包说明

### PyInstaller 打包
```bash
python -m PyInstaller --onefile --windowed ^
    --name "CHQ-Agnes-Studio-IDE" ^
    --version-file version_info.txt ^
    --add-data "index.html;." ^
    main.py
```

### NSIS 安装包
需要安装 [NSIS](https://nsis.sourceforge.io/)，然后运行：
```bash
makensis installer.nsi
```

安装包将创建：
- 开始菜单快捷方式
- 桌面快捷方式
- Windows 卸载注册表项

---

## 版权

Copyright (c) 2026 Richard Chen Chenhongqiang. All Rights Reserved.

CHQ Technologies Inc.
