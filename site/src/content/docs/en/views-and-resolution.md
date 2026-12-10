---
title: Views, Framing & Resolution
description: Choose orthographic views, control the shared canvas and check the result in Preview or Canvas Grid.
order: 3
---

## Views

**Camera & Framing** shows six view toggles in a 3×2 grid: Top, Bottom, Front, Back, Right and Left. At least one view is required for every target.

All selected views of one collection share:

- one canvas size;
- one orthographic scale;
- one camera fit.

This prevents a wide side view from producing a smaller sprite than a narrow front view. The first active view in Top, Bottom, Front, Back, Right, Left order is the one used by Preview.

![Camera & Framing and Resolution panels: six view buttons, margin, padding and the shared canvas settings.](/images/views-panel.png)

Per-collection view overrides are described in [Collections & Targets](../collections/).

## Framing

- **Margin** adds distance between the temporary camera and the collection bounds. It keeps geometry away from the camera clipping plane.
- **Remove Camera** deletes the temporary camera after the export. Turn it off if you want to inspect the camera afterwards.

The add-on creates a temporary orthographic camera for the target. It does not modify your existing camera; the scene camera is restored when the job finishes or is cancelled.

## Resolution

The output canvas is calculated from the collection bounds:

- **Pixels / Unit** sets how many output pixels represent one Blender unit. Higher values produce larger sprites.
- **Round To Multiple Of** rounds width and height up to a multiple. Use it to keep sprite sizes consistent.
- **Square Output** forces the same width and height.
- **Min Res** and **Max Res** clamp the result. `0` means unlimited.

Padding is measured around the collection:

- **Pixels** adds a fixed number of output pixels.
- **Units** adds a distance in Blender units.

The same padded canvas is used for every view and every animation frame of a collection.

## Preview

**Preview** switches the 3D View to camera view for the active target. It uses the resolved canvas, framing and overrides, hides other collections, keeps lights and writes no files.

- Preview follows the active target row and any override change.
- Framing, padding, pixel scale and resolution changes refit the preview immediately while you drag them.
- A target hidden in the Outliner is shown while previewed; both viewport hide states are restored on exit.
- **Exit Preview**, leaving camera view, saving or unloading the add-on restores the camera, resolution and visibility.
- Preview is a viewport mode, not a render. Use Material Preview or Rendered shading to see materials.

## Canvas Grid

**Canvas Grid** sits next to Preview. It draws:

- the output canvas frame;
- a grid that follows output pixels and adapts to viewport zoom;
- a center cross;
- the current canvas resolution at the frame border.

The grid follows Preview and the active target's overrides. It is a guide only and never appears in rendered files.

![Canvas Grid over the camera view: canvas frame, pixel grid, center cross and the resolution label.](/images/canvas-grid.png)

## A practical check

For a 4-direction character:

1. Enable Front, Back, Right and Left.
2. Set Pixels / Unit and padding.
3. Press Analyze to see the shared canvas.
4. Open Preview and check that all four views fit.
5. Turn on Canvas Grid to inspect the pixel border.

Read [Animation](../animation/) next.
