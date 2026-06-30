# GitHub Project Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Convert the OpenCV rock-paper-scissors gesture scripts into a GitHub-ready Python project with docs, tests, and local demo instructions.

**Architecture:** Move reusable logic into `src/rps_gesture/`, keep camera runtime behind `main()`, and preserve original scripts in `legacy/`. Keep tests focused on pure functions so CI and local verification do not require a webcam.

**Tech Stack:** Python, OpenCV, MediaPipe, Pillow, NumPy, pytest.

---

### Task 1: Project Skeleton

**Files:**
- Create: `src/rps_gesture/__init__.py`
- Create: `src/rps_gesture/game.py`
- Create: `src/rps_gesture/gesture.py`
- Create: `src/rps_gesture/rendering.py`
- Create: `src/rps_gesture/app.py`
- Create: `src/rps_gesture/__main__.py`
- Create: `tests/test_game.py`
- Create: `tests/test_gesture.py`
- Create: `tests/test_rendering.py`

- [ ] Write failing tests for game rules, gesture classification, and font lookup.
- [ ] Run `python -m pytest` and confirm tests fail before implementation.
- [ ] Implement minimal modules and re-run tests.

### Task 2: Runtime Entry

**Files:**
- Modify: `src/rps_gesture/app.py`
- Modify: `src/rps_gesture/__main__.py`

- [ ] Add CLI flags: `--lang`, `--camera`, `--font-path`, `--width`, `--height`.
- [ ] Ensure importing package does not open webcam.
- [ ] Add dependency error messages with install hint.

### Task 3: Repository Docs

**Files:**
- Create: `README.md`
- Create: `requirements.txt`
- Create: `requirements-dev.txt`
- Create: `.gitignore`
- Create: `LICENSE`
- Create: `docs/项目技术报告.md`
- Create: `docs/项目阅读顺序.md`
- Create: `docs/项目面试问答.md`
- Create: `docs/本地运行与录屏指南.md`

- [ ] Document installation, running, controls, project structure, dependencies, and known limits.
- [ ] Generate interview material from actual code facts.

### Task 4: Legacy Preservation

**Files:**
- Move: `石头剪刀布.py` to `legacy/rock_paper_scissors_english_original.py`
- Move: `石头剪刀布中文版本.py` to `legacy/rock_paper_scissors_chinese_original.py`
- Create: `legacy/README.md`

- [ ] Preserve original scripts for comparison.
- [ ] Explain why fonts are not committed.

### Task 5: Verification

**Commands:**
- `python -m pytest -q`
- `python -m compileall src tests`
- `python -m rps_gesture --help`
- Dependency probe for `cv2`, `mediapipe`, `PIL`, `numpy`.

- [ ] Report exact pass/fail status.
- [ ] If runtime dependencies are missing, document install command instead of claiming webcam demo works.
