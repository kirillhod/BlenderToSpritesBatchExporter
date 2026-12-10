---
title: Collections & Targets
description: Choose what to export, read the target table and override view, framing or resolution for one collection.
order: 2
---

## What a target is

A **target** is a collection selected for export. The add-on keeps a persistent registry of target rows, and the current export mode filters which collections appear in that list.

Changing the export mode never deletes registry entries and never resets enabled flags. Switching back restores the previous selection.

## Export modes

| Mode | What it shows |
| --- | --- |
| **All Collections** | Every collection in the scene. |
| **Only Included** | Collections that are not excluded from the view layer. |
| **Active Collection** | The collection selected in the Outliner. |
| **Top-Level Only** | Collections directly under the scene collection. |

**All** and **None** affect only the targets visible in the current mode.

## The target table

Each row contains:

- the enabled checkbox;
- the collection icon, or a gear when at least one override is on;
- the collection name;
- the **Canvas** column;
- the **Anim** column when **Export Animations** is on.

![The Collections panel after Analyze: three targets with canvas sizes and animation status.](/images/collections-panel.png)

Canvas shows the planned output size after Analyze. When animation is off it can also show the view count, for example `512x512 4v`. With animation on, the canvas shows the size only and the animation moves to its own column.

| Anim value | Meaning |
| --- | --- |
| `2a 6f` | Two actions, six sampled frames in total. |
| `6f` | One action, six frames. |
| `still` | The collection is exported at the current frame; it has no actions. |
| `skipped` | The collection has no renderable geometry or no views. |
| `disabled` | The row is present but the export checkbox is off. |

The row is empty before Analyze and after any change that invalidates the analysis.

## Sync and selection

New collections appear automatically. Deleted collections disappear. Renaming is treated as a delete plus an add, so check the row after renaming a collection.

**Refresh Targets** is a manual fallback for unusual scene changes.

- **All** enables every visible target.
- **None** disables every visible target.
- **Active** enables only the active collection.
- **Activate** selects the target collection in the Outliner.

Selecting a collection in the Outliner also selects its target row, and selecting a row selects the collection in the Outliner.

## Always Include

Objects that should stay visible in every render belong in **Always Include**. The closed section shows the collection count; open it to add or remove collections.

- **Isolation: Exclude Collections** removes other collections from the view layer.
- **Isolation: Disable in Renders** hides other objects with render flags. It is safer for linked objects but can be slower.
- **Always Keep Lights** keeps collections that contain lights visible during isolation. Other objects in those collections may also appear.

## Per-collection overrides

The visible active row opens three override groups:

| Group | What it changes |
| --- | --- |
| **View** | Which of the six views this collection uses. |
| **Framing** | Camera margin and padding. |
| **Resolution** | Pixels per unit, resolution multiple, square output and min/max size. |

A group is a plain checkbox row while off. Turn it on to copy the global values into the collection and open the fields. Turn it off to return to the global values.

Overrides affect only the collection that owns them. A gear replaces the collection icon in the target table when any group is on.

> **Note:** Overrides are stored per target row. They are not copied to other collections and are not changed by presets.

## Skip empty collections

**Skip Empty Collections** removes collections without renderable geometry from the run instead of rendering an empty canvas. Turn it off only if an empty frame is intentional.

Read [Views, Framing & Resolution](../views-and-resolution/) next.
