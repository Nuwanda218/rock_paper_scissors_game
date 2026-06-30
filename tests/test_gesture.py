from types import SimpleNamespace

import pytest

from rps_gesture.game import Move
from rps_gesture.gesture import GestureBuffer, _joint_angle, analyze_gesture, classify_fingers, classify_gesture


def test_classify_fingers_detects_rock_when_no_finger_is_extended():
    assert classify_fingers([False, False, False, False, False]) is Move.ROCK


def test_classify_fingers_detects_scissors_from_index_and_middle():
    assert classify_fingers([False, True, True, False, False]) is Move.SCISSORS


def test_classify_fingers_detects_paper_when_four_fingers_are_extended():
    assert classify_fingers([False, True, True, True, True]) is Move.PAPER


def test_classify_fingers_returns_none_for_ambiguous_shape():
    assert classify_fingers([False, True, False, False, False]) is None


def landmark(x, y, z=0.0):
    return SimpleNamespace(x=x, y=y, z=z)


def rotate_point(point, degrees):
    import math

    radians = math.radians(degrees)
    cos_value = math.cos(radians)
    sin_value = math.sin(radians)
    return landmark(
        point.x * cos_value - point.y * sin_value,
        point.x * sin_value + point.y * cos_value,
        point.z,
    )


def rotate_hand(hand, degrees):
    return SimpleNamespace(landmark=[rotate_point(point, degrees) for point in hand.landmark])


def make_hand(*, index, middle, ring, pinky, thumb_side=1, ambiguous_index=False):
    points = [landmark(0.0, 0.0) for _ in range(21)]
    points[0] = landmark(0.0, 0.3)
    points[1] = landmark(0.18 * thumb_side, 0.05)
    points[2] = landmark(0.45 * thumb_side, -0.05)
    points[3] = landmark(0.72 * thumb_side, -0.08)
    points[4] = landmark(0.95 * thumb_side, -0.1)

    def put_finger(mcp, pip, dip, tip, base_x, extended, ambiguous=False):
        points[mcp] = landmark(base_x, 0.0)
        points[pip] = landmark(base_x, -0.7)
        if ambiguous:
            points[dip] = landmark(base_x + 0.25, -1.0)
            points[tip] = landmark(base_x + 0.55, -1.05)
        elif extended:
            points[dip] = landmark(base_x, -1.35)
            points[tip] = landmark(base_x, -2.0)
        else:
            points[dip] = landmark(base_x + 0.35, -0.55)
            points[tip] = landmark(base_x + 0.7, -0.7)

    put_finger(5, 6, 7, 8, -0.45, index, ambiguous_index)
    put_finger(9, 10, 11, 12, -0.15, middle)
    put_finger(13, 14, 15, 16, 0.15, ring)
    put_finger(17, 18, 19, 20, 0.45, pinky)
    return SimpleNamespace(landmark=points)


def test_joint_angle_measures_straight_and_bent_fingers():
    assert _joint_angle(landmark(0, 0), landmark(0, -1), landmark(0, -2)) == pytest.approx(180.0)
    assert _joint_angle(landmark(0, 0), landmark(0, -1), landmark(1, -1)) == pytest.approx(90.0)


def test_classify_gesture_uses_angles_when_hand_is_rotated():
    paper = make_hand(index=True, middle=True, ring=True, pinky=True)

    assert classify_gesture(rotate_hand(paper, 90)) is Move.PAPER


def test_classify_gesture_detects_scissors_with_left_or_right_thumb():
    right_thumb = make_hand(index=True, middle=True, ring=False, pinky=False, thumb_side=1)
    left_thumb = make_hand(index=True, middle=True, ring=False, pinky=False, thumb_side=-1)

    assert classify_gesture(right_thumb) is Move.SCISSORS
    assert classify_gesture(left_thumb) is Move.SCISSORS


def test_analyze_gesture_does_not_guess_uncertain_shape():
    unclear = make_hand(index=True, middle=True, ring=False, pinky=False, ambiguous_index=True)

    result = analyze_gesture(unclear)

    assert result.move is None
    assert result.confidence < 0.5


def test_gesture_buffer_requires_stable_majority():
    buffer = GestureBuffer(size=5, min_count=3)

    assert buffer.update(Move.ROCK) is None
    assert buffer.update(Move.PAPER) is None
    assert buffer.update(Move.ROCK) is None
    assert buffer.update(Move.ROCK) is Move.ROCK


def test_gesture_buffer_does_not_reuse_move_when_latest_frame_has_no_hand():
    buffer = GestureBuffer(size=5, min_count=3)

    buffer.update(Move.ROCK)
    buffer.update(Move.ROCK)
    assert buffer.update(Move.ROCK) is Move.ROCK

    assert buffer.update(None) is None
