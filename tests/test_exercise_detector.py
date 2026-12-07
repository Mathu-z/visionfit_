import math

import pytest

from ai_engine.exercise_detector import ExerciseDetector
from ai_engine.models import Landmark, PoseFrame


def make_pose(exercise, angle, visibility=0.95, image_width=500, image_height=500):
    shoulder = (0.5, 0.25)
    hip = (0.5, 0.62)
    if exercise == "bicep_curl":
        elbow = (0.5, 0.48)
        wrist = (elbow[0] + 0.2 * math.sin(math.radians(angle)), elbow[1] - 0.2 * math.cos(math.radians(angle)))
        points = {
            "left_shoulder": shoulder,
            "left_elbow": elbow,
            "left_wrist": wrist,
            "left_hip": hip,
        }
    else:
        knee = (0.5, 0.68)
        ankle = (knee[0] + 0.2 * math.sin(math.radians(angle)), knee[1] - 0.2 * math.cos(math.radians(angle)))
        points = {
            "left_shoulder": shoulder,
            "left_hip": hip,
            "left_knee": knee,
            "left_ankle": ankle,
        }
    landmarks = {
        name: Landmark(x * 500 / image_width, y * 500 / image_height, visibility)
        for name, (x, y) in points.items()
    }
    return PoseFrame(landmarks, image_width, image_height)


def test_bicep_curl_counts_full_landmark_cycle():
    detector = ExerciseDetector("bicep_curl")
    result = None
    for angle in (170, 170, 55, 55, 55, 170, 170, 170):
        result = detector.analyze(make_pose("bicep_curl", angle, image_width=960, image_height=540))
    assert result is not None
    assert result.repetitions == 1
    assert "elbow" in result.angles


def test_squat_counts_full_landmark_cycle():
    detector = ExerciseDetector("squat")
    result = None
    for angle in (170, 170, 85, 85, 85, 170, 170, 170):
        result = detector.analyze(make_pose("squat", angle, image_width=960, image_height=540))
    assert result is not None
    assert result.repetitions == 1
    assert "knee" in result.angles


def test_low_visibility_does_not_advance_repetitions():
    detector = ExerciseDetector("bicep_curl")
    result = detector.analyze(make_pose("bicep_curl", 170, visibility=0.59))
    assert result.status == "Tracking Lost"
    assert result.repetitions == 0


def test_missing_landmarks_report_tracking_lost():
    result = ExerciseDetector("squat").analyze(PoseFrame({}))
    assert result.status == "Tracking Lost"
    assert result.repetitions == 0


def test_angle_calculation_scales_normalized_coordinates_to_frame_pixels():
    image_width, image_height = 960, 540
    pixel_points = {
        "left_shoulder": (580, 370),
        "left_elbow": (480, 270),
        "left_wrist": (380, 370),
        "left_hip": (480, 450),
    }
    pose = PoseFrame(
        {
            name: Landmark(x / image_width, y / image_height, 0.95)
            for name, (x, y) in pixel_points.items()
        },
        image_width,
        image_height,
    )

    result = ExerciseDetector("bicep_curl").analyze(pose)

    assert result.angles["elbow"] == pytest.approx(90)