"""Expand target collections and views into render tasks."""

from dataclasses import dataclass


@dataclass
class RenderTask:
    """One render: a collection, an action, an axis and a frame.

    The action is an :class:`ActionRef` so the job can apply its owner slots.
    Still tasks keep ``action`` and ``frame`` empty.
    """

    collection: object
    axis: str
    action: object | None = None
    frame: int | None = None
    canvas: object | None = None
    output_plan: object | None = None
    node_plans: tuple = ()
    skip_reason: str = ""
    target: object | None = None

    @property
    def action_name(self):
        action = getattr(self.action, "action", None) if self.action is not None else None
        return str(getattr(action, "name", "") or "")


def expand_tasks(targets):
    """Expand targets in collection -> action -> axis -> frame order."""
    tasks = []
    for target in targets:
        collection = getattr(target, "collection", None)
        axes = getattr(target, "axes", ()) or ()
        if isinstance(axes, str):
            axes = (axes,)
        else:
            axes = tuple(axes)
        canvas = getattr(target, "frame", None)
        output_plan = getattr(target, "output_plan", None)
        node_plans = tuple(getattr(target, "node_plans", ()) or ())
        skip_reason = str(getattr(target, "skip_reason", "") or "")
        action_plans = tuple(getattr(target, "action_plans", ()) or ())
        if not axes:
            tasks.append(
                RenderTask(
                    collection=collection,
                    axis="",
                    canvas=canvas,
                    output_plan=output_plan,
                    node_plans=node_plans,
                    skip_reason=skip_reason or "no views",
                    target=target,
                )
            )
            continue
        if action_plans:
            if not any(getattr(ref, "frames", ()) for ref in action_plans):
                tasks.append(
                    RenderTask(
                        collection=collection,
                        axis="",
                        canvas=canvas,
                        output_plan=output_plan,
                        node_plans=node_plans,
                        skip_reason=skip_reason or "no frames",
                        target=target,
                    )
                )
                continue
            for ref in action_plans:
                for axis in axes:
                    for frame in getattr(ref, "frames", ()) or ():
                        tasks.append(
                            RenderTask(
                                collection=collection,
                                axis=axis,
                                action=ref,
                                frame=frame,
                                canvas=canvas,
                                output_plan=output_plan,
                                node_plans=node_plans,
                                skip_reason=skip_reason,
                                target=target,
                            )
                        )
            continue
        for axis in axes:
            tasks.append(
                RenderTask(
                    collection=collection,
                    axis=axis,
                    canvas=canvas,
                    output_plan=output_plan,
                    node_plans=node_plans,
                    skip_reason=skip_reason,
                    target=target,
                )
            )
    return tasks
