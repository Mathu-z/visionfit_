# VisionFit

VisionFit is a local, webcam-based fitness coaching application. It supports **bicep curls** and **squats**. MediaPipe Pose runs in the Python process and the browser dashboard receives the live camera feed, pose overlay, repetition count, and rule-based cues from the local FastAPI service.

## Phase 1 architecture

`Webcam -> OpenCV -> MediaPipe Pose -> confidence-gated landmarks -> smoothed joint angle -> exercise state machine -> heuristic form feedback -> FastAPI/WebSocket -> React dashboard`

The camera and inference loop stay local. One backend camera worker is shared by browser clients. Frames are streamed to the local browser and are not uploaded or stored. Completed workout summaries are stored in that browser's local storage; no account or PostgreSQL database is used.

## Requirements and installation

- Python 3.10-3.12 (the pinned MediaPipe wheel supports these versions)
- A webcam and a reasonably lit space
- Node.js 20 or newer and npm
- Windows, macOS, or Linux with a camera attached to the backend host

From the project root, create and activate a virtual environment:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
npm --prefix frontend install
```

On macOS/Linux, activate with `source .venv/bin/activate` instead. If `py -3.12` is unavailable, use an installed Python 3.10-3.12 interpreter to create the environment.

## Run the web application

In one PowerShell terminal, start the Python API:

```powershell
.venv\Scripts\Activate.ps1
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In another terminal, start the React development server:

```powershell
cd frontend
npm run dev
```

Open the Vite URL printed in the terminal, normally `http://localhost:5173`. The frontend proxies API and WebSocket traffic to the local backend. To select another camera, set `$env:VISIONFIT_CAMERA_INDEX = "1"` before starting Uvicorn.

## Run the desktop prototype

```powershell
python run_visionfit.py
```

Choose another camera device if needed:

```powershell
python run_visionfit.py --camera 1
```

The desktop app starts in ready mode. Press `1` for bicep curls or `2` for squats, `S` to start, `P` to pause/resume, `F` to finish and show the session summary, and `Q` or `Esc` to close. Exercise selection is available before or after a finished set. Camera permission and desktop-display access are required.

## Exercise setup and testing

Run the camera app and stand far enough back for all required landmarks to remain visible. Keep the whole body in frame. For curls, face the camera and keep one arm unobstructed. For squats, turn sideways to the camera so hip, knee, ankle, and torso angles are visible. Use a controlled full range of motion; the initial thresholds are deliberately conservative heuristics.

Run the camera-independent tests with:

```powershell
python -m pytest -q
```

The tests verify known joint angles and that full cycles count once while shallow, invalid, or incorrectly initialized movements do not count. They do not replace testing on a real camera and do not establish medical validity.

## What the prototype measures

- **Bicep curl:** one visible shoulder-elbow-wrist chain, elbow angle, an extended-to-contracted-to-extended cycle, torso lean, and relative elbow drift.
- **Squat:** one visible shoulder-hip-knee-ankle chain, knee angle, a standing-to-depth-to-standing cycle, torso lean, and a shallow-return cue.
- Required landmarks must have at least 0.60 visibility. When tracking is insufficient, the rep state does not advance and the UI reports `Tracking Lost`.

All thresholds and form rules are configurable in `ai_engine/exercise_detector.py` and `ai_engine/form_analyzer.py`. They are simple image-plane heuristics, not medically validated guidance. Camera angle, clothing, lighting, body proportions, and occlusion can affect results. The torso lean estimate is two-dimensional, and the prototype does not identify arbitrary exercises or provide a clinical assessment.

## Next step

After verifying camera and rep behavior, Phase 2 can expose the local vision process through a lightweight FastAPI stream/status interface and build the React dashboard around it. Persisted user profiles, sessions, and analytics belong to later phases.