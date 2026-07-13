# -*- coding: utf-8 -*-
"""
CHQ Agnes Studio IDE - 主程序入口
基于 Gradio 5.x 构建的 AI 图像/视频生成桌面应用
Copyright (c) 2026 Richard Chen Chenhongqiang. All Rights Reserved.
"""

import gradio as gr
from api_client import AgnesAIClient
from config import (
    APP_NAME,
    APP_VERSION,
    COMPANY_NAME,
    COPYRIGHT,
    IMAGE_SIZES,
    IMAGE_STYLES,
    VIDEO_DURATIONS,
    VIDEO_FPS,
    VIDEO_RESOLUTIONS,
    OUTPUT_DIR,
    get_all_api_keys,
    get_active_api_key,
    set_active_api_key,
    get_welcome_message,
    get_last_params,
    save_last_params,
    PRESET_API_KEYS,
)
from utils import (
    add_history_record,
    clear_history,
    format_history_for_display,
    generate_output_filename,
    get_file_size_str,
    get_output_files,
    load_history,
    truncate_prompt,
)

# ============================================================
# 自定义 CSS 深色主题
# ============================================================
CUSTOM_CSS = """
:root {
    --primary-hue: 220;
}

/* 全局背景 */
.gradio-container {
    background: linear-gradient(135deg, #0f0c29 0%, #1a1a3e 50%, #24243e 100%) !important;
    color: #e0e0e0 !important;
    font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif !important;
}

/* 标题样式 */
.gr-title {
    font-size: 1.8rem !important;
    font-weight: 700 !important;
    background: linear-gradient(90deg, #00d2ff, #3a7bd5, #00d2ff);
    background-size: 200% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: shine 3s linear infinite;
}

@keyframes shine {
    to { background-position: 200% center; }
}

/* Tab 样式 */
.tab-nav button {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 8px 8px 0 0 !important;
    color: #ccc !important;
    transition: all 0.3s ease !important;
}

.tab-nav button.selected {
    background: rgba(58, 123, 213, 0.3) !important;
    border-bottom: 2px solid #3a7bd5 !important;
    color: #fff !important;
}

.tab-nav button:hover {
    background: rgba(58, 123, 213, 0.2) !important;
    color: #fff !important;
}

/* 面板样式 */
.panel {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 12px !important;
    padding: 20px !important;
}

/* 按钮样式 */
.gr-button-primary {
    background: linear-gradient(135deg, #3a7bd5, #00d2ff) !important;
    border: none !important;
    border-radius: 8px !important;
    color: #fff !important;
    font-weight: 600 !important;
    transition: all 0.3s ease !important;
}

.gr-button-primary:hover {
    background: linear-gradient(135deg, #00d2ff, #3a7bd5) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 15px rgba(58, 123, 213, 0.4) !important;
}

/* 输入框样式 */
.gr-input, .gr-textbox {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 8px !important;
    color: #e0e0e0 !important;
}

.gr-input:focus, .gr-textbox:focus {
    border-color: #3a7bd5 !important;
    box-shadow: 0 0 0 2px rgba(58, 123, 213, 0.2) !important;
}

/* 下拉选择框 */
.gr-dropdown {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 8px !important;
}

/* 滑块样式 */
.gr-slider input[type="range"] {
    accent-color: #3a7bd5 !important;
}

/* 版权信息 */
.footer-info {
    text-align: center;
    padding: 16px;
    background: rgba(0,0,0,0.2);
    border-top: 1px solid rgba(255,255,255,0.05);
    font-size: 0.85rem;
    color: #888;
}

/* 欢迎信息 */
.welcome-box {
    background: linear-gradient(135deg, rgba(58,123,213,0.15), rgba(0,210,255,0.1));
    border: 1px solid rgba(58,123,213,0.3);
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 16px;
}

/* Markdown 渲染 */
.markdown-text {
    line-height: 1.6 !important;
}

/* 进度条 */
.progress-bar {
    height: 4px !important;
    background: rgba(255,255,255,0.1) !important;
    border-radius: 2px !important;
    overflow: hidden !important;
}
"""


