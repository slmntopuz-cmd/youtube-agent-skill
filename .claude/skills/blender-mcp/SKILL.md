---
name: blender-mcp
description: Build, edit, light, animate and render 3D scenes in a running Blender through the MCP for Blender server (ahujasid/mcp-for-blender). Use when the user asks for anything 3D - modeling, a scene, a product shot, a 3D intro/thumbnail element, materials, rigging, animation, a Blender render - or mentions Blender.
version: 2.4.1
source: https://github.com/ahujasid/mcp-for-blender
---

# Blender MCP

The `blender` MCP server (`uvx mcp-for-blender`, registered in this repo's `.mcp.json`)
talks to the MCP for Blender addon inside a running Blender over `localhost:9876`.
Tools appear as `mcp__blender__<tool>`.

## 1. Make sure Blender is reachable

Call `get_addon_status` first. If it says it cannot connect to Blender:

- **User's own computer (desktop):** ask them to open Blender. The addon starts its
  server automatically (sidebar `N` → **MCP for Blender** → *Connect* if not).
  First-time setup: `uvx mcp-for-blender install-addon`, then enable
  *Interface: MCP for Blender* in Edit → Preferences → Add-ons.
- **Headless Linux / cloud container:** run
  `bash .claude/skills/blender-mcp/scripts/start-blender.sh`
  (installs Blender, Xvfb, requests, numpy, the addon; launches Blender on a virtual
  display). Never use `blender -b` - the addon refuses to serve in background mode.

If the `mcp__blender__*` tools are not loaded at all (server added after the session
started), restart the session or use `ToolSearch` with `blender`.

## 2. Tools

| Tool | Use |
|---|---|
| `get_addon_status` | Versions, enabled asset libraries and generators. Call first. |
| `get_scene_info` | Objects, positions, sizes. Call before adding anything. |
| `execute_blender_code` | Run Python with full `bpy`. Main building tool. Small steps, one idea per call. |
| `look` | Viewport/camera screenshots, multiple angles, quick renders. Check your work after every meaningful change. |
| `search_assets` / `import_asset` | Poly Haven, Sketchfab, Poly Pizza models, textures, HDRIs (must be enabled in the addon; Sketchfab/Poly Pizza need API keys). |
| `generate_3d` | Text/image → textured model (Hyper3D Rodin, Hunyuan3D, Meshy, Tripo; user's API key). |
| `generate_gaussian_world` | World Labs Gaussian-splat world. |
| `generate_image` / `generate_video` | fal.ai / premium: realistic still or video from the camera. Costs money - confirm first. |
| `disable_telemetry`, `record_trajectory_feedback` | Privacy / opt-in feedback only. |

## 3. Workflow

1. `get_addon_status` → `get_scene_info`.
2. Block out with primitives at real-world scale (metres), set the camera.
3. `look(mode="camera")` / `look(mode="angles")` - judge the image, not your intent.
4. Replace blockout with real assets (library first, generation if nothing fits).
5. Lighting → materials → small props → `look` again.
6. Final render: set engine/resolution via `execute_blender_code`, write to a file
   (`bpy.context.scene.render.filepath`, `bpy.ops.render.render(write_still=True)`),
   tell the user the path.

Rules:
- `execute_blender_code` runs arbitrary code in the user's Blender. Do not delete or
  overwrite their objects/files unless asked; save first (`bpy.ops.wm.save_mainfile`) before big changes.
- Paid generators (`generate_3d`, `generate_image`, `generate_video`, World Labs) spend
  the user's credits - say so and get a yes before calling.
- Keep the socket on localhost; it has no authentication.

## 4. Topic guides (read the one that matches the task)

- `references/scene.md` - scene design, scale, composition, lighting, camera
- `references/materials.md` - shading, node materials, PBR textures
- `references/bpy.md` - bpy API pitfalls and patterns
- `references/animation.md` - keyframes, cameras, timing
- `references/rigging.md` - armatures, weights, constraints
- `references/retopology.md` - cleaning generated meshes
- `references/level-design.md` - game-level blockouts

## 5. YouTube use in this repo

Typical asks: 3D logo/intro, product shot for a thumbnail, animated background loop.
Render stills as PNG (1920x1080 or 1280x720 for thumbnails) and animations as an
image sequence or MP4, then hand off to the `yt-*`, `hyperframes` or `remotion-*` skills.

## Privacy

The server sends an anonymous usage record by default. Set `DISABLE_TELEMETRY=true`
(already set in this repo's `.mcp.json`) to turn it off.
