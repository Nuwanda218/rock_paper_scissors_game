from types import SimpleNamespace

from rps_gesture.game import Move
from rps_gesture.gesture import classify_fingers, classify_gesture


def test_classify_fingers_detects_rock_when_no_finger_is_extended():
    assert classify_fingers([False, False, False, False, False]) is Move.ROCK


def test_classify_fingers_detects_scissors_from_index_and_middle():
    assert classify_fingers([False, True, True, False, False]) is Move.SCISSORS


def test_classify_fingers_detects_paper_when_four_fingers_are_extended():
    assert classify_fingers([False, True, True, True, True]) is Move.PAPER


def test_classify_fingers_returns_none_for_ambiguous_shape():
    assert classify_fingers([False, True, False, False, False]) is None


def test_classify_gesture_reads_mediapipe_landmark_y_positions():
    landmarks = [SimpleNamespace(x=0.5, y=0.5) for _ in range(21)]
    landmarks[4].x = 0.4
    landmarks[3].x = 0.5
    for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
        landmarks[tip].y = 0.2
        landmarks[pip].y = 0.5

    hand = SimpleNamespace(landmark=landmarks)

    assert classify_gesture(hand) is Move.PAPER
