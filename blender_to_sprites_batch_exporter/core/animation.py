"""Discover the actions used by a collection and sample their frames.

The module is Blender-free so the discovery rules and the restore contract can
be unit tested with fake actions, owners and NLA tracks.
"""

import math
from dataclasses import dataclass

__all__ = (
    "ActionRef",
    "AnimationSnapshot",
    "OwnerAnimationState",
    "OwnerRef",
    "action_frames",
    "apply_action",
    "collect_collection_actions",
    "restore_animation",
    "snapshot_animation",
)


@dataclass(frozen=True)
class OwnerRef:
    """One object that uses an action, with the slot it already uses."""

    owner: object
    slot: object | None = None


@dataclass(frozen=True)
class ActionRef:
    """One action, its owners and the frames that will be exported.

    Each owner keeps its own slot: a shared action can have one slot per object.
    """

    action: object
    owners: tuple = ()
    frames: tuple = ()
    notes: tuple = ()

    @property
    def owner_objects(self):
        return tuple(owner.owner for owner in self.owners)


@dataclass(frozen=True)
class OwnerAnimationState:
    """Saved animation state for one object."""

    owner: object
    action: object | None
    slot: object | None
    nla_mute: tuple = ()
    had_animation_data: bool = True


@dataclass(frozen=True)
class AnimationSnapshot:
    """Action, slot and NLA mute state for a set of objects."""

    entries: tuple = ()


def _pointer(value):
    getter = getattr(value, "as_pointer", None)
    if getter is not None:
        try:
            return getter()
        except Exception:  # noqa: BLE001
            pass
    return id(value)


def _name(value):
    for attribute in ("name", "name_display", "identifier"):
        text = getattr(value, attribute, None)
        if text:
            return str(text)
    return ""


def _id_type(owner):
    return str(getattr(owner, "id_type", "") or "OBJECT")


def _slots(action):
    return tuple(getattr(action, "slots", ()) or ())


def _compatible_slots(action, owner):
    owner_type = _id_type(owner)
    return tuple(
        slot
        for slot in _slots(action)
        if str(getattr(slot, "target_id_type", "") or "") in (owner_type, "UNSPECIFIED")
    )


def _iter_objects(collection, visited=None):
    if visited is None:
        visited = set()
    key = _pointer(collection)
    if key in visited:
        return
    visited.add(key)
    for owner in getattr(collection, "objects", ()) or ():
        yield owner
    for child in getattr(collection, "children", ()) or ():
        yield from _iter_objects(child, visited)


def _add_reference(found, action, owner, slot, priority):
    key = _pointer(action)
    entry = found.get(key)
    if entry is None:
        entry = {"action": action, "owners": {}}
        found[key] = entry
    owner_key = _pointer(owner)
    current = entry["owners"].get(owner_key)
    if (
        current is None
        or priority < current[2]
        or (priority == current[2] and current[1] is None and slot is not None)
    ):
        entry["owners"][owner_key] = (owner, slot, priority)


def _collect_object_actions(owner, found):
    animation = getattr(owner, "animation_data", None)
    if animation is None:
        return
    action = getattr(animation, "action", None)
    if action is not None:
        _add_reference(
            found, action, owner, getattr(animation, "action_slot", None), 0
        )
    for track in getattr(animation, "nla_tracks", ()) or ():
        for strip in getattr(track, "strips", ()) or ():
            strip_action = getattr(strip, "action", None)
            if strip_action is None:
                continue
            _add_reference(
                found,
                strip_action,
                owner,
                getattr(strip, "action_slot", None),
                1,
            )


def _resolve_owner_slot(action, owner, preferred, notes):
    if preferred is not None:
        return OwnerRef(owner, preferred)
    slots = _slots(action)
    if not slots:
        return OwnerRef(owner, None)
    compatible = _compatible_slots(action, owner)
    if not compatible:
        notes.append(
            "%s: no %s slot for %s."
            % (_name(action), _id_type(owner), _name(owner) or "object")
        )
        return OwnerRef(owner, None)
    if len(compatible) > 1:
        notes.append(
            "%s: %d compatible slots for %s; using %s."
            % (
                _name(action),
                len(compatible),
                _name(owner) or "object",
                _name(compatible[0]) or "the first one",
            )
        )
    return OwnerRef(owner, compatible[0])