# ============================================================
# 核心生成函数
# ============================================================

def get_current_client(api_key_label: str = None, custom_key: str = "") -> AgnesAIClient:
    """获取当前配置的 API 客户端"""
    if custom_key and custom_key.startswith("sk-"):
        return AgnesAIClient(api_key=custom_key)
    elif api_key_label:
        all_keys = get_all_api_keys()
        key = all_keys.get(api_key_label, get_active_api_key())
        return AgnesAIClient(api_key=key)
    else:
        return AgnesAIClient()


# --- 文生图 ---
def do_text2img(
    prompt: str,
    size: str,
    quality: str,
    style: str,
    n: int,
    api_key_label: str,
    custom_api_key: str,
    progress=gr.Progress(),
):
    """执行文生图"""
    if not prompt or not prompt.strip():
        return None, "请输入提示词描述"

    progress(0, "正在初始化...")
    try:
        client = get_current_client(api_key_label, custom_api_key)
        prompt = truncate_prompt(prompt)
        progress(0.2, "正在生成图片，请稍候...")

        result = client.text_to_image(
            prompt=prompt,
            size=size,
            quality=quality,
            style=style,
            n=n,
        )

        progress(0.8, "正在下载结果...")
        downloaded = client.download_result(result, prefix=f"text2img")

        # 保存参数和历史
        params = {"size": size, "quality": quality, "style": style, "n": n}
        save_last_params("text2img", params)
        add_history_record("text2img", prompt, params, downloaded)

        progress(1.0, "完成！")

        if downloaded:
            # 返回第一张图片
            info_lines = [f"生成完成！共 {len(downloaded)} 张图片"]
            for f in downloaded:
                info_lines.append(f"  - {f} ({get_file_size_str(f)})")
            return downloaded[0], "\n".join(info_lines)
        else:
            return None, "生成完成，但未获取到图片文件。API 返回内容请查看控制台。"

    except Exception as e:
        error_msg = str(e)
        add_history_record("text2img", prompt, {}, [], "error", error_msg)
        return None, f"生成失败: {error_msg}"


# --- 图生图 ---
def do_img2img(
    input_image,
    prompt: str,
    size: str,
    strength: float,
    style: str,
    n: int,
    api_key_label: str,
    custom_api_key: str,
    progress=gr.Progress(),
):
    """执行图生图"""
    if input_image is None:
        return None, "请上传一张输入图片"

    progress(0, "正在初始化...")
    try:
        client = get_current_client(api_key_label, custom_api_key)

        # Gradio 传入的是文件路径或 numpy 数组
        import numpy as np
        if isinstance(input_image, np.ndarray):
            from PIL import Image
            img = Image.fromarray(input_image)
            temp_path = generate_output_filename("temp_input", "png")
            img.save(temp_path)
            input_path = temp_path
        else:
            input_path = input_image if isinstance(input_image, str) else str(input_image)

        if prompt:
            prompt = truncate_prompt(prompt)

        progress(0.2, "正在生成图片，请稍候...")

        result = client.image_to_image(
            image_path=input_path,
            prompt=prompt,
            size=size,
            strength=strength,
            style=style,
            n=n,
        )

        progress(0.8, "正在下载结果...")
        downloaded = client.download_result(result, prefix=f"img2img")

        params = {"size": size, "strength": strength, "style": style, "n": n}
        save_last_params("img2img", params)
        add_history_record("img2img", prompt or "(无提示词)", params, downloaded)

        progress(1.0, "完成！")

        if downloaded:
            info_lines = [f"生成完成！共 {len(downloaded)} 张图片"]
            for f in downloaded:
                info_lines.append(f"  - {f} ({get_file_size_str(f)})")
            return downloaded[0], "\n".join(info_lines)
        else:
            return None, "生成完成，但未获取到图片文件。"

    except Exception as e:
        error_msg = str(e)
        add_history_record("img2img", prompt or "(无提示词)", {}, [], "error", error_msg)
        return None, f"生成失败: {error_msg}"


