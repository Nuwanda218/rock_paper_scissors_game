from rps_gesture.app import GameState, build_result_labels, build_score_labels
from rps_gesture.game import Move, ScoreBoard


def test_build_result_labels_use_original_chinese_phrasing():
    state = GameState(
        player_move=Move.ROCK,
        computer_move=Move.SCISSORS,
        result_zh="你赢了！",
    )

    assert build_result_labels(state, "zh") == [
        "你出的是：石头",
        "电脑出的是：剪刀",
        "结果：你赢了！",
    ]


def test_build_result_labels_use_original_english_phrasing():
    state = GameState(
        player_move=Move.PAPER,
        computer_move=Move.ROCK,
        result_en="You Win!",
    )

    assert build_result_labels(state, "en") == [
        "You: Paper",
        "Computer: Rock",
        "Result: You Win!",
    ]


def test_build_score_labels_are_separate_status_text():
    score = ScoreBoard(player=2, computer=1, draws=1, rounds=4)

    assert build_score_labels(score, "zh") == [
        "比分：你 2 : 1 电脑",
        "平局：1  回合：4",
    ]
