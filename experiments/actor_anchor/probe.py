"""Non-acceptance actor-to-renderer ownership association experiment.

An owner identifies a sprite-chain allocation, not a semantic game object.
No title RAM addresses, threshold changes, or production evaluator imports.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Anchor:
    chain: int
    x: int
    y: int


def associate(points, owners):
    """Return a unique anchor only if every selected visible pixel agrees.

    owners maps screen coordinates to the last visible sprite-chain writer's
    raw 9-bit placement anchor. Missing/fixed/backdrop ownership rejects.
    This proves pixel provenance within the instrumented renderer only.
    """
    if not points:
        return None
    anchors = {owners.get(point) for point in points}
    if len(anchors) != 1 or None in anchors:
        return None
    anchor = anchors.pop()
    if (not isinstance(anchor, Anchor) or type(anchor.chain) is not int or
            not 0 <= anchor.chain < 381 or type(anchor.x) is not int or
            type(anchor.y) is not int or not 0 <= anchor.x < 512 or
            not 0 <= anchor.y < 512):
        return None
    return anchor


def allocation_delta(before, after):
    """Small unwrapped delta of one allocation; never a player identity claim."""
    if before is None or after is None or before.chain != after.chain:
        return None
    # Half-period has no unique direction. Do not silently choose a wrap branch.
    dx = (after.x - before.x) % 512
    dy = (after.y - before.y) % 512
    if dx == 256 or dy == 256:
        return None
    return (dx if dx < 256 else dx - 512,
            dy if dy < 256 else dy - 512)


def movement_window_failure(histories, start, width, minimum_dx, max_dx_error):
    """Universal original-metric check over recorded-history frame alternatives.

    Every action/control combination in the inclusive window must qualify in
    every recorded history. This diagnoses prospective acquisition windows; it
    makes no claim about unrecorded onset/phase histories or other predicates.
    """
    if not histories or width < 0:
        return 'missing_history_or_invalid_window'
    for action, control in histories:
        a = [action.get(frame) for frame in range(start, start + width + 1)]
        b = [control.get(frame) for frame in range(start, start + width + 1)]
        if any(shift is None for shift in a + b):
            return 'ambiguous_or_low_overlap'
        if any(shift[0] < minimum_dx for shift in a + b):
            return 'insufficient_movement'
        if any(abs(x[0] - y[0]) > max_dx_error for x in a for y in b):
            return 'paired_tolerance'
    return None
