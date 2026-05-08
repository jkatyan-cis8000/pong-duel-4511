"""Utils layer: Helper functions and utilities."""

from typing import Union


def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp a value between min and max."""
    return max(min_val, min(max_val, value))


def lerp(start: float, end: float, t: float) -> float:
    """Linear interpolation between start and end."""
    return start + (end - start) * t


def map_range(
    value: float,
    in_min: float,
    in_max: float,
    out_min: float,
    out_max: float
) -> float:
    """Map a value from one range to another."""
    return (value - in_min) * (out_max - out_min) / (in_max - in_min) + out_min


def sign(value: float) -> int:
    """Return the sign of a value: -1, 0, or 1."""
    if value > 0:
        return 1
    elif value < 0:
        return -1
    return 0


def distance(p1: "Position", p2: "Position") -> float:
    """Calculate Euclidean distance between two positions."""
    dx = p2.x - p1.x
    dy = p2.y - p1.y
    return (dx * dx + dy * dy) ** 0.5


def rects_overlap(
    x1: float, y1: float, w1: float, h1: float,
    x2: float, y2: float, w2: float, h2: float
) -> bool:
    """Check if two rectangles overlap."""
    return x1 < x2 + w2 and x1 + w1 > x2 and y1 < y2 + h2 and y1 + h1 > y2
