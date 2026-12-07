"""Hysteretic state machine for complete extension-contraction cycles."""

from collections import deque
from dataclasses import dataclass
from statistics import median


@dataclass(frozen=True)
class CounterUpdate:
    repetitions: int
    phase: str
    rep_completed: bool = False
    incomplete: bool = False


class AngleSmoother:
    def __init__(self, window_size: int = 5) -> None:
        self._samples: deque[float] = deque(maxlen=window_size)

    def update(self, angle: float) -> float:
        self._samples.append(angle)
        return median(self._samples)


class CycleRepCounter:
    """Count a rep only after reaching both configured range endpoints."""

    def __init__(
        self,
        extended_threshold: float,
        contracted_threshold: float,
        start_phase: str,
        contracted_phase: str,
    ) -> None:
        if contracted_threshold >= extended_threshold:
            raise ValueError("Contracted threshold must be below extended threshold")
        self.extended_threshold = extended_threshold
        self.contracted_threshold = contracted_threshold
        self.start_phase = start_phase
        self.contracted_phase = contracted_phase
        self.repetitions = 0
        self._ready = False
        self._state = "waiting"

    def observe(self, angle: float) -> CounterUpdate:
        if not 0 <= angle <= 180:
            return CounterUpdate(self.repetitions, "tracking")

        if not self._ready:
            if angle >= self.extended_threshold:
                self._ready = True
                self._state = "ready"
                return CounterUpdate(self.repetitions, self.start_phase)
            return CounterUpdate(self.repetitions, "waiting")

        if angle >= self.extended_threshold:
            if self._state == "contracted":
                self.repetitions += 1
                self._state = "ready"
                return CounterUpdate(self.repetitions, self.start_phase, rep_completed=True)
            if self._state == "moving":
                self._state = "ready"
                return CounterUpdate(self.repetitions, self.start_phase, incomplete=True)
            return CounterUpdate(self.repetitions, self.start_phase)

        if self._state == "ready" and angle < self.extended_threshold - 12:
            self._state = "moving"

        if angle <= self.contracted_threshold:
            self._state = "contracted"
            return CounterUpdate(self.repetitions, self.contracted_phase)

        if self._state == "contracted":
            return CounterUpdate(self.repetitions, "returning")
        return CounterUpdate(self.repetitions, "moving")