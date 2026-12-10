---
title: Presets & Pixel Art
description: Start from a built-in preset, save your own JSON preset and keep pixel-art output crisp.
order: 6
---

## Built-in presets

Presets change global view, framing, resolution and naming settings. They do not change the output directory, file format or a collection's active overrides.

| Preset | Settings | Best for |
| --- | --- | --- |
| **4 Directions** | Front, back, right and left views; `{collection}_{axis}` names | Characters and props with four sides |
| **6 Directions** | All six views; `{collection}_{axis}` names | Full turntable-style sets |
| **Pixel Art Top** | Top view, 32 px per unit, 1 px padding, square sprites, transparency | Crisp top-down tiles |
| **Platformer Front** | Front view, 64 px per unit, 2 px padding | Side-view characters and props |
| **High Resolution Top** | Top view, 128 px per unit, 8 px padding | Detailed top-down art |

Apply a preset from the **Presets** panel. The panel explains each preset in its menu tooltip.

![The Presets panel with the built-in preset menu, preset description and the Save JSON and Load JSON buttons.](/images/presets-panel.png)

## Custom presets

**Save Preset** writes a JSON file with the current global export settings. **Load Preset** applies it to the scene. The preset description is stored in the file and shown in the save dialog.

Presets are portable between scenes and machines. They do not contain renders, collections or per-target overrides.

> **Note:** A collection with an active override keeps its override values when a preset is applied. Turn the override off if the preset should control that collection.

## Pixel art checklist

| Setting | Recommendation |
| --- | --- |
| **Filter Size** | `0.01–0.1` for crisp pixels. Blender's default `1.5` blurs small details. |
| **Transparent Film** | On when sprites need alpha. Also sets the scene setting. |
| **Pixels / Unit** | Controls the final sprite size. Match it to your game's tile grid. |
| **Round To Multiple Of** | Keeps sprite sizes consistent. Try 8 or 16. |
| **Padding** | Add a small border so sprites do not touch the canvas edge. |
| **Square Output** | Useful for tiles and symmetrical characters. |

A practical starting point:

1. Apply **Pixel Art Top**.
2. Set **Pixels / Unit** to match your tile size.
3. Set **Round To Multiple Of** to 8 or 16.
4. Set **Filter Size** to `0.01–0.1`.
5. Check the canvas in Preview with Canvas Grid.
6. Export one collection first, then scale up.

## When not to use a preset

Presets are starting points, not a contract. If a collection needs a different view, framing or resolution, use a per-collection override instead of changing the global settings for everyone.

Read [Troubleshooting & FAQ](../troubleshooting/) next.
