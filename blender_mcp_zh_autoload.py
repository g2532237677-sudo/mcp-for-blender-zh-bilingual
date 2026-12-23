# -*- coding: utf-8 -*-
"""Auto-enable the MCP for Blender 中英对照 companion add-on.

This tiny Blender startup script protects against an older Blender session
overwriting userpref.blend on exit (the add-on enable bit would then be lost).
If the companion add-on is not enabled, it enables it shortly after startup.
It does not modify MCP for Blender itself.  To stop this behavior, delete this
file from scripts/startup.
"""

import os
import bpy

_COMPANION = "blender_mcp_zh"
_TRIED = False


def _ensure_companion_enabled():
    global _TRIED
    if _TRIED:
        return None
    _TRIED = True
    try:
        prefs = bpy.context.preferences
        if _COMPANION not in prefs.addons:
            result = bpy.ops.preferences.addon_enable(module=_COMPANION)
            print("BlenderMCP-ZH: startup auto-enable:", sorted(result))
    except Exception as exc:
        print("BlenderMCP-ZH: startup auto-enable failed:", exc)
    return None


if os.environ.get("BLENDER_MCP_ZH_AUTOLOAD_TEST"):
    print("BlenderMCP-ZH: startup loader was imported")

def register():
    if bpy.app.background:
        return
    try:
        # persistent=True is essential: without it the startup file load
        # clears the timer before it ever fires.
        if not bpy.app.timers.is_registered(_ensure_companion_enabled):
            bpy.app.timers.register(_ensure_companion_enabled, first_interval=2.0, persistent=True)
    except Exception as exc:
        print("BlenderMCP-ZH: startup loader could not register timer:", exc)


def unregister():
    global _TRIED
    try:
        if bpy.app.timers.is_registered(_ensure_companion_enabled):
            bpy.app.timers.unregister(_ensure_companion_enabled)
    except Exception:
        pass
    _TRIED = False
