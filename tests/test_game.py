import pytest

from rps_gesture.game import Move, judge_round, normalize_move


@pytest.mark.parametrize(
    ("player", "computer", "expected"),
    [
        (Move.ROCK, Move.SCISSORS, "You win"),
        (Move.SCISSORS, Move.PAPER, "You win"),
        (Move.PAPER, Move.ROCK, "You win"),
        (Move.ROCK, Move.PAPER, "Computer wins"),
        (Move.SCISSORS, Move.ROCK, "Computer wins"),
        (Move.PAPER, Move.SCISSORS, "Computer wins"),
        (Move.ROCK, Move.ROCK, "Draw"),
    ],
)
def test_judge_round_covers_all_outcomes(player, computer, expected):
    assert judge_round(player, computer).english == expected


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("rock", Move.ROCK),
        ("Rock", Move.ROCK),
        ("石头", Move.ROCK),
        ("scissors", Move.SCISSORS),
        ("剪刀", Move.SCISSORS),
        ("paper", Move.PAPER),
        ("布", Move.PAPER),
    ],
)
def test_normalize_move_accepts_english_and_chinese(raw, expected):
    assert normalize_move(raw) is expected


def test_normalize_move_rejects_unknown_value():
    with pytest.raises(ValueError, match="Unsupported move"):
        normalize_move("lizard")
