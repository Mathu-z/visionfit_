from ai_engine.form_analyzer import FormAnalyzer
from ai_engine.models import Landmark


def make_curl_landmarks(elbow_x):
    return {
        "left_shoulder": Landmark(0.5, 0.3, 0.95),
        "left_elbow": Landmark(elbow_x, 0.5, 0.95),
    }


def test_curl_flags_excessive_elbow_drift_while_moving():
    analyzer = FormAnalyzer()
    analyzer.analyze("bicep_curl", make_curl_landmarks(0.5), "left", "moving", 0, False)
    correction = analyzer.analyze("bicep_curl", make_curl_landmarks(0.58), "left", "moving", 0, False)
    assert correction == "Keep your elbows steady."


def test_incomplete_curl_has_a_clear_correction():
    analyzer = FormAnalyzer()
    correction = analyzer.analyze("bicep_curl", make_curl_landmarks(0.5), "left", "moving", 0, True)
    assert correction == "Complete the curl."


def test_shallow_squat_return_has_a_clear_correction():
    analyzer = FormAnalyzer()
    correction = analyzer.analyze("squat", {}, "left", "standing", 0, True)
    assert correction == "Try a deeper squat."