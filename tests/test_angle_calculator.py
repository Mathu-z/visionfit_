import math

import pytest

from ai_engine.angle_calculator import angle_from_vertical, calculate_angle


def test_calculate_right_angle():
    assert calculate_angle((1, 0), (0, 0), (0, 1)) == pytest.approx(90)


def test_calculate_straight_angle():
    assert calculate_angle((-1, 0), (0, 0), (1, 0)) == pytest.approx(180)


def test_calculate_diagonal_right_angle():
    assert calculate_angle((300, 400), (200, 300), (100, 400)) == pytest.approx(90)


def test_calculate_forty_five_degree_angle():
    assert calculate_angle((1, 0), (0, 0), (1, 1)) == pytest.approx(45)


def test_rejects_coincident_points():
    with pytest.raises(ValueError):
        calculate_angle((0, 0), (0, 0), (1, 0))


@pytest.mark.parametrize("point", [None, (0,), (math.nan, 0), (0, math.inf), ("x", 0)])
def test_rejects_invalid_points(point):
    with pytest.raises(ValueError):
        calculate_angle(point, (0, 0), (1, 0))


def test_torso_lean_is_zero_when_upright():
    assert angle_from_vertical((0.5, 0.2), (0.5, 0.8)) == pytest.approx(0)


def test_torso_lean_is_correct_for_diagonal_coordinates():
    assert angle_from_vertical((100, 100), (0, 0)) == pytest.approx(45)


def test_rejects_coincident_torso_points():
    with pytest.raises(ValueError):
        angle_from_vertical((1, 1), (1, 1))