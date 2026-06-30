import cv2
import mediapipe as mp
import random
import time

# Initialize MediaPipe

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

# Gesture classification logic
def classify_gesture(hand_landmarks):
    finger_tips = [8, 12, 16, 20]
    finger_pips = [6, 10, 14, 18]

    extended = []

    for tip, pip in zip(finger_tips, finger_pips):
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[pip].y:
            extended.append(1)
        else:
            extended.append(0)

    if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
        thumb = 1
    else:
        thumb = 0

    total_fingers = sum(extended) + thumb

    if total_fingers == 0:
        return "Rock"
    elif extended[0] == 1 and extended[1] == 1 and extended[2] == 0:
        return "Scissors"
    elif total_fingers >= 4:
        return "Paper"
    else:
        return "Unknown"

# Game judgment
def judge(player, ai):
    if player == ai:
        return "Draw"
    elif (player == "Rock" and ai == "Scissors") or \
         (player == "Scissors" and ai == "Paper") or \
         (player == "Paper" and ai == "Rock"):
        return "You Win!"
    else:
        return "You Lose!"

# Camera setup
cap = cv2.VideoCapture(0)

stage = 0
last_stage_time = 0
game_running = False
player_move = ""
ai_move = ""
result = ""
prompts = ["Rock!", "Scissors!", "Paper!", "Shoot!"]
show_prompt = "Press SPACE to start"

while cap.isOpened():
    success, image = cap.read()
    if not success:
        continue

    image = cv2.flip(image, 1)
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    result_mp = hands.process(rgb_image)

    if result_mp.multi_hand_landmarks:
        for hand_landmarks in result_mp.multi_hand_landmarks:
            mp_drawing.draw_landmarks(image, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    current_time = time.time()

    if game_running:
        if current_time - last_stage_time >= 1:
            stage += 1
            last_stage_time = current_time

            if stage == 4:
                stage = 0
                game_running = False

                if result_mp.multi_hand_landmarks:
                    player_move = classify_gesture(result_mp.multi_hand_landmarks[0])
                else:
                    player_move = "No Gesture"

                ai_move = random.choice(["Rock", "Scissors", "Paper"])
                result = judge(player_move, ai_move)

    if game_running:
        show_prompt = prompts[stage]
    else:
        show_prompt = "Press SPACE to start"

    cv2.putText(image, show_prompt, (100, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 255, 255), 3)

    if result:
        cv2.putText(image, f"You: {player_move}", (10, 380), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2)
        cv2.putText(image, f"Computer: {ai_move}", (10, 420), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 0, 255), 2)
        cv2.putText(image, f"Result: {result}", (10, 460), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 255, 0), 3)

    cv2.imshow("Rock Paper Scissors - English", image)

    key = cv2.waitKey(5) & 0xFF

    if key == 27:
        break
    elif key == 32 and not game_running:
        game_running = True
        stage = 0
        last_stage_time = time.time()
        result = ""

cap.release()
cv2.destroyAllWindows()