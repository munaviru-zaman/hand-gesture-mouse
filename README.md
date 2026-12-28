# Hand Gesture Mouse

Control your computer's mouse pointer with your hand, using only a webcam.
Python, OpenCV and Google's **MediaPipe Hand Landmarker** track 21 points on
your hand in real time; your index fingertip becomes the pointer and pinches
become clicks.

## Gestures

| Gesture | Action |
|---|---|
| Move your **index finger** | Move the pointer |
| Pinch **thumb + index finger** | Left click (the pointer freezes while you pinch, so the click lands where you aimed) |
| Pinch **thumb + middle finger** | Right click |
| Press **p** in the preview window | Pause / resume control |
| Press **q** or **Esc** | Quit |
| Slam the pointer into a **screen corner** | Emergency stop (PyAutoGUI failsafe) |

## How it works

1. OpenCV reads webcam frames and mirrors them, so moving right moves the pointer right.
2. MediaPipe's Tasks API (`HandLandmarker`, video mode) returns 21 hand landmarks per frame.
3. The index fingertip is mapped from an inner "active area" of the camera frame
   (the blue box in the preview) to the full screen, so you can reach the
   screen edges without your hand leaving the camera view.
4. **Smoothing:** an exponential moving average plus a small dead zone stops the
   pointer from shaking with hand tremor while still feeling responsive.
5. **Click detection:** the thumb-to-fingertip distance is divided by the hand's
   size (wrist to middle knuckle), so pinches work at any distance from the
   camera. Hysteresis and a two-frame confirmation stop one shaky pinch from
   firing several clicks.
6. PyAutoGUI moves the real pointer and sends the clicks.

```
hand_mouse/
  app.py         webcam loop, MediaPipe, preview window, PyAutoGUI
  controller.py  turns one frame's landmarks into a move / click action
  gestures.py    pinch detection with hysteresis
  smoothing.py   pointer smoothing
  geometry.py    camera-to-screen mapping
  model.py       downloads the hand landmark model on first run
tests/           unit tests for all gesture logic (no webcam needed)
```

## Requirements

- Python 3.9 or newer
- A webcam
- Windows, macOS or Linux with a desktop session. On macOS, allow your terminal
  camera access and Accessibility access (System Settings > Privacy & Security)
  so it can move the mouse.

## Setup

```bash
git clone https://github.com/munaviru-zaman/hand-gesture-mouse.git
cd hand-gesture-mouse
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python -m hand_mouse
```

On the first run it downloads MediaPipe's hand landmark model (about 7.5 MB)
into `models/`. Hold one hand up in front of the camera, about an arm's length away.

Options:

```bash
python -m hand_mouse --camera 1        # use a different webcam
python -m hand_mouse --smoothing 0.15  # smoother (slower) pointer; 1.0 = no smoothing
python -m hand_mouse --margin 0.2      # smaller active area = less hand movement needed
```

## Tests

The gesture logic is plain Python, separate from the camera and mouse code, so it
can be tested without a webcam:

```bash
pip install -r requirements-dev.txt
pytest
```

GitHub Actions runs these tests on every push.

## Notes

- This version was rebuilt from scratch with AI assistance (Claude Code), based
  on an earlier version I built on my own machine.
- The unit tests and a MediaPipe detection check on a sample hand photo were run
  in a cloud environment. The live webcam and mouse control need a real
  computer with a webcam and screen to try.

## License

MIT
