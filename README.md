# Rock Paper Scissors Gesture Game

一个基于 OpenCV 和 MediaPipe 的石头剪刀布手势识别互动程序。摄像头捕获画面，MediaPipe 提供手部 21 个关键点，项目代码再用关节角度规则判断石头、剪刀、布，并和电脑随机出拳完成一轮游戏。

这个仓库是对大一课程/兴趣项目的工程化整理版本：保留原始脚本到 `legacy/`，将可复用逻辑拆分到 `src/rps_gesture/`，补充了测试、运行说明和面试复习文档。

## Features

- 摄像头实时识别手势。
- 支持中文/英文界面。
- 空格开始倒计时，`R` 重置比分，`q` 或 `Esc` 退出。
- 保留原版大字倒计时和底部三行结果显示，右上角补充比分、回合数和平局数。
- 手势识别使用轻量角度规则，不依赖训练数据；对手部旋转比单纯比较 `y` 坐标更稳定。
- 最近 5 帧投票平滑识别结果，降低切换手势瞬间的抖动误判。
- 游戏规则、手势分类、渲染和摄像头循环分模块实现。
- 核心纯逻辑有单元测试，运行测试不需要摄像头。

## Tech Stack

- Python 3.x（建议使用能正常安装 MediaPipe 的 64 位 Python）
- OpenCV：摄像头读取、图像翻转、窗口显示。
- MediaPipe Hands：手部 21 个关键点检测。
- Pillow + NumPy：中文文字绘制。
- pytest：核心逻辑测试。

## Project Structure

```text
.
├── src/rps_gesture/
│   ├── app.py          # CLI 和摄像头主循环
│   ├── game.py         # 出拳枚举、胜负判断
│   ├── gesture.py      # 根据手部关键点角度分类手势并做时序平滑
│   └── rendering.py    # 中英文文字绘制和字体选择
├── tests/              # 不依赖摄像头的单元测试
├── legacy/             # 原始脚本，保留项目演进证据
├── docs/               # 技术报告、阅读指南、面试问答、录屏指南
├── requirements.txt
├── requirements-dev.txt
└── pyproject.toml
```

## Install

建议使用虚拟环境：

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

开发和测试环境：

```bash
python -m pip install -r requirements-dev.txt
```

## Run

中文界面：

```bash
python -m rps_gesture --lang zh
```

英文界面：

```bash
python -m rps_gesture --lang en
```

如果默认摄像头打不开：

```bash
python -m rps_gesture --camera 1
```

如果中文显示异常，可指定本机字体：

```bash
python -m rps_gesture --lang zh --font-path C:\Windows\Fonts\msyh.ttc
```

## Controls

- `Space`：开始一轮石头剪刀布。
- `R`：重置比分。
- `q` 或 `Esc`：退出程序。

## Gesture Logic

项目没有训练自定义模型。MediaPipe Hands 只负责把摄像头画面转换成手部关键点，真正的石头剪刀布分类在 `src/rps_gesture/gesture.py` 中完成：

1. `_joint_angle()` 计算三点关节夹角。
2. `analyze_gesture()` 把食指、中指、无名指、小指分成 `extended`、`curled`、`uncertain`。
3. `classify_gesture()` 根据四根主手指的组合输出 `Rock`、`Scissors`、`Paper` 或 `None`。
4. `GestureBuffer` 对最近 5 帧做多数投票，只有至少 3 帧一致时才作为本轮出手结果。

这种方案适合本项目的定位：实现简单、可解释、没有采集数据和训练模型的成本，同时比原始的坐标阈值写法更容易应对左右手和手掌旋转。

## Test

```bash
python -m pytest -q
python -m compileall src tests
python -m rps_gesture --help
```

## Demo Recording

录屏建议见 [docs/本地运行与录屏指南.md](docs/本地运行与录屏指南.md)。GitHub README 可以上传 GIF，也可以把 MP4 放到 Release 或 issue/comment 中，再在 README 链接展示。

## Interview Notes

- [docs/项目技术报告.md](docs/项目技术报告.md)
- [docs/项目阅读顺序.md](docs/项目阅读顺序.md)
- [docs/项目面试问答.md](docs/项目面试问答.md)
- [docs/GitHub发布指南.md](docs/GitHub发布指南.md)

## Known Limits

- 手势分类基于关键点几何规则，不是训练模型；遮挡、手指重叠、手掌极端朝向、光照差时仍可能误判。
- MediaPipe 和 OpenCV 依赖本机摄像头、驱动和图形窗口环境，CI 通常只验证纯逻辑。
- 当前电脑出拳是随机策略，不包含对局历史或 AI 策略。
