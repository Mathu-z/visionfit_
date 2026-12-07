"""Own the persistent camera worker and expose thread-safe workout state."""

from __future__ import annotations

import threading
import time
from typing import Any
from datetime import datetime, timezone
from uuid import uuid4

import cv2

from ai_engine.camera import open_camera
from ai_engine.exercise_detector import ExerciseDetector
from ai_engine.models import AnalysisResult, PoseFrame
from ai_engine.pose_detector import PoseDetector


EXERCISE_NAMES = {"bicep_curl": "Bicep Curl", "squat": "Squat"}


class VisionService:
    def __init__(self, camera_index: int = 0) -> None:
        self.camera_index = camera_index
        self._lock = threading.RLock()
        self._frame_changed = threading.Condition(self._lock)
        self._state = "idle"
        self._exercise = "bicep_curl"
        self._result: AnalysisResult | None = None
        self._error_message = ""
        self._camera_ready = False
        self._latest_jpeg: bytes | None = None
        self._camera: cv2.VideoCapture | None = None
        self._pose_detector: PoseDetector | None = None
        self._exercise_detector: ExerciseDetector | None = None
        self._worker: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._started_at = 0.0
        self._paused_at = 0.0
        self._paused_total = 0.0
        self._final_duration = 0.0
        self._session_id: str | None = None
        self._completed_session: dict[str, Any] | None = None

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            result = self._result
            if result is None:
                form_status = "Ready"
                feedback = "Choose an exercise and start when you are ready."
                tracking_status = "not_started"
                repetitions = 0
                phase = "waiting"
            else:
                form_status = result.status
                feedback = result.feedback
                tracking_status = "tracking_lost" if result.status == "Tracking Lost" else "tracking"
                repetitions = result.repetitions
                phase = result.phase

            return {
                "session_state": self._state,
                "exercise": self._exercise,
                "exercise_name": EXERCISE_NAMES[self._exercise],
                "repetitions": repetitions,
                "tracking_status": tracking_status,
                "form_status": form_status,
                "feedback": feedback,
                "phase": phase,
                "duration_seconds": round(self._elapsed_locked(), 1),
                "camera_ready": self._camera_ready,
                "error": self._error_message,
                "completed_session": self._completed_session,
            }

    def latest_jpeg(self) -> bytes | None:
        with self._lock:
            return self._latest_jpeg

    def command(self, command: dict[str, Any]) -> dict[str, Any]:
        action = command.get("action")
        if action == "start":
            return self.start(command.get("exercise"))
        if action == "pause":
            return self.pause()
        if action == "resume":
            return self.resume()
        if action == "stop":
            return self.stop()
        if action == "select_exercise":
            return self.select_exercise(command.get("exercise"))
        return {"ok": False, "message": "Unknown workout command."}

    def start(self, exercise: str | None = None) -> dict[str, Any]:
        with self._lock:
            if self._state in ("starting", "active", "paused", "stopping"):
                return {"ok": False, "message": "A workout is already in progress."}
            if self._worker is not None and self._worker.is_alive():
                return {"ok": False, "message": "The camera worker is still shutting down."}
            selected_exercise = exercise or self._exercise
            if selected_exercise not in EXERCISE_NAMES:
                return {"ok": False, "message": "Choose bicep_curl or squat."}
            self._state = "starting"

        camera: cv2.VideoCapture | None = None
        pose_detector: PoseDetector | None = None
        try:
            camera = open_camera(self.camera_index)
            pose_detector = PoseDetector()
            exercise_detector = ExerciseDetector(selected_exercise)
        except Exception as error:
            if camera is not None:
                camera.release()
            if pose_detector is not None:
                pose_detector.close()
            with self._lock:
                self._state = "error"
                self._camera_ready = False
                self._error_message = str(error)
            return {"ok": False, "message": str(error)}

        with self._lock:
            self._exercise = selected_exercise
            self._result = exercise_detector.analyze(PoseFrame({}))
            self._error_message = ""
            self._camera_ready = True
            self._latest_jpeg = None
            self._camera = camera
            self._pose_detector = pose_detector
            self._exercise_detector = exercise_detector
            self._started_at = time.monotonic()
            self._paused_at = 0.0
            self._paused_total = 0.0
            self._final_duration = 0.0
            self._session_id = uuid4().hex
            self._completed_session = None
            self._state = "active"
            self._stop_event = threading.Event()
            self._worker = threading.Thread(
                target=self._run_camera,
                args=(camera, pose_detector, exercise_detector, self._stop_event),
                name="visionfit-camera",
                daemon=True,
            )
            self._worker.start()
            return {"ok": True, "message": "Workout started."}

    def pause(self) -> dict[str, Any]:
        with self._lock:
            if self._state != "active":
                return {"ok": False, "message": "There is no active workout to pause."}
            self._paused_at = time.monotonic()
            self._state = "paused"
            return {"ok": True, "message": "Workout paused."}

    def resume(self) -> dict[str, Any]:
        with self._lock:
            if self._state != "paused":
                return {"ok": False, "message": "There is no paused workout to resume."}
            self._paused_total += time.monotonic() - self._paused_at
            self._paused_at = 0.0
            self._state = "active"
            return {"ok": True, "message": "Workout resumed."}

    def stop(self) -> dict[str, Any]:
        with self._lock:
            if self._state not in ("active", "paused", "error", "stopping"):
                return {"ok": False, "message": "There is no workout to stop."}
            self._final_duration = self._elapsed_locked()
            self._stop_event.set()
            worker = self._worker
            if self._state != "error":
                self._state = "stopping"

        if worker is not None and worker is not threading.current_thread():
            worker.join(timeout=5)

        with self._lock:
            if worker is None or not worker.is_alive():
                if self._state != "error":
                    self._state = "stopped"
                self._camera_ready = False
                self._latest_jpeg = None
                self._complete_session_locked()
            return {"ok": True, "message": "Workout stopped."}

    def select_exercise(self, exercise: str | None) -> dict[str, Any]:
        if exercise not in EXERCISE_NAMES:
            return {"ok": False, "message": "Choose bicep_curl or squat."}
        with self._lock:
            if self._state not in ("idle", "stopped", "error"):
                return {"ok": False, "message": "Finish the current workout before changing exercises."}
            self._exercise = exercise
            self._result = None
            self._error_message = ""
            self._final_duration = 0.0
            self._state = "idle"
            return {"ok": True, "message": f"Selected {EXERCISE_NAMES[exercise]}."}

    def shutdown(self) -> None:
        self.stop()

    def _elapsed_locked(self) -> float:
        if self._state in ("idle", "stopped", "error"):
            return self._final_duration
        now = self._paused_at if self._state == "paused" else time.monotonic()
        if self._started_at == 0:
            return self._final_duration
        return max(0.0, now - self._started_at - self._paused_total)

    def _run_camera(
        self,
        camera: cv2.VideoCapture,
        pose_detector: PoseDetector,
        exercise_detector: ExerciseDetector,
        stop_event: threading.Event,
    ) -> None:
        try:
            while not stop_event.is_set():
                success, frame = camera.read()
                if not success:
                    raise RuntimeError("The camera stopped returning frames. Check its connection and permissions.")

                frame = cv2.flip(frame, 1)
                annotated_frame, pose = pose_detector.process(frame)
                with self._lock:
                    active = self._state == "active"
                if active:
                    result = exercise_detector.analyze(pose)
                    with self._lock:
                        if self._state == "active":
                            self._result = result

                encoded, buffer = cv2.imencode(
                    ".jpg",
                    annotated_frame,
                    [cv2.IMWRITE_JPEG_QUALITY, 82],
                )
                if encoded:
                    with self._frame_changed:
                        self._latest_jpeg = buffer.tobytes()
                        self._frame_changed.notify_all()
        except Exception as error:
            with self._lock:
                if not stop_event.is_set():
                    self._error_message = f"Vision processing failed: {error}"
                    self._final_duration = self._elapsed_locked()
                    self._state = "error"
        finally:
            camera.release()
            pose_detector.close()
            with self._lock:
                if self._camera is camera:
                    self._camera = None
                    self._pose_detector = None
                    self._exercise_detector = None
                self._camera_ready = False
                self._latest_jpeg = None
                if self._state == "stopping":
                    self._state = "stopped"
                    self._complete_session_locked()
                self._frame_changed.notify_all()

    def _complete_session_locked(self) -> None:
        if self._session_id is None:
            return
        result = self._result
        self._completed_session = {
            "id": self._session_id,
            "exercise": self._exercise,
            "exercise_name": EXERCISE_NAMES[self._exercise],
            "repetitions": result.repetitions if result is not None else 0,
            "duration_seconds": round(self._final_duration, 1),
            "completed_at": datetime.now(timezone.utc).isoformat(),
        }
        self._session_id = None