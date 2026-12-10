---
title: Installation & Quick Start
description: Install the add-on, enable it in Blender and export your first sprite set.
order: 1
---

## Requirements

- **Blender 5.2 or newer.** The current release is tested with Blender 5.2.4 LTS and 5.3.1.
- The add-on is installed from the release `.zip`. Do not unpack it.
- No external Python packages or services are required.

## Install

1. Open the [Releases page](https://github.com/kirillhod/BlenderToSpritesBatchExporter/releases) and download the latest `.zip`.
2. In Blender open **Edit > Preferences**.
3. Open **Get Extensions** and click **Install from Disk**.
4. Choose the downloaded `.zip` and enable **Blender To Sprites Batch Exporter**.
5. In the 3D View press <kbd>N</kbd> and open the **Batch Export** tab in the sidebar.

After installation the add-on appears in the **Batch Export** category. If the tab is missing, check that the add-on is enabled in Preferences and that the sidebar is visible.

![The Batch Export tab in the 3D View sidebar after installation.](/images/installation-tab.png)

## Update

Install the newer `.zip` over the current version. Scene settings live in the `.blend` file and are preserved. If Blender keeps an older version enabled, disable and enable the add-on once after installing.

## Quick start

1. Put each sprite in its own collection.
2. Open **Collections**, choose an export mode and tick the collections you want.
3. In **Camera & Framing**, choose one or more views.
4. In **Output & Naming**, set the **Output Directory**, format and name template.
5. In **Resolution**, set **Pixels / Unit** and padding.
6. Press **Analyze**. Fix anything listed in **Problems**.
7. Press **Batch Export**.

Analyze is a preflight only: it measures the canvas, plans file names and reports collisions without rendering. Batch Export renders each target collection in isolation.

## What you should get

With the default name template, one view writes one file per collection:

```text
{collection}          -> Body.png
{collection}_{axis}   -> Body_front.png
```

With animation and multiple views the add-on appends the missing tokens automatically. See [Output & Naming](../output-and-naming/) for the full order.

## First export checklist

- Save the `.blend` file before using a relative output directory such as `//sprites/`.
- Check the canvas in **Preview** or **Canvas Grid** before rendering a large run.
- Open **Log** after the export if a file is missing or a collection was skipped.
- Read [Collections & Targets](../collections/) next.
