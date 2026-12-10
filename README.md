<p align="center">
  <img src="site/public/logo.png" width="120" height="120" alt="Blender To Sprites Batch Exporter logo">
</p>

<h1 align="center">Blender To Sprites Batch Exporter</h1>

<p align="center"><a href="https://github.com/kirillhod/BlenderToSpritesBatchExporter/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/kirillhod/BlenderToSpritesBatchExporter?sort=semver&label=release"></a> <a href="https://docs.blender.org/manual/en/5.2/"><img alt="Blender 5.2 or newer" src="https://img.shields.io/badge/Blender-5.2%2B-orange"></a> <a href="LICENSE"><img alt="License: GPL-3.0-or-later" src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue"></a></p>

<p align="center"><a href="#features">Features</a> · <a href="#requirements">Requirements</a> · <a href="#installation">Installation</a> · <a href="#quick-start">Quick start</a> · <a href="#manual">Manual</a> · <a href="#for-developers">For developers</a> · <a href="#license">License</a></p>

---

The add-on frames each
[collection](https://docs.blender.org/manual/en/5.2/scene_layout/collections/index.html)
with an
[orthographic camera](https://docs.blender.org/manual/en/5.2/render/cameras.html),
renders it alone and saves it as a separate file. It is made for 2D games,
pixel art, isometric assets and any workflow that needs many clean renders.

Read the full manual at
**[kirillhod.github.io/BlenderToSpritesBatchExporter](https://kirillhod.github.io/BlenderToSpritesBatchExporter/)**.
It covers collections, views, animation, naming, File Output nodes, presets and
troubleshooting in English and Russian.

## Features

| Feature | What it does |
| --- | --- |
| **One sprite per collection** | Frames each collection automatically and saves one file per selected view. |
| **Multi-view** | Top, bottom, front, back, right and left; all selected views share one canvas and one orthographic scale per collection. |
| **Collections list** | Checkbox table with All, None, Active and Activate; it follows collection creation, deletion and renaming without a manual refresh. |
| **Always Include** | Keeps lights, props or shared parts visible in every render. |
| **Per-collection overrides** | View, Framing and Resolution can be overridden for one collection without touching the globals. |
| **Preview and canvas grid** | Camera-view preview of the selected collection and an output-pixel grid with the canvas resolution, both without rendering. |
| **Animation** | Every action used by a collection is exported over its own frame range, one file per frame. |
| **Output** | Transparent background, padding, pixel scale, square output, and PNG, JPEG, WebP, EXR and other main-render formats. |
| **Naming and File Output** | `{collection}` and `{axis}` templates; Image and Multi-Layer EXR nodes add their socket name. |
| **Presets and preflight** | 4 and 6 direction presets, JSON presets, path preview, Problems, report and log. |
| **Overwrite policy** | Overwrite by default; Ask, Error, Skip and Add Suffix are also available. |

## Requirements

**Blender 5.2 or newer.** Tested with 5.2.4 LTS and 5.3.1.

## Installation

1. Open the
   [Releases page](https://github.com/kirillhod/BlenderToSpritesBatchExporter/releases)
   and download the latest `.zip` file. Do not unpack it.
2. In Blender open **Edit > Preferences** and click
   [**Get Extensions**](https://docs.blender.org/manual/en/5.2/editors/preferences/extensions.html).
3. Click **Install from Disk** and choose the downloaded zip.
4. Enable **Blender To Sprites Batch Exporter**.
5. In the 3D View press <kbd>N</kbd> and open the **Batch Export** tab in the
   [Sidebar](https://docs.blender.org/manual/en/5.2/editors/3dview/sidebar.html).

## Quick start

1. Put each sprite in its own collection.
2. In the **Batch Export** tab, open
   [**Collections**](https://docs.blender.org/manual/en/5.2/scene_layout/collections/index.html)
   and tick the collections you want.
3. In **Camera & Framing**, choose one or more views.
4. Choose an **Output Directory** and set **Pixels / Unit**, **Padding** and
   **Filter Size**.
5. Press **Analyze** to check paths and problems.
6. Press **Batch Export**.

## Manual

| Page | Covers |
| --- | --- |
| [Collections & targets](https://kirillhod.github.io/BlenderToSpritesBatchExporter/manual/collections/) | Target list, export filters, Always Include and per-collection overrides. |
| [Views, framing & resolution](https://kirillhod.github.io/BlenderToSpritesBatchExporter/manual/views-and-resolution/) | Six views, the shared canvas, Preview and Canvas Grid. |
| [Animation](https://kirillhod.github.io/BlenderToSpritesBatchExporter/manual/animation/) | Actions, frame ranges, file names and the NLA limit. |
| [Output, naming & File Output](https://kirillhod.github.io/BlenderToSpritesBatchExporter/manual/output-and-naming/) | Formats, name templates, File Output nodes and overwrite policy. |
| [Presets & pixel art](https://kirillhod.github.io/BlenderToSpritesBatchExporter/manual/presets-and-pixel-art/) | Built-in and JSON presets, crisp pixel settings. |
| [Troubleshooting](https://kirillhod.github.io/BlenderToSpritesBatchExporter/manual/troubleshooting/) | Skipped targets, name collisions, node warnings and restore problems. |

## For developers

The add-on code is in `blender_to_sprites_batch_exporter/`.

```powershell
./tests/run_unit_tests.ps1      # unit tests, Blender-free
./tests/run_tests.ps1           # Blender smoke suite
./tools/build_zip.ps1           # release zip
npm ci --prefix site            # documentation dependencies
npm --prefix site run build     # static documentation site
```

## License

Licensed under [GPL-3.0-or-later](https://www.gnu.org/licenses/gpl-3.0.html).
See [LICENSE](LICENSE) for the full text.
