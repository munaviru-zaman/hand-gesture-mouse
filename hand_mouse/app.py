"""Webcam loop: camera -> MediaPipe Hand Landmarker -> gesture controller -> mouse."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from .controller import GestureController
from .gestures import INDEX_TIP, THUMB_TIP
from .model import DEFAULT_MODEL_PATH, ensure_model

WINDOW = "Hand Gesture Mouse (q / Esc to quit, p to pause)"


def parse_args(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Control the mouse with hand gestures from your webcam.")
    p.add_argument("--camera", type=int, default=0, help="webcam index (default 0)")
    p.add_argument("--smoothing", type=float, default=0.25,
                   help="0..1, lower = smoother but slower pointer (default 0.25)")
    p.add_argument("--margin", type=float, default=0.15,
                   help="share of the camera frame ignored on each side (default 0.15)")
    p.add_argument("--model", type=Path, default=DEFAULT_MODEL_PATH, help="path to hand_landmarker.task")
    return p.parse_args(argv)


def draw_overlay(cv2, frame, landmarks, margin: float, pinching: bool, paused: bool) -> None:
    h, w = frame.shape[:2]
    # Active area: moving the fingertip inside this box covers the whole screen.
    cv2.rectangle(frame, (int(margin * w), int(margin * h)),
                  (int((1 - margin) * w), int((1 - margin) * h)), (255, 200, 0), 1)
    if landmarks:
        for x, y in landmarks:
            cv2.circle(frame, (int(x * w), int(y * h)), 3, (200, 200, 200), -1)
        color = (0, 0, 255) if pinching else (0, 255, 0)
        for idx in (INDEX_TIP, THUMB_TIP):
            x, y = landmarks[idx]
            cv2.circle(frame, (int(x * w), int(y * h)), 8, color, 2)
    status = "PAUSED (p to resume)" if paused else ("CLICK" if pinching else "TRACKING" if landmarks else "NO HAND")
    cv2.putText(frame, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)


def main(argv=None) -> int:
    args = parse_args(argv)

    # Heavy / display-dependent imports live here so the pure modules stay testable.
    import cv2
    import mediapipe as mp
    import pyautogui
    from mediapipe.tasks.python import BaseOptions, vision

    pyautogui.FAILSAFE = True  # slam the pointer into a screen corner to abort
    pyautogui.PAUSE = 0

    controller = GestureController(pyautogui.size(), margin=args.margin, smoothing=args.smoothing)

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        print(f"Could not open webcam {args.camera}. Try --camera 1.", file=sys.stderr)
        return 1

    options = vision.HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(ensure_model(args.model))),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=1,
        min_hand_detection_confidence=0.6,
        min_tracking_confidence=0.5,
    )

    paused = False
    start = time.monotonic()
    last_ts = -1
    try:
        with vision.HandLandmarker.create_from_options(options) as landmarker:
            while True:
                ok, frame = cap.read()
                if not ok:
                    print("Webcam stopped sending frames.", file=sys.stderr)
                    break
                frame = cv2.flip(frame, 1)  # mirror, so moving right moves the pointer right

                # VIDEO mode needs strictly increasing timestamps.
                ts = max(int((time.monotonic() - start) * 1000), last_ts + 1)
                last_ts = ts
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = landmarker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ts)

                landmarks = [(p.x, p.y) for p in result.hand_landmarks[0]] if result.hand_landmarks else None
                action = controller.process(None if paused else landmarks)

                if action.move_to:
                    pyautogui.moveTo(*action.move_to)
                if action.click:
                    pyautogui.click(button=action.click)

                draw_overlay(cv2, frame, landmarks, args.margin, action.pinching, paused)
                cv2.imshow(WINDOW, frame)
                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), 27):
                    break
                if key == ord("p"):
                    paused = not paused
    except pyautogui.FailSafeException:
        print("Stopped: pointer moved into a screen corner (failsafe).", file=sys.stderr)
    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        cv2.destroyAllWindows()
    return 0
