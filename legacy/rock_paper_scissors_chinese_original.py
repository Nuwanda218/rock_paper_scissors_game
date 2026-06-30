import cv2
import mediapipe as mp
import random
import time
from PIL import ImageFont, ImageDraw, Image
import numpy as np

# 中文绘制函数
def draw_chinese_text(img, text, pos, font_size=32, color=(255, 255, 255)):
    img_pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(img_pil)
    try:
        font = ImageFont.truetype("msyh.ttc", font_size)
    except IOError:
        raise Exception("找不到字体文件 'msyh.ttc'，请确认它存在于项目目录。")
    draw.text(pos, text, font=font, fill=color)
    return cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)

# 初始化 MediaPipe
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

# 手势识别逻辑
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
        return "石头"
    elif extended[0] == 1 and extended[1] == 1 and extended[2] == 0:
        return "剪刀"
    elif total_fingers >= 4:
        return "布"
    else:
        return "未知"

# 判断胜负
def judge(player, ai):
    if player == ai:
        return "平局"
    elif (player == "石头" and ai == "剪刀") or \
         (player == "剪刀" and ai == "布") or \
         (player == "布" and ai == "石头"):
        return "你赢了！"
    else:
        return "你输了！"

# 摄像头初始化
cap = cv2.VideoCapture(0)

stage = 0
last_stage_time = 0
game_running = False
player_move = ""
ai_move = ""
result = ""
prompts = ["石头！", "剪刀！", "布！", "出手！"]
show_prompt = "按下空格键开始游戏"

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
                    player_move = "无手势"

                ai_move = random.choice(["石头", "剪刀", "布"])
                result = judge(player_move, ai_move)

    if game_running:
        show_prompt = prompts[stage]
    else:
        show_prompt = "按下空格键开始游戏"

    image = draw_chinese_text(image, show_prompt, (160, 40), font_size=40, color=(0, 255, 255))

    if result:
        image = draw_chinese_text(image, f"你出的是：{player_move}", (10, 340), font_size=30, color=(255, 255, 0))
        image = draw_chinese_text(image, f"电脑出的是：{ai_move}", (10, 380), font_size=30, color=(255, 0, 255))
        image = draw_chinese_text(image, f"结果：{result}", (10, 420), font_size=35, color=(0, 255, 0))

    cv2.imshow("RPS Game", image)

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