# --- 文生视频 ---
def do_text2video(
    prompt: str,
    duration: int,
    resolution: str,
    fps: int,
    audio_prompt: str,
    api_key_label: str,
    custom_api_key: str,
    progress=gr.Progress(),
):
    """执行文生视频"""
    if not prompt or not prompt.strip():
        return None, "请输入视频描述提示词"

    progress(0, "正在初始化...")
    try:
        client = get_current_client(api_key_label, custom_api_key)
        prompt = truncate_prompt(prompt)

        def progress_cb(val, status):
            pct = max(0.1, min(0.95, val / 100.0))
            progress(pct, f"视频生成中... 进度: {val}% | 状态: {status}")

        progress(0.1, "正在提交视频生成任务...")

        result = client.text_to_video(
            prompt=prompt,
            duration=duration,
            resolution=resolution,
            fps=fps,
            audio_prompt=audio_prompt,
            progress_callback=progress_cb,
        )

        progress(0.85, "正在下载视频...")
        downloaded = client.download_result(result, prefix=f"text2video")

        params = {"duration": duration, "resolution": resolution, "fps": fps}
        save_last_params("text2video", params)
        add_history_record("text2video", prompt, params, downloaded)

        progress(1.0, "完成！")

        if downloaded:
            info_lines = [f"视频生成完成！"]
            for f in downloaded:
                info_lines.append(f"  - {f} ({get_file_size_str(f)})")
            return downloaded[0], "\n".join(info_lines)
        else:
            return None, "视频生成完成，但未获取到文件。"

    except Exception as e:
        error_msg = str(e)
        add_history_record("text2video", prompt, {}, [], "error", error_msg)
        return None, f"视频生成失败: {error_msg}"


# --- 图生视频 ---
def do_img2video(
    input_image,
    prompt: str,
    duration: int,
    resolution: str,
    fps: int,
    motion_strength: float,
    api_key_label: str,
    custom_api_key: str,
    progress=gr.Progress(),
):
    """执行图生视频"""
    if input_image is None:
        return None, "请上传一张输入图片"

    progress(0, "正在初始化...")
    try:
        client = get_current_client(api_key_label, custom_api_key)

        import numpy as np
        if isinstance(input_image, np.ndarray):
            from PIL import Image
            img = Image.fromarray(input_image)
            temp_path = generate_output_filename("temp_input", "png")
            img.save(temp_path)
            input_path = temp_path
        else:
            input_path = input_image if isinstance(input_image, str) else str(input_image)

        if prompt:
            prompt = truncate_prompt(prompt)

        def progress_cb(val, status):
            pct = max(0.1, min(0.95, val / 100.0))
            progress(pct, f"视频生成中... 进度: {val}% | 状态: {status}")

        progress(0.1, "正在提交视频生成任务...")

        result = client.image_to_video(
            image_path=input_path,
            prompt=prompt,
            duration=duration,
            resolution=resolution,
            fps=fps,
            motion_strength=motion_strength,
            progress_callback=progress_cb,
        )

        progress(0.85, "正在下载视频...")
        downloaded = client.download_result(result, prefix=f"img2video")

        params = {"duration": duration, "resolution": resolution, "fps": fps, "motion_strength": motion_strength}
        save_last_params("img2video", params)
        add_history_record("img2video", prompt or "(无提示词)", params, downloaded)

        progress(1.0, "完成！")

        if downloaded:
            info_lines = [f"视频生成完成！"]
            for f in downloaded:
                info_lines.append(f"  - {f} ({get_file_size_str(f)})")
            return downloaded[0], "\n".join(info_lines)
        else:
            return None, "视频生成完成，但未获取到文件。"

    except Exception as e:
        error_msg = str(e)
        add_history_record("img2video", prompt or "(无提示词)", {}, [], "error", error_msg)
        return None, f"视频生成失败: {error_msg}"


