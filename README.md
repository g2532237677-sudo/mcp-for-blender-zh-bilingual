# MCP for Blender 中英对照汉化 · 便携安装包 (v1.1.0)

适用于 Windows 上的 Blender 5.x。已在 **Blender 5.3.0 + MCP for Blender 2.11** 验证。
本包不修改 MCP for Blender 原文件；它会在 MCP for Blender 更新并重启后继续生效。

**v1.1.0 新增**：鼠标悬停提示汉化（属性名称、说明文字、按钮说明）。

## 包里的文件

- `blender_mcp_zh.py` — 中英对照汉化插件（含「恢复中文 | Reapply」按钮和悬停提示汉化）
- `blender_mcp_zh_autoload.py` — 启动引导脚本（自动启用汉化插件，并防止旧会话覆盖插件启用状态）
- `screenshots/` — 汉化前后的界面截图
- 本安装说明

## 安装步骤

1. 在另一台电脑上先安装并启用 **MCP for Blender 2.11**，确认 3D 视图按 **N** 能看到 **MCP for Blender** 侧栏。
2. 关闭 Blender。
3. 打开运行窗口（Win+R），输入 `%APPDATA%\Blender Foundation\Blender` 并回车；进入你实际使用的版本目录（例如 `5.3`）下的 `scripts`。
4. 把文件复制进去：
   - `blender_mcp_zh.py` → `scripts\addons\blender_mcp_zh.py`
   - `blender_mcp_zh_autoload.py` → `scripts\startup\blender_mcp_zh_autoload.py`（`startup` 文件夹没有就新建）
5. 启动 Blender → 编辑 → 偏好设置 → 插件，搜索并勾选 **「MCP for Blender 中英对照汉化」**（如果在列表里没有看到，重启一次 Blender 再看）。
6. 在 3D 视图按 **N** 打开侧栏，点击最右侧竖排标签中的 **MCP for Blender**。
   此时应看到「资产库 | Asset Libraries」「未连接 | Not connected」等文字。

截图：[初始界面](screenshots/01_初始界面.png) · [展开各项](screenshots/02_展开各项.png) · [向下滚动](screenshots/03_向下滚动.png) · [悬停提示](screenshots/04_悬停提示.png)

## 更新之后

- MCP for Blender 自动更新只替换它自己的 `blender_mcp.py`，不会动我们的两个文件。
- 更新后照提示重启 Blender，汉化会自动重新套用。
- 如果哪次界面又成了英文：先确认选中了最右侧竖排的 **MCP for Blender** 标签（不是「工具」、X4D、Tripo 等标签）；然后滚动到 MCP 面板最下面，点 **「恢复中文 | Reapply」**。
- 安装包里的小引导文件会在 Blender 启动后自动确保汉化插件是启用状态，正常情况下不用你操作。

## 看不到汉化怎么办

Blender 会记住上次选中的侧栏标签；如果停在「工具」或 X4D 等其他插件标签，看到的就是那个插件自己的界面。请点最右侧竖排的 **MCP for Blender** 标签。
如果仍然不是中文，可在偏好设置 → 插件里确认 **「MCP for Blender 中英对照汉化」** 已勾选，再重启一次 Blender。

## 卸载

在 Blender 偏好设置 → 插件里取消勾选并删除 `scripts\addons\blender_mcp_zh.py` 和 `scripts\startup\blender_mcp_zh_autoload.py`。MCP for Blender 主插件和它原来的英文界面不受影响。

## 备注

- 栏目标题和按钮为「中文 | English」；侧栏中较窄的属性输入框旁只显示中文，避免被截断。
- 悬停提示为「属性名 | 原英文名」加换行后的中英说明；例如悬停 Hyper3D 勾选框会显示「使用 Hyper3D Rodin | Use Hyper3D Rodin」。
- Poly Haven、Sketchfab、Tripo、Meshy、Hyper3D Rodin、RenderBoy 等品牌名保持原样。
- 以后 MCP for Blender 新版本如果新增了全新的英文词条，新词条会先显示英文；已有词条仍会中英对照。
