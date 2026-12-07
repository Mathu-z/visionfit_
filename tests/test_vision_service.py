import threading

import backend.vision_service as vision_service_module
from backend.vision_service import VisionService


class FakeCamera:
    def read(self):
        return False, None

    def release(self):
        pass


class FakePoseDetector:
    def close(self):
        pass


def test_concurrent_start_is_rejected_while_camera_is_opening(monkeypatch):
    service = VisionService()
    camera_opening = threading.Event()
    allow_camera_open = threading.Event()
    first_result = {}

    def open_camera(_camera_index):
        camera_opening.set()
        assert allow_camera_open.wait(timeout=2)
        return FakeCamera()

    monkeypatch.setattr(vision_service_module, "open_camera", open_camera)
    monkeypatch.setattr(vision_service_module, "PoseDetector", FakePoseDetector)

    starter = threading.Thread(
        target=lambda: first_result.update(service.start("bicep_curl"))
    )
    starter.start()
    assert camera_opening.wait(timeout=2)

    second_result = service.start("squat")
    allow_camera_open.set()
    starter.join(timeout=2)

    assert first_result["ok"]
    assert not second_result["ok"]
    assert "already in progress" in second_result["message"]

    worker = service._worker
    if worker is not None:
        worker.join(timeout=2)
    service.shutdown()