# --- 多图关键帧动画 ---
def do_keyframe(
    input_images,
    prompt: str,
    duration: int,
    resolution: str,
    fps: int,
    transition_style: str,
    api_key_label: str,
    custom_api_key: str,
    progress=gr.Progress(),
):
    """执行多图关键帧动画"""
    if not input_images:
        return None, "请上传至少 2 张关键帧图片"

    import numpy as np
    image_paths = []
    for idx, img in enumerate(input_images):
        if isinstance(img, np.ndarray):
            from PIL import Image
            pil_img = Image.fromarray(img)
            temp_path = generate_output_filename(f"keyframe_input_{idx}", "png")
            pil_img.save(temp_path)
            image_paths.append(temp_path)
        else:
            image_paths.append(img if isinstance(img, str) else str(img))

    if len(image_paths) < 2:
        return None, "至少需要上传 2 张关键帧图片"

    progress(0, "正在初始化...")
    try:
        client = get_current_client(api_key_label, custom_api_key)
        if prompt:
            prompt = truncate_prompt(prompt)

        def progress_cb(val, status):
            pct = max(0.1, min(0.95, val / 100.0))
            progress(pct, f"动画生成中... 进度: {val}% | 状态: {status}")

        progress(0.1, "正在提交动画生成任务...")

        result = client.keyframe_animation(
            image_paths=image_paths,
            prompt=prompt,
            duration=duration,
            resolution=resolution,
            fps=fps,
            transition_style=transition_style,
            progress_callback=progress_cb,
        )

        progress(0.85, "正在下载动画...")
        downloaded = client.download_result(result, prefix=f"keyframe")

        params = {
            "duration": duration,
            "resolution": resolution,
            "fps": fps,
            "transition_style": transition_style,
            "num_frames": len(image_paths),
        }
        save_last_params("keyframe", params)
        add_history_record("keyframe", prompt or "(无提示词)", params, downloaded)

        progress(1.0, "完成！")

        if downloaded:
            info_lines = [f"动画生成完成！共 {len(image_paths)} 个关键帧"]
            for f in downloaded:
                info_lines.append(f"  - {f} ({get_file_size_str(f)})")
            return downloaded[0], "\n".join(info_lines)
        else:
            return None, "动画生成完成，但未获取到文件。"

    except Exception as e:
        error_msg = str(e)
        add_history_record("keyframe", prompt or "(无提示词)", {}, [], "error", error_msg)
        return None, f"动画生成失败: {error_msg}"


# ============================================================
# 历史记录与设置
# ============================================================

def refresh_history(module_filter: str = "all"):
    """刷新历史记录显示"""
    history = load_history()
    if module_filter == "all":
        lines = format_history_for_display(history)
    else:
        lines = format_history_for_display(history, module_filter)
    if not lines:
        return "暂无历史记录"
    return "\n".join(lines[:50])  # 最多显示 50 条


def do_clear_history():
    """清空历史记录"""
    if clear_history():
        return "历史记录已清空"
    return "清空失败"


def on_api_key_change(api_key_label: str, custom_key: str):
    """API Key 切换事件"""
    if custom_key and custom_key.startswith("sk-"):
        return f"当前使用自定义 API Key: {custom_key[:10]}...{custom_key[-4:]}"
    elif api_key_label:
        set_active_api_key(api_key_label)
        return f"当前使用: {api_key_label}"
    return "请选择 API Key"


# ============================================================
# 构建 Gradio 界面
# ============================================================

