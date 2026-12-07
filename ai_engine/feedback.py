"""Human-readable feedback and tracking status selection."""


def build_feedback(status: str, message: str = "") -> tuple[str, str]:
    if status == "tracking_lost":
        return "Tracking Lost", "Step into view and hold still."
    if message:
        return "Needs Correction", message
    return "Good Form", "Good movement. Keep it controlled."