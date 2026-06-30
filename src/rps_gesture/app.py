from __future__ import annotations

import argparse
import random
import time
from dataclasses import dataclass, field

from rps_gesture.game import Move, ScoreBoard, judge_round, record_score
from rps_gesture.gesture import classify_gesture
from rps_gesture.rendering import draw_text


PROMPTS = {
    "en": ["Rock!", "Scissors!", "Paper!", "Shoot!"],
    "zh": ["石头！", "剪刀！", "布！", "出拳！"],
}

IDLE_PROMPT = {
    "en": "SPACE: next round   R: reset score   Q/Esc: quit",
    "zh": "空格：开始下一轮   R：重置比分   Q/Esc：退出",
}

READY_MESSAGE = {
    "en": "Put your hand in the center before the countdown ends",
    "zh": "请把手放到画面中央，倒计时结束时出拳",
}

RESET_MESSAGE = {
    "en": "Score reset. Press SPACE to start",
    "zh": "比分已重置，按空格开始",
}


@dataclass
class GameState:
    stage: int = 0
    last_stage_time: float = 0.0
    running: bool = False
    player_move: Move | None = None
    computer_move: Move | None = None
    result_en: str = ""
    result_zh: str = ""
    message_en: str = "Press SPACE to start"
    message_zh: str = "按空格开始"
    score: ScoreBoard = field(default_factory=ScoreBoard)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Play rock-paper-scissors with hand gestures.")
    parser.add_argument("--lang", choices=("en", "zh"), default="zh", help="display language")
    parser.add_argument("--camera", type=int, default=0, help="OpenCV camera index")
    parser.add_argument("--font-path", default=None, help="optional Chinese font file path")
    parser.add_argument("--width", type=int, default=960, help="camera frame width")
    parser.add_argument("--height", type=int, default=720, help="camera frame height")
    return parser


def run_game(*, lang: str = "zh", camera: int = 0, font_path: str | None = None, width: int = 960, height: int = 720) -> int:
    try:
        import cv2
        import mediapipe as mp
    except ImportError as exc:
        print(f"Missing runtime dependency: {exc.name}. Install with: pip install -r requirements.txt")
        return 2

    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.5,
    )

    cap = cv2.VideoCapture(camera)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    if not cap.isOpened():
        print(f"Cannot open camera index {camera}. Check camera permission or try --camera 1.")
        hands.close()
        return 1

    state = GameState()

    try:
        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                continue

            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result_mp = hands.process(rgb_frame)

            if result_mp.multi_hand_landmarks:
                for hand_landmarks in result_mp.multi_hand_landmarks:
                    mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            current_time = time.time()
            if state.running and current_time - state.last_stage_time >= 1:
                state.stage += 1
                state.last_stage_time = current_time

                if state.stage == 4:
                    state.stage = 0
                    state.running = False
                    state.player_move = classify_gesture(result_mp.multi_hand_landmarks[0]) if result_mp.multi_hand_landmarks else None
                    state.computer_move = random.choice(list(Move))
                    if state.player_move is None:
                        state.result_en = "No valid gesture"
                        state.result_zh = "未识别到有效手势"
                        state.message_en = "Try again with an open hand shape in the camera"
                        state.message_zh = "请把手放到画面中央，重新出拳"
                    else:
                        round_result = judge_round(state.player_move, state.computer_move)
                        state.score = record_score(state.score, round_result)
                        state.result_en = round_result.english
                        state.result_zh = round_result.chinese
                        state.message_en = "Press SPACE for next round"
                        state.message_zh = "按空格开始下一轮"

            prompt = PROMPTS[lang][state.stage] if state.running else IDLE_PROMPT[lang]
            frame = draw_text(frame, prompt, (40, 50), lang=lang, font_path=font_path, size=36, color=(0, 255, 255))

            score_labels = [
                f"{'比分' if lang == 'zh' else 'Score'}: {state.score.player} : {state.score.computer}",
                f"{'回合' if lang == 'zh' else 'Rounds'}: {state.score.rounds}    {'平局' if lang == 'zh' else 'Draws'}: {state.score.draws}",
                state.message_zh if lang == "zh" else state.message_en,
            ]
            for offset, label in enumerate(score_labels):
                frame = draw_text(frame, label, (40, 100 + offset * 38), lang=lang, font_path=font_path, size=28, color=(255, 255, 255))

            if state.result_en:
                player = state.player_move.chinese if lang == "zh" and state.player_move else state.player_move.value if state.player_move else "Unknown"
                computer = state.computer_move.chinese if lang == "zh" and state.computer_move else state.computer_move.value if state.computer_move else "Unknown"
                result = state.result_zh if lang == "zh" else state.result_en
                labels = [
                    f"{'你出的是' if lang == 'zh' else 'You'}: {player}",
                    f"{'电脑出的是' if lang == 'zh' else 'Computer'}: {computer}",
                    f"{'结果' if lang == 'zh' else 'Result'}: {result}",
                ]
                for offset, label in enumerate(labels):
                    frame = draw_text(frame, label, (40, height - 150 + offset * 42), lang=lang, font_path=font_path, size=30, color=(0, 255, 0))

            cv2.imshow("Rock Paper Scissors Gesture", frame)
            key = cv2.waitKey(5) & 0xFF
            if key in (ord("q"), 27):
                break
            if key in (ord("r"), ord("R")):
                state.score = ScoreBoard()
                state.result_en = ""
                state.result_zh = ""
                state.player_move = None
                state.computer_move = None
                state.message_en = RESET_MESSAGE["en"]
                state.message_zh = RESET_MESSAGE["zh"]
            if key == 32 and not state.running:
                state.running = True
                state.stage = 0
                state.last_stage_time = time.time()
                state.result_en = ""
                state.result_zh = ""
                state.message_en = READY_MESSAGE["en"]
                state.message_zh = READY_MESSAGE["zh"]
    finally:
        cap.release()
        hands.close()
        cv2.destroyAllWindows()

    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return run_game(
        lang=args.lang,
        camera=args.camera,
        font_path=args.font_path,
        width=args.width,
        height=args.height,
    )
