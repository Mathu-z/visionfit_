"""Joint-angle helpers using image or normalized image coordinates."""

import math
from collections.abc import Sequence


def _point_2d(point: Sequence[float]) -> tuple[float, float]:
    try:
        if len(point) != 2:
            raise ValueError("Each point must contain exactly two coordinates")
        x, y = point
        finite = math.isfinite(x) and math.isfinite(y)
    except (TypeError, OverflowError) as error:
        raise ValueError("Coordinates must be finite numbers") from error
    if not finite:
        raise ValueError("Coordinates must be finite numbers")
    return x, y


def calculate_angle(
    first: Sequence[float],
    vertex: Sequence[float],
    third: Sequence[float],
) -> float:
    """Return the 0-180 degree angle at vertex; reject degenerate points."""
    first_x, first_y = _point_2d(first)
    vertex_x, vertex_y = _point_2d(vertex)
    third_x, third_y = _point_2d(third)
    first_vector = (first_x - vertex_x, first_y - vertex_y)
    third_vector = (third_x - vertex_x, third_y - vertex_y)
    first_length = math.hypot(*first_vector)
    third_length = math.hypot(*third_vector)
    if first_length == 0 or third_length == 0:
        raise ValueError("Cannot calculate an angle with coincident points")

    dot_product = first_vector[0] * third_vector[0] + first_vector[1] * third_vector[1]
    cosine = dot_product / (first_length * third_length)
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))


def angle_from_vertical(top: Sequence[float], bottom: Sequence[float]) -> float:
    """Return the absolute torso lean from vertical in the image plane."""
    top_x, top_y = _point_2d(top)
    bottom_x, bottom_y = _point_2d(bottom)
    horizontal = abs(top_x - bottom_x)
    vertical = abs(top_y - bottom_y)
    if horizontal == 0 and vertical == 0:
        raise ValueError("Cannot calculate torso lean with coincident points")
    return math.degrees(math.atan2(horizontal, vertical))