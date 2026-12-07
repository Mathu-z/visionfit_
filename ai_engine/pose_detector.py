"""MediaPipe Pose adapter that returns normalized landmarks and an overlay."""

import cv2
import mediapipe as mp

from ai_engine.models import Landmark, PoseFrame


class PoseDetector:
    def __init__(self, detection_confidence: float = 0.60, tracking_confidence: float = 0.60) -> None:
        self._pose_module = mp.solutions.pose
        self._drawing = mp.solutions.drawing_utils
        self._pose = self._pose_module.Pose(
            static_image_mode=False,
            model_complexity=0,
            smooth_landmarks=True,
            enable_segmentation=False,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )

    def process(self, frame):
        image_height, image_width = frame.shape[:2]
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb_frame.flags.writeable = False
        results = self._pose.process(rgb_frame)
        rgb_frame.flags.writeable = True
        if not results.pose_landmarks:
            return frame, PoseFrame({}, image_width, image_height)

        self._drawing.draw_landmarks(
            frame,
            results.pose_landmarks,
            self._pose_module.POSE_CONNECTIONS,
        )
        names = self._pose_module.PoseLandmark
        landmarks = {
            landmark.name.lower(): Landmark(point.x, point.y, point.visibility)
            for landmark, point in zip(names, results.pose_landmarks.landmark)
        }
        return frame, PoseFrame(landmarks, image_width, image_height)

    def close(self) -> None:
        self._pose.close()