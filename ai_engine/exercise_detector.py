"""Exercise-specific landmark selection, angle calculation, and feedback."""

import math

from ai_engine.angle_calculator import angle_from_vertical, calculate_angle
from ai_engine.feedback import build_feedback
from ai_engine.form_analyzer import FormAnalyzer
from ai_engine.models import AnalysisResult, Landmark, PoseFrame
from ai_engine.rep_counter import AngleSmoother, CycleRepCounter


class ExerciseDetector:
    MIN_VISIBILITY = 0.60

    def __init__(self, exercise: str = "bicep_curl") -> None:
        self.form_analyzer = FormAnalyzer()
        self.set_exercise(exercise)

    def set_exercise(self, exercise: str) -> None:
        if exercise not in ("bicep_curl", "squat"):
            raise ValueError("Supported exercises: bicep_curl, squat")
        self.exercise = exercise
        if exercise == "bicep_curl":
            self.counter = CycleRepCounter(150, 65, "extended", "contracted")
            self.angle_name = "elbow"
        else:
            self.counter = CycleRepCounter(155, 100, "standing", "squat")
            self.angle_name = "knee"
        self.smoother = AngleSmoother()
        self.form_analyzer = FormAnalyzer()

    def analyze(self, pose: PoseFrame) -> AnalysisResult:
        if pose.image_width <= 0 or pose.image_height <= 0:
            return self._tracking_lost()
        candidate = self._best_candidate(pose.landmarks)
        if candidate is None:
            return self._tracking_lost()

        side, required = candidate
        scaled = {
            name: Landmark(
                landmark.x * pose.image_width,
                landmark.y * pose.image_height,
                landmark.visibility,
            )
            for name, landmark in required.items()
        }
        points = {name: (landmark.x, landmark.y) for name, landmark in scaled.items()}
        try:
            if self.exercise == "bicep_curl":
                raw_angle = calculate_angle(points["shoulder"], points["elbow"], points["wrist"])
            else:
                raw_angle = calculate_angle(points["hip"], points["knee"], points["ankle"])
            torso_lean = angle_from_vertical(points["shoulder"], points["hip"])
        except ValueError:
            return self._tracking_lost()

        angle = self.smoother.update(raw_angle)
        update = self.counter.observe(angle)
        selected = {f"{side}_{name}": landmark for name, landmark in scaled.items()}
        correction = self.form_analyzer.analyze(
            self.exercise,
            selected,
            side,
            update.phase,
            torso_lean,
            update.incomplete,
        )
        status, message = build_feedback("correction" if correction else "good", correction)
        return AnalysisResult(
            self.exercise,
            update.repetitions,
            update.phase,
            status,
            message,
            {self.angle_name: angle, "torso_lean": torso_lean},
        )

    def _best_candidate(
        self, landmarks: dict[str, Landmark]
    ) -> tuple[str, dict[str, Landmark]] | None:
        names = ("shoulder", "elbow", "wrist", "hip") if self.exercise == "bicep_curl" else (
            "shoulder", "hip", "knee", "ankle"
        )
        candidates: list[tuple[float, str, dict[str, Landmark]]] = []
        for side in ("left", "right"):
            selected = {name: landmarks.get(f"{side}_{name}") for name in names}
            if any(not self._valid_landmark(item) for item in selected.values()):
                continue
            complete = {name: item for name, item in selected.items() if item is not None}
            confidence = min(item.visibility for item in complete.values())
            candidates.append((confidence, side, complete))
        if not candidates:
            return None
        _, side, selected = max(candidates, key=lambda candidate: candidate[0])
        return side, selected

    @classmethod
    def _valid_landmark(cls, landmark: Landmark | None) -> bool:
        if landmark is None:
            return False
        try:
            return (
                math.isfinite(landmark.visibility)
                and landmark.visibility >= cls.MIN_VISIBILITY
                and math.isfinite(landmark.x)
                and math.isfinite(landmark.y)
            )
        except (TypeError, OverflowError):
            return False

    def _tracking_lost(self) -> AnalysisResult:
        status, message = build_feedback("tracking_lost")
        return AnalysisResult(self.exercise, self.counter.repetitions, "tracking", status, message, {})