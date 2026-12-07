"""Run the local VisionFit Phase 1 webcam prototype."""

import argparse
import time

import cv2

from ai_engine.camera import open_camera
from ai_engine.exercise_detector import ExerciseDetector
from ai_engine.pose_detector import PoseDetector
from ai_engine.models import PoseFrame


EXERCISE_LABELS = {"bicep_curl": "BICEP CURL", "squat": "SQUAT"}


def draw_panel(frame, detector, result, state, elapsed):
    height, width = frame.shape[:2]
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (width, 116), (14, 18, 17), -1)
    cv2.rectangle(overlay, (0, height - 64), (width, height), (14, 18, 17), -1)
    cv2.addWeighted(overlay, 0.82, frame, 0.18, 0, frame)

    green = (104, 230, 89)
    white = (240, 244, 241)
    muted = (174, 185, 178)
    status_color = (70, 210, 90) if result.status == "Good Form" else (60, 190, 245)
    if result.status == "Tracking Lost":
        status_color = (70, 110, 250)

    cv2.putText(frame, "VISIONFIT", (24, 38), cv2.FONT_HERSHEY_DUPLEX, 0.8, green, 2)
    cv2.putText(frame, EXERCISE_LABELS[detector.exercise], (24, 79), cv2.FONT_HERSHEY_SIMPLEX, 0.7, white, 2)
    cv2.putText(frame, f"REPS  {result.repetitions:02d}", (width - 220, 48), cv2.FONT_HERSHEY_DUPLEX, 0.9, white, 2)
    cv2.putText(frame, result.status.upper(), (width - 220, 83), cv2.FONT_HERSHEY_SIMPLEX, 0.55, status_color, 2)

    if state == "paused":
        feedback = "PAUSED  |  Press P to resume"
    elif state == "ready":
        feedback = "Press S to start your set"
    elif state == "finished":
        feedback = f"SESSION COMPLETE  |  {result.repetitions} reps  |  {elapsed:.0f}s  |  Press Q to close"
    else:
        feedback = result.feedback
    cv2.putText(frame, feedback[:90], (24, height - 27), cv2.FONT_HERSHEY_SIMPLEX, 0.56, green if not result.feedback.startswith("Step") else muted, 1)
    return frame


def run(camera_index: int) -> None:
    try:
        camera = open_camera(camera_index)
    except RuntimeError as error:
        raise SystemExit(str(error)) from error

    pose_detector = PoseDetector()
    detector = ExerciseDetector()
    state = "ready"
    started_at = 0.0
    finished_at = 0.0
    last_result = detector.analyze(PoseFrame({}))
    window_name = "VisionFit | Local Workout"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

    try:
        while True:
            success, frame = camera.read()
            if not success:
                raise RuntimeError("Camera stopped returning frames. Check the camera connection and try again.")
            frame = cv2.flip(frame, 1)

            if state != "paused" and state != "finished":
                frame, pose = pose_detector.process(frame)
                if state == "active":
                    last_result = detector.analyze(pose)

            elapsed = (time.monotonic() - started_at) if state == "active" else max(0.0, finished_at - started_at)
            frame = draw_panel(frame, detector, last_result, state, elapsed)
            cv2.imshow(window_name, frame)
            key = cv2.waitKey(1) & 0xFF

            if key in (ord("q"), 27):
                break
            if key == ord("s") and state == "ready":
                state = "active"
                started_at = time.monotonic()
            elif key == ord("p") and state in ("active", "paused"):
                if state == "active":
                    finished_at = time.monotonic()
                    state = "paused"
                else:
                    started_at += time.monotonic() - finished_at
                    state = "active"
            elif key == ord("f") and state in ("active", "paused"):
                if state == "paused":
                    started_at += time.monotonic() - finished_at
                finished_at = time.monotonic()
                state = "finished"
                elapsed = finished_at - started_at
                print("\nVisionFit session summary")
                print(f"Exercise: {EXERCISE_LABELS[detector.exercise]}")
                print(f"Completed repetitions: {last_result.repetitions}")
                print(f"Duration: {elapsed:.0f} seconds")
            elif key in (ord("1"), ord("2")) and state in ("ready", "finished"):
                detector = ExerciseDetector("bicep_curl" if key == ord("1") else "squat")
                last_result = detector.analyze(PoseFrame({}))
                state = "ready"

    finally:
        camera.release()
        pose_detector.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="VisionFit local exercise coaching prototype")
    parser.add_argument("--camera", type=int, default=0, help="Camera device index (default: 0)")
    run(parser.parse_args().camera)