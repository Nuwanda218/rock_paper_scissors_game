# GitHub 发布指南

## 1. 本地检查

```bash
python -m compileall -q src tests
python -m rps_gesture --help
```

如果网络可用，安装测试依赖后运行：

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## 2. 初始化 Git

如果当前目录还不是 Git 仓库：

```bash
git init -b main
git add .
git status
git commit -m "init: organize rps gesture project"
```

`.gitignore` 已忽略本地字体文件、虚拟环境和录屏文件。根目录里的 `msyh*.ttc` 不应该提交到 GitHub。

## 3. 创建 GitHub 仓库

方式 A：GitHub 网页

1. 打开 GitHub，创建空仓库，例如 `rps-gesture-game`。
2. 不要勾选自动生成 README、LICENSE 或 `.gitignore`，本项目已经有这些文件。
3. 创建后复制仓库地址。

本地执行：

```bash
git remote add origin https://github.com/<your-name>/rps-gesture-game.git
git push -u origin main
```

方式 B：GitHub CLI

```bash
gh repo create rps-gesture-game --public --source . --remote origin --push
```

## 4. 上传演示视频

不要直接把大 MP4 提交进仓库。推荐两种方式：

1. 在 GitHub Release 上传 MP4，然后把链接放进 README。
2. 把短 GIF 或压缩后的小视频放到 issue/comment，再复制链接到 README。

README 中可以这样写：

```markdown
## Demo

[Watch demo video](https://github.com/<your-name>/rps-gesture-game/releases)
```

## 5. 面试展示顺序

1. README：讲项目目标和运行方式。
2. `src/rps_gesture/gesture.py`：讲手势识别核心逻辑。
3. `src/rps_gesture/app.py`：讲实时主循环。
4. `tests/`：讲工程化和可测试性。
5. `legacy/`：讲从原始脚本到标准项目的改进。
