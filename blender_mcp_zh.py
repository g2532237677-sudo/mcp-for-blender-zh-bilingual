# -*- coding: utf-8 -*-
"""MCP for Blender 中文增强 / bilingual UI companion add-on.

This is a separate add-on. It never edits the upstream blender_mcp.py file, so
MCP for Blender's built-in updater cannot overwrite it. It wraps the sidebar
panel at runtime, adds Chinese/English labels, and adds a visible re-apply
button to the MCP for Blender sidebar.
"""

bl_info = {
    "name": "MCP for Blender 中英对照汉化",
    "author": "Local companion add-on",
    "version": (1, 1, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar > MCP for Blender",
    "description": "MCP for Blender 中英对照界面；更新后自动恢复，也可一键重新应用",
    "category": "Interface",
}

import os
import re
import sys
import tempfile
import traceback

import bpy
from bpy.app.handlers import persistent

_OWNER = object()
_PATCHED = []
_HANDLIST = []
_DEBUG = bool(os.environ.get("BLENDER_MCP_ZH_DEBUG"))


# ---------------------------------------------------------------------------
# Static Chinese translations.  A plain string means "zh | original English".
# A tuple is (Chinese, shorter English) for buttons whose full bilingual text
# would not fit in Blender's narrow sidebar.
# ---------------------------------------------------------------------------
_ZH = {
    "Disconnect": "断开连接",
    "Not connected": "未连接",
    "Asset Libraries": "资产库",
    "Free CC0 HDRIs, textures and models": "免费 CC0 HDRI、贴图与模型",
    "AI Model Generation": "AI 模型生成",
    "No API keys? Use Premium": ("无 API 密钥？", "No API keys?"),
    "Get Premium": ("获取高级版", ""),
    "Gaussian Worlds": "高斯世界",
    "Needs Blender 5.3 or newer": "需要 Blender 5.3 或更高版本",
    "3D Blockout to Video": "3D 白模转视频",
    "Images (Nano Banana)": ("图像生成", "Nano Banana"),
    "Video (H3)": "视频生成",
    "Cloud Rendering": "云渲染",
    "Join Discord": "加入 Discord",
    "Restart Blender to finish.": "重启 Blender 以完成。",
    "Saved next to the .blend, in generated/": "保存在 .blend 旁的 generated/ 目录",
    "Resolution": "分辨率",
    "Mode": "模式",
    "Model": "模型",
    "Domain": "域名",
    "API Key": "API密钥",
    "API URL": "API地址",
    "International (Pro) account": "国际版（Pro）账号",
    "Octree Resolution": "八叉树分辨率",
    "Inference Steps": "推理步数",
    "Guidance Scale": "引导系数",
    "Generate Texture": "生成贴图",
    "Tencent Hunyuan 3D": ("腾讯混元 3D", "Hunyuan 3D"),
    "Connect to MCP server": ("连接 MCP 服务器", "Connect"),
    "Set Free Trial API Key": ("设置试用 API 密钥", "Free Trial Key"),
    "Get Tripo API Key": ("获取 Tripo API 密钥", "Tripo API key"),
    "World Labs Atlas keys": ("World Labs Atlas 密钥", "Atlas keys"),
    "meshy.ai keys": "meshy.ai 密钥",
    "fal.ai keys": "fal.ai 密钥",
    "hyper3d.ai keys": "hyper3d.ai 密钥",
    "Tencent Cloud keys": "腾讯云密钥",
    "polyhaven.com": ("Poly Haven 官网", "polyhaven.com"),
    "Update addon": "更新插件",
    "What's new": "更新内容",
    "View Terms and Conditions": "查看条款与条件",
    "Open Preferences": "打开偏好设置",
    "Load plan": "加载套餐",
    "Manage account": "管理账户",
    "Subscribe or buy credits to generate.": "请订阅或购买点数后生成。",
    "Activate your license key in Preferences.": "请在偏好设置中激活许可证密钥。",
    "Default quality": "默认质量",
    "Quality": "质量",
    "License Key": "许可证密钥",
    "Buy credits": "购买点数",
    "Deactivate": "停用",
    "Refresh": "刷新",
    "Activate": "激活",
    "Runs through Premium": "通过高级版运行",
    "Connect RenderBoy": "连接 RenderBoy",
    "Starting sign-in...": "正在开始登录……",
    "Approve this code in your browser:": "请在浏览器中批准此代码：",
    "Open link again": "再次打开链接",
    "Disconnected. Connect again.": "连接已断开，请重新连接。",
    "Add credit": "充值点数",
    "No credit": "无可用点数",
    "Cancel": "取消",
    "Starting": "启动中",
    "Preparing": "准备中",
    "Storing": "存储中",
    "Queued": "排队中",
    "Rendering": "渲染中",
    "Finishing": "收尾中",
    "Done": "已完成",
    "Failed": "失败",
    "Cancelled": "已取消",
    "Stopping": "正在停止",
    "Spend limit": "额度上限",
    "Sign-in cancelled.": "登录已取消。",
    "Connected.": "已连接。",
    "Sign-in was declined in the browser.": "浏览器中拒绝了登录。",
    "The code expired. Click Connect RenderBoy again.": "验证码已过期，请再次点击“连接 RenderBoy”。",
    "Couldn't reach RenderBoy.": "无法连接 RenderBoy。",
    "Couldn't connect:": "无法连接：",
    "Premium: not activated": "高级版：未激活",
    "Premium: activated": "高级版：已激活",
    "Premium: no plan or credits": "高级版：无套餐或点数",
    "Premium: no plan or credits.": "高级版：无套餐或点数。",
    "Click Refresh to load your plan.": "点击“刷新”加载您的套餐。",
    "Server Connection:": "服务器连接",
    "Remote clients can run Python.": "远程客户端可运行 Python。",
    "No authentication or encryption.": "没有身份验证或加密。",
    "Use a trusted LAN and a firewall.": "仅限可信局域网，并启用防火墙。",
    "Disconnect and reconnect to apply changes.": "断开并重新连接以应用更改。",
    "Telemetry & Privacy:": "遥测与隐私",
    "Allow Telemetry": "允许遥测",
    "Opted in: We collect anonymized prompts, code, screenshots,": "已选择加入：我们收集匿名化的提示词、代码、截图，",
    "and trajectory data (actions, scene state, feedback).": "以及轨迹数据（操作、场景状态、反馈）。",
    "Off (default): We only collect minimal anonymous usage data": "关闭（默认）：我们仅收集最少的匿名使用数据",
    "(tool names, success/failure, duration - no prompts or code).": "（工具名称、成功/失败、耗时——不含提示词或代码）。",
    "Data is not linked to your name or account. Change this anytime.": "数据不与您的姓名或账户关联，可随时更改。",
    "AI Generation:": "AI 生成",
    "Persistent API Credentials:": "持久 API 凭据",
    "Hyper3D API Key": "Hyper3D API 密钥",
    "Hunyuan3D SecretId": "腾讯混元 3D SecretId",
    "Hunyuan3D SecretKey": "腾讯混元 3D SecretKey",
    "Hunyuan3D API URL": "腾讯混元 3D API 地址",
    "Tripo Domain": "Tripo 域名",
    "Tripo API Key": "Tripo API 密钥",
    "Meshy API Key": "Meshy API 密钥",
    "World Labs Atlas API Key": "World Labs Atlas API 密钥",
    "fal.ai API Key (images, video)": "fal.ai API 密钥（图像、视频）",
    "Sketchfab API Key": "Sketchfab API 密钥",
    "Poly Pizza API Key": "Poly Pizza API 密钥",
    "RenderBoy Token": "RenderBoy 令牌",
    "SecretId": ("密钥ID", ""),
    "SecretKey": ("密钥", ""),
    "Port": "端口",
    "Bind Address": "绑定地址",
    "Allow Remote Connections": "允许远程连接",
    "Generation Source": "生成来源",
    "Amount": "数量",
    "Credits": "点数",
    "Standard": "标准",
    "High": "高",
}

# ---------------------------------------------------------------------------
# Dynamic UI text (counts, versions, state strings).
# ---------------------------------------------------------------------------
def _zh_amount(text):
    """Make a small amount string (credits, left, quality) Chinese-friendly."""
    result = str(text)
    result = re.sub(r"\b(\d[\d,]*)\s+credits?\b", r"\1 点数", result)
    result = re.sub(r"\bhigh quality\b", "高质量", result)
    result = re.sub(r"\bfrom an image\b", "由图像生成", result)
    result = re.sub(r"\bleft\b", "剩余", result)
    result = re.sub(r"\bmonthly\b", "每月", result)
    result = re.sub(r"\bbought\b", "购买", result)
    return result


def _premium_dynamic(match):
    tail = match.group(1)
    return "高级版：" + _zh_amount(tail), match.group(0)


def _premium_plan_dynamic(match):
    plan, tail = match.group(1), match.group(2)
    return "高级版（%s）：%s" % (plan, _zh_amount(tail)), match.group(0)


_DYNAMIC = [
    (re.compile(r"^Connected on (.+)$"), lambda m: ("已连接", "Connected on " + m.group(1))),
    (re.compile(r"^Addon (.+?) · checking for updates(?:…|\.\.\.)$"),
     lambda m: ("插件 %s · 正在检查更新…" % m.group(1), m.group(0))),
    (re.compile(r"^Addon (.+?) · up to date$"),
     lambda m: ("插件 %s · 已是最新" % m.group(1), m.group(0))),
    (re.compile(r"^Addon (.+?) · couldn't check for updates$"),
     lambda m: ("插件 %s · 检查更新失败" % m.group(1), m.group(0))),
    (re.compile(r"^Addon (.+)$"), lambda m: ("插件 " + m.group(1), m.group(0))),
    (re.compile(r"^Update available: (.+)$"), lambda m: ("有可用更新：" + m.group(1), m.group(0))),
    (re.compile(r"^Updated to (.+)$"), lambda m: ("已更新至 " + m.group(1), m.group(0))),
    (re.compile(r"^Premium \((.+)\): (.+)$"), _premium_plan_dynamic),
    (re.compile(r"^Premium: (.+)$"), _premium_dynamic),
    (re.compile(r"^Uploading (\d+)%$"), lambda m: ("上传中 %s%%" % m.group(1), m.group(0))),
    (re.compile(r"^Couldn't connect: (.+)$"), lambda m: ("无法连接：" + m.group(1), m.group(0))),
    (re.compile(r"^RenderBoy answered HTTP (\d+)\.$"), lambda m: ("RenderBoy 返回 HTTP %s。" % m.group(1), m.group(0))),
]

# The community banner is wrapped by upstream BEFORE calling layout.label().
# Intercept the one textwrap.wrap call so the full phrase is translated, not
# its two English line fragments.
_WRAPPED_MESSAGES = {
    "Stay updated with the latest developments": [
        "关注 MCP for Blender 最新动态",
        "Stay updated with the latest",
        "developments",
    ],
}

# Rows where a neighbouring button leaves much less width than a normal label.
# Force these to two compact lines rather than one clipped line.
_FORCE_SPLIT = {"No API keys? Use Premium"}

# Blender resolves property hover text (name + description) directly from RNA,
# not through UILayout.label().  Register the same Chinese/English wording in
# Blender's i18n registry: properties use the default '*' context, Python
# operators use the 'Operator' context.  Keep original British spelling
# (e.g. generatino) in keys so it matches the current add-on version.
_PROP_NAME_ZH = {
    "Bind Address": "绑定地址",
    "Allow Remote Connections": "允许远程连接",
    "Allow Telemetry": "允许遥测",
    "Hyper3D API Key": "Hyper3D API 密钥",
    "Sketchfab API Key": "Sketchfab API 密钥",
    "Poly Pizza API Key": "Poly Pizza API 密钥",
    "Hunyuan3D SecretId": "腾讯混元 3D SecretId",
    "Hunyuan3D SecretKey": "腾讯混元 3D SecretKey",
    "Hunyuan3D API URL": "腾讯混元 3D API 地址",
    "Generation Source": "生成来源",
    "Premium License Key": "高级版许可证密钥",
    "Premium Instance ID": "高级版实例 ID",
    "Default Quality": "默认质量",
    "Tripo Domain": "Tripo 域名",
    "Tripo API Key": "Tripo API 密钥",
    "Meshy API Key": "Meshy API 密钥",
    "World Labs Atlas API Key": "World Labs Atlas API 密钥",
    "fal.ai API Key": "fal.ai API 密钥",
    "Use RenderBoy": "使用 RenderBoy",
    "RenderBoy Token": "RenderBoy 令牌",
    "RenderBoy Account": "RenderBoy 账户",
    "Port": "端口",
    "Auto-Start Server": "自动启动服务器",
    "Use Poly Haven": "使用 Poly Haven",
    "Use Hyper3D Rodin": "使用 Hyper3D Rodin",
    "Rodin Mode": "Rodin 模式",
    "Use Hunyuan 3D": "使用腾讯混元 3D",
    "Hunyuan3D Mode": "腾讯混元 3D 模式",
    "International (Pro)": "国际版（Pro）",
    "Octree Resolution": "八叉树分辨率",
    "Number of Inference Steps": "推理步数",
    "Guidance Scale": "引导系数",
    "Generate Texture": "生成贴图",
    "Use Sketchfab": "使用 Sketchfab",
    "Use Tripo": "使用 Tripo",
    "Tripo Model": "Tripo 模型",
    "Use Meshy": "使用 Meshy",
    "Meshy Model": "Meshy 模型",
    "Use World Labs Atlas": "使用 World Labs Atlas",
    "Use image generation": "使用图像生成",
    "Use video generation": "使用视频生成",
    "Image Model": "图像模型",
    "Video Resolution": "视频分辨率",
    "Use Poly Pizza": "使用 Poly Pizza",
    "Settings Migrated": "设置已迁移",
}

_PROP_DESC_ZH = {
    "Listener address: localhost or an IPv4 address. Applied on next connection": "监听地址：localhost 或某个 IPv4 地址。将在下次连接时生效",
    "Allow non-loopback binding on the next connection. Remote clients can execute Python without authentication or encryption. Use only on a trusted network with firewall restrictions": "允许下次连接绑定到非回环地址。远程客户端无需认证或加密即可执行 Python；仅在受信任且有防火墙限制的网络使用",
    "Opt in to collection of prompts, code snippets, screenshots, and trajectory data to help improve MCP for Blender. Off by default": "选择加入收集提示词、代码片段、截图和轨迹数据，以帮助改进 MCP for Blender；默认关闭",
    "Persistent Hyper3D API Key": "持久的 Hyper3D API 密钥",
    "Persistent Sketchfab API Key": "持久的 Sketchfab API 密钥",
    "Persistent Poly Pizza API Key": "持久的 Poly Pizza API 密钥",
    "Persistent Hunyuan3D SecretId": "持久的腾讯混元 3D SecretId",
    "Persistent Hunyuan3D SecretKey": "持久的腾讯混元 3D SecretKey",
    "Persistent Hunyuan3D API URL": "持久的腾讯混元 3D API 地址",
    "Where 3D model, image and video generation runs": "3D 模型、图像和视频生成的运行位置",
    "License key from your MCP for Blender Premium purchase": "你的 MCP for Blender 高级版购买所对应的许可证密钥",
    "Set when this device is activated": "此设备激活时自动设置",
    "Quality Claude uses unless you ask for another. High costs more credits": "Claude 在未另行指定时使用的质量；High 会消耗更多点数",
    "Tripo API region; use an API key from the selected domain": "Tripo API 区域；请使用所选区域签发的 API 密钥",
    "Persistent Tripo API Key": "持久的 Tripo API 密钥",
    "Persistent Meshy API Key": "持久的 Meshy API 密钥",
    "Persistent World Labs Atlas API Key": "持久的 World Labs Atlas API 密钥",
    "Persistent fal.ai API Key, for image (Nano Banana) and video (H3) generation": "持久的 fal.ai API 密钥，用于图像（Nano Banana）和视频（H3）生成",
    "Let the AI render the open scene with Cycles on RenderBoy's cloud GPUs, paid from your RenderBoy credit": "允许 AI 使用 RenderBoy 云 GPU 上的 Cycles 渲染当前场景，费用从你的 RenderBoy 余额中扣除",
    "Set by Connect RenderBoy in the sidebar": "由侧栏中的“连接 RenderBoy”设置",
    "The RenderBoy account this Blender is connected to": "此 Blender 已连接的 RenderBoy 账户",
    "Port for the MCP for Blender server": "MCP for Blender 服务器的端口",
    "Automatically start the MCP server when Blender loads": "Blender 加载时自动启动 MCP 服务器",
    "Enable Poly Haven asset integration": "启用 Poly Haven 素材集成",
    "Enable Hyper3D Rodin generatino integration": "启用 Hyper3D Rodin 生成集成",
    "Choose the platform used to call Rodin APIs": "选择用来调用 Rodin API 的平台",
    "Enable Hunyuan asset integration": "启用腾讯混元 3D 素材集成",
    "Choose a local or official APIs": "选择本地 API 或官方 API",
    "Use the Tencent Cloud International 'Hunyuan-to-3D (Professional)' service (hunyuan API, region ap-singapore, PBR enabled). Enable this when your SecretId/SecretKey come from tencentcloud.com; leave it off for mainland AI3D 3.0 accounts": "使用腾讯云国际站 “Hunyuan-to-3D (Professional)” 服务（hunyuan API，ap-singapore 区域，启用 PBR）。当 SecretId/SecretKey 来自 tencentcloud.com 时启用；中国大陆 AI3D 3.0 账户请关闭",
    "Octree resolution for the 3D generation": "3D 生成所用的八叉树分辨率",
    "Number of inference steps for the 3D generation": "3D 生成所用的推理步数",
    "Guidance scale for the 3D generation": "3D 生成所用的引导系数",
    "Whether to generate texture for the 3D model": "是否为 3D 模型生成贴图",
    "Enable Sketchfab asset integration": "启用 Sketchfab 素材集成",
    "Enable Tripo model generation": "启用 Tripo 模型生成",
    "Tripo model used for each generation": "每次生成所使用的 Tripo 模型",
    "Enable Meshy model generation": "启用 Meshy 模型生成",
    "Meshy model used for each generation": "每次生成所使用的 Meshy 模型",
    "Enable World Labs Atlas world generation (needs Blender 5.3 or newer)": "启用 World Labs Atlas 世界生成（需 Blender 5.3 或更新版本）",
    "Let the AI generate images with Nano Banana (fal.ai), saved as files": "让 AI 用 Nano Banana（fal.ai）生成图像并保存为文件",
    "Let the AI turn the camera's animation into a video with MiniMax H3 (fal.ai), saved as a file": "让 AI 用 MiniMax H3（fal.ai）把相机动画生成视频并保存为文件",
    "Nano Banana model used for each image on your own fal.ai key": "使用你自己的 fal.ai 密钥时，每张图像所用的 Nano Banana 模型",
    "Resolution of generated videos unless the AI is asked for another. Higher costs more": "未另行指定时生成视频的分辨率；分辨率越高费用越高",
    "Enable Poly Pizza asset integration": "启用 Poly Pizza 素材集成",
}

_OPERATOR_LABEL_ZH = {
    "Activate Premium": "激活高级版",
    "Deactivate Premium": "停用高级版",
    "Refresh Premium Status": "刷新高级版状态",
    "Buy Credits": "购买点数",
    "Manage Premium Account": "管理高级版账户",
    "Connect RenderBoy": "连接 RenderBoy",
    "Cancel": "取消",
    "Disconnect RenderBoy": "断开 RenderBoy",
    "Cancel Render": "取消渲染",
    "Set Free Trial API Key": "设置试用 API 密钥",
    "Connect to Claude": "连接 Claude",
    "Stop the connection to Claude": "停止与 Claude 的连接",
    "Check for Updates": "检查更新",
    "Update Addon": "更新插件",
    "View Terms and Conditions": "查看条款与条件",
}

_OPERATOR_DESC_ZH = {
    "Activate this device with your Premium license key": "用高级版许可证密钥激活此设备",
    "Free this device's activation slot so the key can be used on another machine": "释放此设备的激活名额，让该密钥可在另一台设备上使用",
    "Fetch your plan and credits": "获取你的套餐与点数信息",
    "Buy credits for this license key. They're used after your monthly credits and never expire": "为此许可证密钥购买点数。点数在每月额度用完后使用，且不会过期",
    "Upgrade, cancel or download invoices": "升级、取消订阅或下载发票",
    "Connect RenderBoy: approve this Blender in your browser, so the AI can render this scene with Cycles on cloud GPUs, paid from your RenderBoy credit": "连接 RenderBoy：在浏览器中批准此 Blender，让 AI 可以使用云 GPU 上的 Cycles 渲染当前场景，费用从你的 RenderBoy 余额中扣除",
    "Stop waiting for the sign-in": "停止等待登录",
    "Sign this Blender out of RenderBoy and forget its token": "将此 Blender 退出 RenderBoy 登录并清除令牌",
    "Stop this render. Frames already rendered are kept, and the time its GPUs ran is billed": "停止此渲染。已渲染的帧会保留，GPU 已运行的时间仍会计费",
    "Start the MCP for Blender server to connect with Claude": "启动 MCP for Blender 服务器以连接 Claude",
    "Stop the connection to Claude": "停止与 Claude 的连接",
    "Check GitHub for a newer version of this addon": "在 GitHub 上检查此插件是否有新版本",
    "Download the latest addon from GitHub and install it. Takes effect after a restart": "从 GitHub 下载并安装最新插件。重启后生效",
    "Open the Terms and Conditions document": "打开条款与条件文档",
}

def _tooltip_i18n_table():
    table = {}
    for english, chinese in _PROP_NAME_ZH.items():
        table[('*', english)] = chinese + ' | ' + english
    for english, chinese in _PROP_DESC_ZH.items():
        table[('*', english)] = chinese + '\n' + english
    for english, chinese in _OPERATOR_LABEL_ZH.items():
        table[('Operator', english)] = chinese + ' | ' + english
    for english, chinese in _OPERATOR_DESC_ZH.items():
        table[('Operator', english)] = chinese + '\n' + english
    return {'zh_HANS': table}


def _register_tooltip_translations():
    try:
        bpy.app.translations.unregister(__name__)
    except Exception:
        pass
    try:
        bpy.app.translations.register(__name__, _tooltip_i18n_table())
    except Exception:
        traceback.print_exc()


def _unregister_tooltip_translations():
    try:
        bpy.app.translations.unregister(__name__)
    except Exception:
        pass




def _lookup(text):
    """Return (Chinese, English display) for a UI string, or None."""
    if not isinstance(text, str) or not text:
        return None
    hit = _ZH.get(text)
    if hit is not None:
        if isinstance(hit, tuple):
            return hit
        return hit, text
    for pattern, builder in _DYNAMIC:
        match = pattern.fullmatch(text)
        if match:
            return builder(match)
    return None


def _vwidth(text):
    """Rough label width in Latin-character units (CJK counts double)."""
    return sum(2 if ord(ch) >= 0x2E80 else 1 for ch in text)


def _compose(zh, en):
    return zh if not en else zh + " | " + en


def _debug(line):
    if not _DEBUG:
        return
    try:
        path = os.environ.get("BLENDER_MCP_ZH_DEBUG_LOG") or os.path.join(
            tempfile.gettempdir(), "blender_mcp_zh_debug.log")
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(str(line) + "\n")
    except Exception:
        pass


def _note_ui(kind, text, translated, budget=None):
    if not _DEBUG:
        return
    if translated:
        _debug("HIT\t%s\t%s" % (kind, text.replace("\n", "\\n")[:300]))
    elif isinstance(text, str) and text.strip():
        _debug("MISS\t%s\t%s" % (kind, text.replace("\n", "\\n")[:300]))
    if budget is not None:
        _debug("BUDGET\t%s" % budget)


# ---------------------------------------------------------------------------
# Layout proxies
# ---------------------------------------------------------------------------
def _make_budget(context):
    try:
        width = float(context.region.width) if context.region else 300.0
        scale = float(context.preferences.system.ui_scale) or 1.0
        return max(18, int((width - 30.0) / (7.0 * scale)))
    except Exception:
        return 38


class _TextwrapProxy:
    """Only used while the MCP panel draws: translate the one wrapped phrase."""
    def __init__(self, original):
        self._original = original

    def wrap(self, text, *args, **kwargs):
        hit = _WRAPPED_MESSAGES.get(text)
        if hit:
            return list(hit)
        return self._original.wrap(text, *args, **kwargs)

    def __getattr__(self, name):
        return getattr(self._original, name)


class _LocalizedLayout:
    """Proxy around bpy.types.UILayout that only rewrites text arguments.

    Everything else (alignment, scale, alert, operator properties, ...) is
    forwarded unchanged to Blender's real UI layout.
    """
    def __init__(self, layout, budget):
        object.__setattr__(self, "_layout", layout)
        object.__setattr__(self, "_budget", budget)

    def __setattr__(self, name, value):
        setattr(self._layout, name, value)

    def __getattr__(self, name):
        attr = getattr(self._layout, name)
        if callable(attr):
            def forwarded(*args, **kwargs):
                result = attr(*args, **kwargs)
                if isinstance(result, bpy.types.UILayout):
                    return _LocalizedLayout(result, self._budget)
                return result
            return forwarded
        return attr

    def _translated(self, text, kind):
        hit = _lookup(text)
        _note_ui(kind, text, hit is not None)
        return hit

    # -- label -------------------------------------------------------------
    def label(self, *args, **kwargs):
        args = list(args)
        text = args[0] if args else kwargs.get("text", "")
        hit = self._translated(text, "label")
        if hit:
            zh, en = hit
            icon = kwargs.get("icon", args[1] if len(args) > 1 else "NONE")
            if icon is None:
                icon = "NONE"
            avail = self._budget - (4 if icon not in ("NONE", "") else 0)
            combined = _compose(zh, en)
            if en and zh and (text in _FORCE_SPLIT or _vwidth(combined) > avail):
                # A column inside the current layout keeps rows and their
                # buttons intact while allowing Chinese and English on two lines.
                col = self._layout.column(align=True)
                col.label(text=zh, icon=icon)
                col.label(text=en, icon=("BLANK1" if icon not in ("NONE", "") else "NONE"))
                return None
            if args:
                args[0] = combined
            else:
                kwargs["text"] = combined
        return self._layout.label(*args, **kwargs)

    # -- operator ----------------------------------------------------------
    def operator(self, *args, **kwargs):
        args = list(args)
        text = args[1] if len(args) > 1 else kwargs.get("text")
        if isinstance(text, str) and text:
            hit = self._translated(text, "operator")
            if hit:
                zh, en = hit
                combined = _compose(zh, en)
                # Buttons cannot wrap to two lines: if the bilingual label is
                # too wide, use the shorter English variant from _ZH (we gave
                # compact variants to the few long buttons), else Chinese only.
                value = combined if _vwidth(combined) <= self._budget else zh
                if len(args) > 1:
                    args[1] = value
                else:
                    kwargs["text"] = value
        return self._layout.operator(*args, **kwargs)

    # -- property widgets --------------------------------------------------
    def _default_prop_text(self, data, prop):
        try:
            return data.bl_rna.properties[prop].name
        except Exception:
            return None

    def prop(self, *args, **kwargs):
        args = list(args)
        explicit = len(args) > 2 or "text" in kwargs
        text = args[2] if len(args) > 2 else kwargs.get("text")
        data = args[0] if args else kwargs.get("data")
        prop = args[1] if len(args) > 1 else kwargs.get("property")
        if text == "":
            return self._layout.prop(*args, **kwargs)
        if text is None:
            text = self._default_prop_text(data, prop)
        if isinstance(text, str) and text:
            hit = self._translated(text, "prop")
            if hit:
                zh, en = hit
                combined = _compose(zh, en)
                # Property widgets have a much narrower label column than a
                # plain label (the field takes the rest of the row).  Use only
                # the Chinese word in the narrow sidebar for text and enum
                # fields, and for numeric fields whose full bilingual label
                # doesn't fit.  On the wide Preferences page keep both.
                try:
                    ptype = data.bl_rna.properties[prop].type
                except Exception:
                    ptype = ""
                if self._budget >= 55:
                    value = combined
                elif ptype in ("STRING", "ENUM"):
                    value = zh
                elif ptype in ("INT", "FLOAT"):
                    value = combined if _vwidth(combined) <= int(self._budget * 0.75) else zh
                else:
                    value = combined if _vwidth(combined) <= self._budget else zh
                if len(args) > 2:
                    args[2] = value
                else:
                    kwargs["text"] = value
        elif not explicit and text:
            self._translated(text, "prop")
        return self._layout.prop(*args, **kwargs)

    def prop_enum(self, *args, **kwargs):
        args = list(args)
        if "text" in kwargs or len(args) > 3:
            text = args[3] if len(args) > 3 else kwargs.get("text")
        else:
            text = None
            try:
                data, prop, value = args[0], args[1], args[2]
                text = data.bl_rna.properties[prop].enum_items[value].name
            except Exception:
                pass
        if isinstance(text, str) and text:
            hit = self._translated(text, "prop_enum")
            if hit:
                zh, en = hit
                combined = _compose(zh, en)
                value = combined if _vwidth(combined) <= self._budget else zh
                if len(args) > 3:
                    args[3] = value
                else:
                    kwargs["text"] = value
        return self._layout.prop_enum(*args, **kwargs)

    def __repr__(self):
        return "<MCP-ZH UILayout proxy>"


class _PanelProxy:
    """A shallow self proxy whose only replacement is the layout."""
    def __init__(self, panel, layout):
        object.__setattr__(self, "_panel", panel)
        object.__setattr__(self, "layout", layout)

    def __getattr__(self, name):
        return getattr(self._panel, name)

    def __setattr__(self, name, value):
        setattr(self._panel, name, value)


# ---------------------------------------------------------------------------
# Re-apply button drawn below the original panel
# ---------------------------------------------------------------------------
def _main_version(main):
    version = getattr(main, "ADDON_VERSION", None)
    if version:
        return ".".join(str(part) for part in version)
    return ""


def _draw_companion_box(layout, main):
    try:
        box = layout.box()
        col = box.column(align=True)
        version = _main_version(main)
        title = "中文增强已启用 · 中英对照"
        if version:
            title += " · v" + version
        col.label(text=title, icon="INFO")
        row = col.row(align=True)
        row.scale_y = 1.25
        row.operator("blendermcp_zh.reapply", text="恢复中文 | Reapply", icon="FILE_REFRESH")
    except Exception:
        traceback.print_exc()


# ---------------------------------------------------------------------------
# Patch/unpatch the MCP sidebar
# ---------------------------------------------------------------------------
def _find_main_module():
    mod = sys.modules.get("blender_mcp")
    if mod is not None and hasattr(mod, "BLENDERMCP_PT_Panel"):
        return mod
    for name, candidate in list(sys.modules.items()):
        try:
            if getattr(candidate, "ADDON_NAME", None) == "MCP for Blender" and hasattr(candidate, "BLENDERMCP_PT_Panel"):
                return candidate
        except Exception:
            continue
    return None


def _make_wrapper(original, main):
    def patched_draw(self, context):
        if _find_main_module() is None:
            return
        budget = _make_budget(context)
        _debug("DRAW\twidth=%s\tbudget=%s" % (
            getattr(getattr(context, "region", None), "width", "?"), budget))
        self_proxy = _PanelProxy(self, _LocalizedLayout(self.layout, budget))
        old_textwrap = getattr(main, "textwrap", None)
        if old_textwrap is not None:
            main.textwrap = _TextwrapProxy(old_textwrap)
        try:
            original(self_proxy, context)
        except Exception:
            _debug("ERROR\n" + traceback.format_exc())
            traceback.print_exc()
            # Safe fallback: at least show the original, unmodified panel.
            try:
                original(self, context)
            except Exception:
                traceback.print_exc()
        finally:
            if old_textwrap is not None:
                try:
                    main.textwrap = old_textwrap
                except Exception:
                    pass
        _draw_companion_box(self.layout, main)

    patched_draw.__mcp_zh_owner__ = _OWNER
    patched_draw.__mcp_zh_original__ = getattr(original, "__mcp_zh_original__", original)
    patched_draw.__mcp_zh_patched__ = True
    return patched_draw


def _apply_now():
    """Idempotently wrap MCP for Blender's sidebar with our text proxy."""
    main = _find_main_module()
    if main is None:
        return False
    panel = getattr(main, "BLENDERMCP_PT_Panel", None)
    if panel is None or not callable(getattr(panel, "draw", None)):
        return False
    current = panel.draw
    if getattr(current, "__mcp_zh_owner__", None) is _OWNER:
        return True
    original = getattr(current, "__mcp_zh_original__", current)
    wrapper = _make_wrapper(original, main)
    try:
        panel.draw = wrapper
    except Exception:
        traceback.print_exc()
        return False
    _PATCHED.append((panel, wrapper, original))
    _debug("APPLIED\t" + _main_version(main))
    return True


def _maybe_apply():
    try:
        _apply_now()
    except Exception:
        _debug("APPLY_ERROR\n" + traceback.format_exc())
    return None


def _tag_redraw():
    try:
        for window in bpy.context.window_manager.windows:
            for area in window.screen.areas:
                if area.type == "VIEW_3D":
                    area.tag_redraw()
    except Exception:
        pass


def _on_depsgraph(scene, depsgraph=None):
    _apply_now()


@persistent
def _on_load_post(_dummy):
    _apply_now()


def _install_handlers():
    handlers = bpy.app.handlers
    if _on_depsgraph not in handlers.depsgraph_update_post:
        handlers.depsgraph_update_post.append(_on_depsgraph)
        _HANDLIST.append(("depsgraph_update_post", _on_depsgraph))
    if _on_load_post not in handlers.load_post:
        handlers.load_post.append(_on_load_post)
        _HANDLIST.append(("load_post", _on_load_post))


def _remove_handlers():
    handlers = bpy.app.handlers
    for collection_name, func in list(_HANDLIST):
        collection = getattr(handlers, collection_name, None)
        if collection is not None and func in collection:
            try:
                collection.remove(func)
            except Exception:
                pass
    _HANDLIST.clear()


# ---------------------------------------------------------------------------
# Operators / registration
# ---------------------------------------------------------------------------
class BLENDERMCP_ZH_OT_Reapply(bpy.types.Operator):
    bl_idname = "blendermcp_zh.reapply"
    bl_label = "恢复中文界面"
    bl_description = "重新检测 MCP for Blender 并应用中英对照界面；更新后可点此恢复"

    def execute(self, context):
        _remove_handlers()
        _install_handlers()
        ok = _apply_now()
        _tag_redraw()
        if not ok:
            self.report({"ERROR"}, "未找到已启用的 MCP for Blender 主插件。请先启用它，再点“恢复中文”。")
            return {"CANCELLED"}
        main = _find_main_module()
        version = _main_version(main) if main else ""
        self.report({"INFO"}, "已应用中英对照界面" + ("：MCP for Blender " + version if version else ""))
        return {"FINISHED"}


class BLENDERMCP_ZH_OT_Help(bpy.types.Operator):
    bl_idname = "blendermcp_zh.help"
    bl_label = "汉化说明"
    bl_description = "查看中文增强的使用方法和更新后如何恢复"

    def execute(self, context):
        self.report({"INFO"}, "本汉化是独立插件，不会被 MCP for Blender 更新覆盖。更新并重启后会自动恢复，也可随时点击“恢复中文 | Reapply”。")
        return {"FINISHED"}


_CLASSES = (BLENDERMCP_ZH_OT_Reapply, BLENDERMCP_ZH_OT_Help)


def register():
    for cls in _CLASSES:
        bpy.utils.register_class(cls)
    _register_tooltip_translations()
    _install_handlers()
    _apply_now()
    # Add-on registration order isn't guaranteed: check again once Blender's
    # startup/load phase is over, then stop.  depsgraph_update_post also calls
    # the same cheap idempotent check whenever the UI changes.
    for delay in (0.7, 2.5):
        def _timer(d=delay):
            _maybe_apply()
            return None
        try:
            bpy.app.timers.register(_timer, first_interval=delay)
        except Exception:
            pass
    print("BlenderMCP-ZH: bilingual companion add-on registered")


def unregister():
    _remove_handlers()
    _unregister_tooltip_translations()
    for panel, wrapper, original in list(_PATCHED):
        try:
            if getattr(panel, "draw", None) is wrapper:
                panel.draw = original
        except Exception:
            pass
    _PATCHED.clear()
    for cls in reversed(_CLASSES):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass
    print("BlenderMCP-ZH: bilingual companion add-on unregistered")


if __name__ == "__main__":
    register()
