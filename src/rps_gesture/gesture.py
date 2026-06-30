from __future__ import annotations

from collections.abc import Sequence

from rps_gesture.game import Move

FINGER_TIPS = (8, 12, 16, 20)
FINGER_PIPS = (6, 10, 14, 18)


def classify_fingers(extended: Sequence[bool]) -> Move | None:
    """Classify a hand shape from thumb/index/middle/ring/pinky extension states."""
    if len(extended) != 5:
        raise ValueError("extended must contain five finger states")

    thumb, index, middle, ring, pinky = [bool(value) for value in extended]
    total = sum([thumb, index, middle, ring, pinky])

    if total == 0:
        return Move.ROCK

    if index and middle and not ring and not pinky:
        return Move.SCISSORS

    if total >= 4:
        return Move.PAPER

    return None


def classify_gesture(hand_landmarks) -> Move | None:
    """Classify a MediaPipe hand landmark object as rock, scissors, paper, or unknown."""
    landmarks = hand_landmarks.landmark
    fingers = []

    thumb_extended = landmarks[4].x < landmarks[3].x
    fingers.append(thumb_extended)

    for tip, pip in zip(FINGER_TIPS, FINGER_PIPS):
        fingers.append(landmarks[tip].y < landmarks[pip].y)

    return classify_fingers(fingers)
