---
title: Troubleshooting & FAQ
description: Fix skipped targets, missing actions, name collisions, File Output warnings and other common export problems.
order: 7
---

## Start with Analyze

**Analyze** runs the same preflight as the export without rendering. It reports:

- the planned canvas;
- file names and collisions;
- missing views;
- File Output node problems;
- animation warnings;
- overwrite conflicts.

Read **Problems** first. Every entry names the collection and usually includes a fix hint. **Log** keeps the full report from the last run.

![The Problems panel listing name-token errors with the collection name and a fix hint.](/images/problems-panel.png)

## Common problems

### A target says `skipped`

The collection has no renderable geometry, or no views are enabled.

- Check that the collection and its nested collections contain visible mesh objects.
- Make sure at least one view is on.
- Turn off **Skip Empty Collections** only if an empty frame is intentional.

### A target says `disabled`

The row exists, but its export checkbox is off. Tick the checkbox in the target table.

### No actions are found

Animation is on, but a collection is exported as a still.

- Check that objects in the collection have an active action or an NLA strip with an action.
- Muted NLA tracks are included, so check the track content, not only its mute state.
- Check that the action has a valid frame range. An action with no frames is reported by Analyze.
- A collection without animation is expected to export the current frame as `still`.

### The wrong frames are exported

The add-on uses the action range, not the NLA strip range. If the action has **Manual Frame Range** enabled, that range wins; otherwise the keyframe range is used. Adjust the action range or the Frame Step.

### Names collide

Two targets resolve to the same output path. Common causes:

- the name template omits a required token;
- two collections have names that sanitize to the same path, such as `A/B` and `A\B`;
- File Output nodes write to the same path.

Change the name template or rename the collection. Check Path Preview for the planned paths.

### Unknown naming token

Only `{collection}`, `{axis}`, `{action}` and `{frame}` are supported. `{frame:04d}` is the padded form of the frame token. Remove or correct the unknown token.

### File Output node format mismatch

A File Output node writes its own format. If the node writes EXR and the main format is PNG, the main format is ignored for that node. Choose a matching node format, or enable **Also Save Main Render** if you also need the main output.

### A File Output node is skipped

The node may be disconnected, may collide with another node, may belong to a compositor effect disabled for rendering in Blender 5.3, or may be excluded by **Only Connected Nodes**. Check the node list in **Output & Naming** and the Problems panel.

### Overwrite Ask does not prompt in background mode

Blender cannot show the Ask dialog in background mode. The add-on falls back to **Error** and stops when a file already exists. Use **Overwrite**, **Skip** or **Add Suffix** for unattended renders.

### Preview does not show the target

- Select a target row first.
- Make sure at least one view is enabled.
- Exit another preview session before starting a new one.
- If the target is hidden in the Outliner, Preview should still show it; if it does not, check the add-on version and the Problems panel.

### The Batch Export tab is missing

- Confirm the add-on is enabled in **Edit > Preferences > Get Extensions**.
- Press <kbd>N</kbd> in the 3D View and check the sidebar category.
- Restart Blender after installing or updating the add-on.

### Too many animation tasks

The Animation panel warns above 1000 tasks. Increase **Frame Step**, reduce the number of views or split the collection into smaller actions.

## Where to look

| Place | What it contains |
| --- | --- |
| **Problems** | Errors, warnings and fix hints from Analyze. |
| **Log** | The last export report. **Copy Log** copies it; **Open Log** opens the file. |
| **Path Preview** | Planned file names and conflicts. |
| **Animation** | Action ranges, frame counts and task counts. |

## Still stuck

Open an issue on [GitHub](https://github.com/kirillhod/BlenderToSpritesBatchExporter/issues) and include:

- Blender version;
- add-on version;
- the exact message from Problems or Log;
- a short description of the collection and the expected output.
