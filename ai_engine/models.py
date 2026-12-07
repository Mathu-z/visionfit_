"""Small data types shared by pose detection and exercise analysis."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Landmark:
    x: float
    y: float
    visibility: float


@dataclass(frozen=True)
class PoseFrame:
    landmarks: dict[str, Landmark]
    image_width: int = 1
    image_height: int = 1


@dataclass(frozen=True)
class AnalysisResult:
    exercise: str
    repetitions: int
    phase: str
    status: str
    feedback: str
    angles: dict[str, float]
