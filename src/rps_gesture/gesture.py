from __future__ import annotations

import math
from collections import Counter, deque
from collections.abc import Sequence
from dataclasses import dataclass

from rps_gesture.game import Move

EXTENDED_ANGLE = 155.0
CURLED_ANGLE = 120.0

FINGER_ANGLE_POINTS = {
    "thumb": (1, 2, 4),
    "index": (5, 6, 8),
    "middle": (9, 10, 12),
    "ring": (13, 14, 16),
    "pinky": (17, 18, 20),
}
MAIN_FINGERS = ("index", "middle", "ring", "pinky")


@dataclass(frozen=True)
class GestureResult:
    """Detailed gesture classification result for debugging and interview explanation."""

    move: Move | None
    confidence: float
    finger_states: dict[str, str]
    angles: dict[str, float]


class GestureBuffer:
    """Smooth single-frame gesture output with a small majority vote window."""

    def __init__(self, *, size: int = 5, min_count: int = 3) -> None:
        if size <= 0:
            raise ValueError("size must be positive")
        if min_count <= 0 or min_count > size:
            raise ValueError("min_count must be between 1 and size")
        self._values: deque[Move | None] = deque(maxlen=size)
        self._min_count = min_count

    def update(self, move: Move | None) -> Move | None:
        self._values.append(move)
        return self.current()

    def clear(self) -> None:
        self._values.clear()

    def current(self) -> Move | None:
        if self._values and self._values[-1] is None:
            return None
        counts = Counter(value for value in self._values if value is not None)
        if not counts:
            return None
        move, count = counts.most_common(1)[0]
        return move if count >= self._min_count else None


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


def _joint_angle(a, b, c) -> float:
    """Return the angle ABC in degrees from MediaPipe-like landmarks."""
    ba = _vector(b, a)
    bc = _vector(b, c)
    ba_len = _length(ba)
    bc_len = _length(bc)
    if ba_len == 0 or bc_len == 0:
        return 0.0

    cosine = _dot(ba, bc) / (ba_len * bc_len)
    cosine = max(-1.0, min(1.0, cosine))
    return math.degrees(math.acos(cosine))


def analyze_gesture(hand_landmarks) -> GestureResult:
    """Classify a MediaPipe hand landmark object with angle-based rules."""
    landmarks = hand_landmarks.landmark
    if len(landmarks) < 21:
        return GestureResult(None, 0.0, {}, {})

    angles = {
        name: _joint_angle(landmarks[a], landmarks[b], landmarks[c])
        for name, (a, b, c) in FINGER_ANGLE_POINTS.items()
    }
    finger_states = {name: _finger_state(angle) for name, angle in angles.items()}
    main_states = {name: finger_states[name] for name in MAIN_FINGERS}

    patterns = {
        Move.ROCK: {
            "index": "curled",
            "middle": "curled",
            "ring": "curled",
            "pinky": "curled",
        },
        Move.SCISSORS: {
            "index": "extended",
            "middle": "extended",
            "ring": "curled",
            "pinky": "curled",
        },
        Move.PAPER: {
            "index": "extended",
            "middle": "extended",
            "ring": "extended",
            "pinky": "extended",
        },
    }

    for move, expected in patterns.items():
        if all(main_states[finger] == state for finger, state in expected.items()):
            confidence = min(_state_confidence(angles[finger], state) for finger, state in expected.items())
            return GestureResult(move, confidence, finger_states, angles)

    return GestureResult(None, _best_partial_confidence(main_states, patterns), finger_states, angles)


def classify_gesture(hand_landmarks) -> Move | None:
    """Classify a MediaPipe hand landmark object as rock, scissors, paper, or unknown."""
    return analyze_gesture(hand_landmarks).move


def _finger_state(angle: float) -> str:
    if angle >= EXTENDED_ANGLE:
        return "extended"
    if angle <= CURLED_ANGLE:
        return "curled"
    return "uncertain"


def _state_confidence(angle: float, state: str) -> float:
    if state == "extended":
        return 0.55 + 0.45 * _clamp((angle - EXTENDED_ANGLE) / (180.0 - EXTENDED_ANGLE))
    if state == "curled":
        return 0.55 + 0.45 * _clamp((CURLED_ANGLE - angle) / CURLED_ANGLE)
    return 0.0


def _best_partial_confidence(main_states: dict[str, str], patterns: dict[Move, dict[str, str]]) -> float:
    best_score = 0.0
    for expected in patterns.values():
        matches = 0.0
        for finger, state in expected.items():
            if main_states[finger] == state:
                matches += 1.0
            elif main_states[finger] == "uncertain":
                matches += 0.25
        best_score = max(best_score, matches / len(expected))
    return min(best_score, 0.49)


def _vector(origin, target) -> tuple[float, float, float]:
    return (
        float(target.x) - float(origin.x),
        float(target.y) - float(origin.y),
        float(getattr(target, "z", 0.0)) - float(getattr(origin, "z", 0.0)),
    )


def _dot(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _length(vector: tuple[float, float, float]) -> float:
    return math.sqrt(_dot(vector, vector))


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))
