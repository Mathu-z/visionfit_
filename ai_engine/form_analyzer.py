"""Heuristic form checks for the two supported exercises."""

from ai_engine.models import Landmark


class FormAnalyzer:
    def __init__(self, torso_lean_limit: float = 35.0, elbow_drift_limit: float = 0.30) -> None:
        self.torso_lean_limit = torso_lean_limit
        self.elbow_drift_limit = elbow_drift_limit
        self._elbow_anchor: tuple[float, float] | None = None

    def analyze(
        self,
        exercise: str,
        landmarks: dict[str, Landmark],
        side: str,
        phase: str,
        torso_lean: float,
        incomplete: bool,
    ) -> str:
        if exercise == "bicep_curl":
            return self._analyze_curl(landmarks, side, phase, torso_lean, incomplete)
        return self._analyze_squat(phase, torso_lean, incomplete)

    def _analyze_curl(
        self,
        landmarks: dict[str, Landmark],
        side: str,
        phase: str,
        torso_lean: float,
        incomplete: bool,
    ) -> str:
        elbow = landmarks[f"{side}_elbow"]
        shoulder = landmarks[f"{side}_shoulder"]
        arm_length = max(((shoulder.x - elbow.x) ** 2 + (shoulder.y - elbow.y) ** 2) ** 0.5, 0.001)

        if phase in ("moving", "contracted", "returning"):
            if self._elbow_anchor is None:
                self._elbow_anchor = (elbow.x, elbow.y)
            drift = ((elbow.x - self._elbow_anchor[0]) ** 2 + (elbow.y - self._elbow_anchor[1]) ** 2) ** 0.5
            if drift / arm_length > self.elbow_drift_limit:
                return "Keep your elbows steady."
        else:
            self._elbow_anchor = None

        if incomplete:
            return "Complete the curl."
        if torso_lean > self.torso_lean_limit:
            return "Keep your torso upright."
        return ""

    def _analyze_squat(self, phase: str, torso_lean: float, incomplete: bool) -> str:
        if torso_lean > self.torso_lean_limit and phase not in ("standing", "waiting"):
            return "Keep your chest up."
        if incomplete:
            return "Try a deeper squat."
        return ""