def build_app():
    """构建 Gradio 应用"""

    # 加载上次参数
    last_text2img = get_last_params("text2img")
    last_img2img = get_last_params("img2img")
    last_text2video = get_last_params("text2video")
    last_img2video = get_last_params("img2video")
    last_keyframe = get_last_params("keyframe")

    # API Key 选择
    api_key_labels = list(PRESET_API_KEYS.keys()) + ["自定义输入"]

    with gr.Blocks(
        title=APP_NAME,
        theme=gr.themes.Soft(),
        css=CUSTOM_CSS,
    ) as app:

        # ---- 标题栏 ----
        gr.Markdown(
            f"# {APP_NAME} {APP_VERSION}",
            elem_classes=["gr-title"],
        )

        # ---- 欢迎信息 ----
        with gr.Row():
            with gr.Column(scale=1):
                welcome_md = gr.Markdown(
                    value=f"### Welcome to {APP_NAME}\n\n"
                          f"**{COMPANY_NAME}** | {COPYRIGHT}\n\n"
                          f"本程序基于 **Agnes AI API** 提供 AI 图像与视频生成能力。\n"
                          f"支持功能：文生图、图生图、文生视频、图生视频、多图关键帧动画\n\n"
                          f"> 访问地址: http://localhost:7860",
                    elem_classes=["welcome-box"],
                )

        # ---- API Key 设置 ----
        with gr.Row():
            with gr.Column(scale=3):
                api_key_dd = gr.Dropdown(
                    choices=api_key_labels,
                    value="Agnes AI-chenhongqiang",
                    label="API Key 预设",
                    interactive=True,
                )
            with gr.Column(scale=5):
                api_key_input = gr.Textbox(
                    label="自定义 API Key（以 sk- 开头）",
                    placeholder="sk-xxxx... 留空则使用上方预设",
                    interactive=True,
                    type="text",
                )
            with gr.Column(scale=2):
                api_status = gr.Textbox(
                    label="API 状态",
                    value="当前使用: Agnes AI-chenhongqiang",
                    interactive=False,
                )

        api_key_dd.change(
            fn=on_api_key_change,
            inputs=[api_key_dd, api_key_input],
            outputs=[api_status],
        )
        api_key_input.change(
            fn=on_api_key_change,
            inputs=[api_key_dd, api_key_input],
            outputs=[api_status],
        )

        # ---- 功能 Tabs ----
        with gr.Tabs():

            # ===== Tab 1: 文生图 =====
            with gr.Tab("文生图 (Text to Image)"):
                with gr.Row():
                    with gr.Column(scale=1):
                        t2i_prompt = gr.Textbox(
                            label="提示词 (Prompt)",
                            placeholder="请描述您想生成的图片，例如：一只可爱的猫咪坐在月光下",
                            lines=4,
                            max_lines=10,
                        )
                        with gr.Row():
                            t2i_size = gr.Dropdown(
                                choices=IMAGE_SIZES,
                                value=last_text2img.get("size", "1024x1024"),
                                label="图片尺寸",
                            )
                            t2i_style = gr.Dropdown(
                                choices=IMAGE_STYLES,
                                value=last_text2img.get("style", "natural"),
                                label="风格",
                            )
                        with gr.Row():
                            t2i_quality = gr.Dropdown(
                                choices=["standard", "hd"],
                                value=last_text2img.get("quality", "standard"),
                                label="质量",
                            )
                            t2i_n = gr.Slider(
                                minimum=1, maximum=4, step=1,
                                value=last_text2img.get("n", 1),
                                label="生成数量",
                            )
                        t2i_btn = gr.Button("生成图片", variant="primary", size="lg")
                    with gr.Column(scale=1):
                        t2i_output = gr.Image(label="生成结果", type="filepath", height=400)
                        t2i_info = gr.Textbox(label="输出信息", lines=4, interactive=False)

                t2i_btn.click(
                    fn=do_text2img,
                    inputs=[
                        t2i_prompt, t2i_size, t2i_quality, t2i_style, t2i_n,
                        api_key_dd, api_key_input,
                    ],
                    outputs=[t2i_output, t2i_info],
                )

            # ===== Tab 2: 图生图 =====
            with gr.Tab("图生图 (Image to Image)"):
                with gr.Row():
                    with gr.Column(scale=1):
                        i2i_input = gr.Image(label="输入图片", type="numpy", height=300)
                        i2i_prompt = gr.Textbox(
                            label="提示词 (可选)",
                            placeholder="描述您期望的修改方向（留空则自动增强）",
                            lines=3,
                        )
                        with gr.Row():
                            i2i_size = gr.Dropdown(
                                choices=IMAGE_SIZES,
                                value=last_img2img.get("size", "1024x1024"),
                                label="输出尺寸",
                            )
                            i2i_style = gr.Dropdown(
                                choices=IMAGE_STYLES,
                                value=last_img2img.get("style", "natural"),
                                label="风格",
                            )
                        with gr.Row():
                            i2i_strength = gr.Slider(
                                minimum=0.0, maximum=1.0, step=0.05,
                                value=last_img2img.get("strength", 0.7),
                                label="变化强度",
                            )
                            i2i_n = gr.Slider(
                                minimum=1, maximum=4, step=1,
                                value=last_img2img.get("n", 1),
                                label="生成数量",
                            )
                        i2i_btn = gr.Button("生成图片", variant="primary", size="lg")
                    with gr.Column(scale=1):
                        i2i_output = gr.Image(label="生成结果", type="filepath", height=400)
                        i2i_info = gr.Textbox(label="输出信息", lines=4, interactive=False)

                i2i_btn.click(
                    fn=do_img2img,
                    inputs=[
                        i2i_input, i2i_prompt, i2i_size, i2i_strength, i2i_style, i2i_n,
                        api_key_dd, api_key_input,
                    ],
                    outputs=[i2i_output, i2i_info],
                )

            # ===== Tab 3: 文生视频 =====
            with gr.Tab("文生视频 (Text to Video)"):
                with gr.Row():
                    with gr.Column(scale=1):
                        v2v_prompt = gr.Textbox(
                            label="视频描述 (Prompt)",
                            placeholder="请详细描述您想生成的视频内容，包括场景、动作、镜头运动等",
                            lines=5,
                            max_lines=10,
                        )
                        v2v_audio = gr.Textbox(
                            label="音频描述 (可选)",
                            placeholder="描述视频配乐或音效（留空则自动生成）",
                            lines=2,
                        )
                        with gr.Row():
                            v2v_duration = gr.Dropdown(
                                choices=VIDEO_DURATIONS,
                                value=last_text2video.get("duration", 10),
                                label="时长 (秒)",
                            )
                            v2v_res = gr.Dropdown(
                                choices=VIDEO_RESOLUTIONS,
                                value=last_text2video.get("resolution", "1080p"),
                                label="分辨率",
                            )
                            v2v_fps = gr.Dropdown(
                                choices=VIDEO_FPS,
                                value=last_text2video.get("fps", 24),
                                label="帧率",
                            )
                        v2v_btn = gr.Button("生成视频", variant="primary", size="lg")
                    with gr.Column(scale=1):
                        v2v_output = gr.Video(label="生成结果", height=400)
                        v2v_info = gr.Textbox(label="输出信息", lines=4, interactive=False)

                v2v_btn.click(
                    fn=do_text2video,
                    inputs=[
                        v2v_prompt, v2v_duration, v2v_res, v2v_fps, v2v_audio,
                        api_key_dd, api_key_input,
                    ],
                    outputs=[v2v_output, v2v_info],
                )

            # ===== Tab 4: 图生视频 =====
            with gr.Tab("图生视频 (Image to Video)"):
                with gr.Row():
                    with gr.Column(scale=1):
                        iv_input = gr.Image(label="输入图片", type="numpy", height=300)
                        iv_prompt = gr.Textbox(
                            label="运动描述 (可选)",
                            placeholder="描述图片中的运动方式，如：镜头缓慢推进、人物缓缓转身等",
                            lines=3,
                        )
                        with gr.Row():
                            iv_duration = gr.Dropdown(
                                choices=VIDEO_DURATIONS,
                                value=last_img2video.get("duration", 10),
                                label="时长 (秒)",
                            )
                            iv_res = gr.Dropdown(
                                choices=VIDEO_RESOLUTIONS,
                                value=last_img2video.get("resolution", "1080p"),
                                label="分辨率",
                            )
                            iv_fps = gr.Dropdown(
                                choices=VIDEO_FPS,
                                value=last_img2video.get("fps", 24),
                                label="帧率",
                            )
                        iv_motion = gr.Slider(
                            minimum=0.0, maximum=1.0, step=0.05,
                            value=last_img2video.get("motion_strength", 0.5),
                            label="运动强度",
                        )
                        iv_btn = gr.Button("生成视频", variant="primary", size="lg")
                    with gr.Column(scale=1):
                        iv_output = gr.Video(label="生成结果", height=400)
                        iv_info = gr.Textbox(label="输出信息", lines=4, interactive=False)

                iv_btn.click(
                    fn=do_img2video,
                    inputs=[
                        iv_input, iv_prompt, iv_duration, iv_res, iv_fps, iv_motion,
                        api_key_dd, api_key_input,
                    ],
                    outputs=[iv_output, iv_info],
                )

            # ===== Tab 5: 多图关键帧动画 =====
            with gr.Tab("多图关键帧动画 (Keyframe)"):
                with gr.Row():
                    with gr.Column(scale=1):
                        kf_input = gr.Gallery(
                            label="关键帧图片（按顺序排列，至少 2 张）",
                            type="numpy",
                            columns=4,
                            height=280,
                            allow_preview=True,
                        )
                        kf_prompt = gr.Textbox(
                            label="动画描述 (可选)",
                            placeholder="描述关键帧之间的过渡效果（留空则使用自动过渡）",
                            lines=3,
                        )
                        with gr.Row():
                            kf_duration = gr.Dropdown(
                                choices=VIDEO_DURATIONS,
                                value=last_keyframe.get("duration", 10),
                                label="总时长 (秒)",
                            )
                            kf_res = gr.Dropdown(
                                choices=VIDEO_RESOLUTIONS,
                                value=last_keyframe.get("resolution", "1080p"),
                                label="分辨率",
                            )
                            kf_fps = gr.Dropdown(
                                choices=VIDEO_FPS,
                                value=last_keyframe.get("fps", 24),
                                label="帧率",
                            )
                        kf_transition = gr.Dropdown(
                            choices=["smooth", "cut", "fade", "morph"],
                            value=last_keyframe.get("transition_style", "smooth"),
                            label="过渡风格",
                        )
                        kf_btn = gr.Button("生成动画", variant="primary", size="lg")
                    with gr.Column(scale=1):
                        kf_output = gr.Video(label="生成结果", height=400)
                        kf_info = gr.Textbox(label="输出信息", lines=4, interactive=False)

                kf_btn.click(
                    fn=do_keyframe,
                    inputs=[
                        kf_input, kf_prompt, kf_duration, kf_res, kf_fps, kf_transition,
                        api_key_dd, api_key_input,
                    ],
                    outputs=[kf_output, kf_info],
                )

            # ===== Tab 6: 历史记录 =====
            with gr.Tab("历史记录"):
                with gr.Row():
                    with gr.Column(scale=3):
                        history_filter = gr.Dropdown(
                            choices=["all", "text2img", "img2img", "text2video", "img2video", "keyframe"],
                            value="all",
                            label="模块筛选",
                        )
                        history_display = gr.Textbox(
                            label="历史记录",
                            lines=20,
                            interactive=False,
                            value=refresh_history("all"),
                        )
                    with gr.Column(scale=1):
                        refresh_btn = gr.Button("刷新记录", variant="secondary")
                        clear_btn = gr.Button("清空记录", variant="stop")

                refresh_btn.click(
                    fn=refresh_history,
                    inputs=[history_filter],
                    outputs=[history_display],
                )
                history_filter.change(
                    fn=refresh_history,
                    inputs=[history_filter],
                    outputs=[history_display],
                )
                clear_btn.click(
                    fn=do_clear_history,
                    outputs=[history_display],
                )

        # ---- 底部版权信息 ----
        gr.Markdown(
            f"\n---\n"
            f"<div class='footer-info'>\n"
            f"<b>{APP_NAME}</b> {APP_VERSION} | {COMPANY_NAME}<br>\n"
            f"{COPYRIGHT}<br>\n"
            f"Powered by Agnes AI API (https://api.agnes-ai.com)\n"
            f"</div>\n",
            elem_classes=["footer-info"],
        )

    return app


# ============================================================
# 主入口
# ============================================================

if __name__ == "__main__":
    # 打印欢迎信息到控制台
    print(get_welcome_message())
    print(f"输出目录: {OUTPUT_DIR}")
    print(f"启动 Web 界面: http://localhost:7860")
    print("=" * 50)

    # 构建并启动应用
    app = build_app()
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        inbrowser=True,
        show_error=True,
    )
