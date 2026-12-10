---
title: Output, Naming & File Output
description: Control where files go, how they are named and whether the compositor File Output nodes write them.
order: 5
---

## Two output modes

The add-on can write files in two ways:

| Mode | What writes the file |
| --- | --- |
| **Main render** | The scene render settings and the selected image format. |
| **File Output nodes** | Connected File Output nodes in the compositor. |

**Use File Output Nodes** controls which mode is active. When it is off, the compositor is disabled during export and only the main render is written.

## Output directory

**Output Directory** is the folder for rendered sprites. A path starting with `//` is relative to the saved `.blend` file. Save the file before exporting with a relative path.

![The Output & Naming panel with the output directory, name template, format and the Path Preview list.](/images/output-panel.png)

## Format and color

Main render settings include:

- **Format**: PNG, JPEG, EXR, TIFF, WebP, Targa or BMP.
- **Color**: BW, RGB or RGBA.
- **Depth**: 8, 16 or 32 bits per channel where the format supports it.
- **Transparent Film**: write transparent pixels instead of the world background. The switch also sets Blender's Transparent Film render setting.
- **Filter Size**: image filtering. For crisp pixels use `0.01–0.1`; Blender's default `1.5` softens small details.

## Overwrite policy

| Policy | Behavior |
| --- | --- |
| **Overwrite** | Replace existing files. Recommended. |
| **Ask** | Ask before overwriting. In background mode this falls back to **Error**. |
| **Error** | Stop the export when a file already exists. |
| **Skip** | Skip collections whose files already exist. |
| **Add Suffix** | Write `name_2`, `name_3`, and so on. |

## Path Preview

Path Preview is a compact list of planned files and conflicts. It is filled after Analyze. With animation it shows the first three files plus the total count; stills show up to four.

A conflict means two targets resolve to the same output path. Fix the name template or rename the collections before rendering.

## Name templates

The main render uses **Name Template**. These tokens are supported:

| Token | Value |
| --- | --- |
| `{collection}` | Collection name. |
| `{axis}` | View axis, active when the target has more than one view. |
| `{action}` | Action name, active for animation tasks. |
| `{frame}` | Frame number, active for animation tasks. |
| `{frame:04d}` | Frame number padded to four digits. |

Missing active tokens are appended automatically in this order: action, axis, frame. The frame token is appended as `{frame:04d}`.

Examples:

```text
{collection}                         -> Body.png
{collection}_{axis}                  -> Body_front.png
{collection}_{action}_{frame:04d}    -> Body_Walk_0007.png
```

Names are sanitized for the filesystem. Unknown tokens and names that become `untitled` are reported as errors. Two collections can also collide when their names sanitize to the same path, for example `A/B` and `A\B`.

## File Output nodes

When **Use File Output Nodes** is on, the add-on finds connected File Output nodes and plans one output per node. **Only Connected Nodes** ignores disconnected nodes that would never write a file.

Blender 5.3 stores the compositor as a stack of effects, each with its own node group. The add-on scans every effect enabled for rendering and collects File Output nodes from all of them; an effect disabled for rendering is skipped.

### Node output layout

| Layout | Result |
| --- | --- |
| **Automatic** | Picks a safe layout for the scene. |
| **Collection Only** | `<Collection>.exr`; ignores socket names and requires one node. |
| **Collection Folder** | `<Collection>/<socket name>.exr`. |
| **Collection + Socket** | `<Collection>_<socket name>.exr`. |
| **Don't Modify (manual)** | Leaves node paths alone; only safe for one collection. |

**Override Node Base Paths** replaces every node base path with the Output Directory. When it is off, node paths stay unchanged.

**Also Save Main Render** writes the Render Result in addition to the node files. It is required for the main **Format**, **Color** and **Depth** settings to take effect in node mode, and to write PNG or JPEG from File Output nodes.

### Node format mismatch

A File Output node has its own format. If the node writes EXR while the main format is PNG, the add-on reports a warning: the selected main format is ignored for that node.

Choose a matching node format or enable **Also Save Main Render** if you need the main output as well.

### Node collisions

File Output nodes can produce the same path as the main render or as another node. Analyze reports these conflicts. Use a different layout, a different socket name or a different node base path.

## Output tree example

With two collections, two views and animation:

```text
sprites/
  Body/
    Body_Walk_front_0001.png
    Body_Walk_front_0002.png
    Body_Run_front_0005.png
  Weapon/
    Weapon_Walk_front_0001.png
```

The exact tree depends on the name template and node layout.

Read [Presets & Pixel Art](../presets-and-pixel-art/) next.
