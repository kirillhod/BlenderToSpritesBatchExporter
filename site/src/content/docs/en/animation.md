---
title: Animation
description: Export every action used by a collection over its own frame range, with one shared canvas.
order: 4
---

## Enable animation

Open the **Animation** panel and turn on **Export Animations**. **Frame Step** controls sampling:

- `1` exports every frame;
- `2` exports every second frame;
- fractional positions are rounded outward to whole frames.

Animation is off by default. With it off, the add-on exports the current frame as a still and the output is unchanged.

## How actions are discovered

For every target collection, the add-on walks the collection and its nested collections and collects:

- the active action on each object's animation data;
- every action referenced by an NLA strip.

The result is deduplicated by action. Muted NLA tracks are included, so a temporarily muted action still appears in the list.

For each action the add-on uses the **action range**, not the NLA strip range:

- if the action has **Manual Frame Range** enabled, that range is used;
- otherwise the action's keyframe range is used;
- start and end are rounded outward to whole frames.

Each owner keeps its action slot. When an object has no compatible slot, Analyze adds a warning.

## One canvas for the whole collection

Animation changes object positions over time. To keep a sprite sequence stable, the preflight samples every action frame, unions the bounds of all frames, and builds one canvas and one orthographic scale for the collection.

All actions, views and frames of that collection therefore share the same size. A frame where the character raises a sword does not get a larger canvas than an idle frame.

## Task order

Rendering runs in this order:

1. collection;
2. action;
3. view axis;
4. frame.

This keeps files for one action together and makes cancel and resume easier to reason about.

## Names

Animation uses the same name template as stills, with two extra tokens:

| Token | Value |
| --- | --- |
| `{action}` | Action name. |
| `{frame}` | Frame number. |
| `{frame:04d}` | Frame number padded to four digits. |

If a token is missing from the template, the add-on appends it automatically in this order: action, axis, frame. The frame token is appended as `{frame:04d}`.

Example with two actions, two views and a template of `{collection}`:

```text
Body_Walk_front_0001.png
Body_Walk_front_0002.png
Body_Run_front_0005.png
Body_Run_front_0006.png
```

## The Animation panel

After Analyze, the panel shows:

- total actions, frames and tasks;
- one line per collection with actions, frame count and each action range;
- a warning above 1000 planned tasks;
- a note for collections without actions, which are exported as stills.

![The Animation panel after Analyze: action, frame and task counts with each action range.](/images/animation-panel.png)

Increase Frame Step or reduce views or actions if the task count is too high.

## Path Preview

When animation is on, Path Preview shows the first three planned files plus the total file count and any conflicts. The full report stays in **Log**.

## Limitations

> **Important:** NLA blending and layered action mixes are not baked. The add-on evaluates one action at a time and mutes NLA tracks while rendering an action.

This means:

- an NLA stack that blends several actions into one pose is not reproduced;
- strip timing, offsets and blending are not used to change the action range;
- muted tracks still contribute actions to the discovery list;
- only the action itself is evaluated for each frame.

If you need a baked result, bake the animation to a single action in Blender before exporting.

## Cancel and restore

Cancelling an animation export restores:

- the current frame;
- active actions and their slots;
- NLA track mute state;
- the scene camera;
- render resolution and other temporary settings.

Collections and visibility are restored as well. The scene should look the same as before the job.

Read [Output & Naming](../output-and-naming/) next.