def collect_collection_actions(collection, frame_step=1):
    """Return one ActionRef per action used by the collection subtree.

    Active actions and actions referenced by NLA strips are collected. Muted
    tracks are included. Owners are deduplicated and keep the action slot they
    already use; a fallback slot and an ambiguity note are produced when the
    owner has no slot.
    """
    found = {}
    for owner in _iter_objects(collection):
        _collect_object_actions(owner, found)

    refs = []
    for entry in found.values():
        action = entry["action"]
        notes = []
        owners = []
        for owner, preferred, _priority in sorted(
            entry["owners"].values(),
            key=lambda value: (_name(value[0]).casefold(), _name(value[0])),
        ):
            owners.append(_resolve_owner_slot(action, owner, preferred, notes))
        frames = action_frames(action, frame_step)
        if not frames:
            notes.append("%s: no frames to export." % (_name(action) or "action"))
        refs.append(
            ActionRef(
                action=action,
                owners=tuple(owners),
                frames=frames,
                notes=tuple(notes),
            )
        )
    refs.sort(key=lambda ref: (_name(ref.action).casefold(), _name(ref.action)))
    return refs


def action_frames(action, step=1):
    """Sample whole frames, rounding the action range outward."""
    try:
        step = int(step)
    except (TypeError, ValueError):
        step = 1
    step = max(1, step)

    if getattr(action, "use_frame_range", False):
        start = getattr(action, "frame_start", 0.0)
        end = getattr(action, "frame_end", 0.0)
    else:
        frame_range = getattr(action, "frame_range", None)
        try:
            start, end = frame_range[0], frame_range[1]
        except (IndexError, TypeError):
            return ()

    try:
        start = float(start)
        end = float(end)
    except (TypeError, ValueError):
        return ()
    if not (math.isfinite(start) and math.isfinite(end)):
        return ()

    if start > end:
        start, end = end, start
    start = math.floor(start)
    end = math.ceil(end)
    return tuple(range(start, end + 1, step))


def apply_action(ref):
    """Assign the action and slot to every owner and mute their NLA tracks."""
    for owner_ref in ref.owners:
        owner = owner_ref.owner
        animation = getattr(owner, "animation_data", None)
        if animation is None:
            animation = owner.animation_data_create()
        animation.action = ref.action
        if owner_ref.slot is not None:
            animation.action_slot = owner_ref.slot
        for track in getattr(animation, "nla_tracks", ()) or ():
            track.mute = True


def snapshot_animation(owners):
    """Save action, slot and NLA mute state for objects or OwnerRef values."""
    entries = []
    seen = set()
    for value in owners:
        owner = value.owner if isinstance(value, OwnerRef) else value
        key = _pointer(owner)
        if key in seen:
            continue
        seen.add(key)
        animation = getattr(owner, "animation_data", None)
        if animation is None:
            entries.append(OwnerAnimationState(owner, None, None, (), False))
            continue
        tracks = tuple(getattr(animation, "nla_tracks", ()) or ())
        entries.append(
            OwnerAnimationState(
                owner=owner,
                action=getattr(animation, "action", None),
                slot=getattr(animation, "action_slot", None),
                nla_mute=tuple(bool(getattr(track, "mute", False)) for track in tracks),
                had_animation_data=True,
            )
        )
    return AnimationSnapshot(tuple(entries))


def restore_animation(snapshot):
    """Restore the state saved by snapshot_animation."""
    for state in snapshot.entries:
        owner = state.owner
        animation = getattr(owner, "animation_data", None)
        if not state.had_animation_data:
            if animation is not None:
                owner.animation_data_clear()
            continue
        if animation is None:
            animation = owner.animation_data_create()
        animation.action = state.action
        if state.action is not None and state.slot is not None:
            animation.action_slot = state.slot
        tracks = tuple(getattr(animation, "nla_tracks", ()) or ())
        for track, mute in zip(tracks, state.nla_mute):
            track.mute = mute
