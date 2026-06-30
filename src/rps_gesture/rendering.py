from __future__ import annotations

from pathlib import Path


WINDOWS_FONT_CANDIDATES = (
    Path("C:/Windows/Fonts/msyh.ttc"),
    Path("C:/Windows/Fonts/simhei.ttf"),
    Path("C:/Windows/Fonts/simsun.ttc"),
)
MAC_FONT_CANDIDATES = (
    Path("/System/Library/Fonts/PingFang.ttc"),
    Path("/System/Library/Fonts/STHeiti Light.ttc"),
)
LINUX_FONT_CANDIDATES = (
    Path("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"),
    Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
    Path("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"),
)


def choose_font_path(explicit_path: str | None = None) -> Path | None:
    if explicit_path:
        path = Path(explicit_path).expanduser()
        return path if path.exists() else None

    for candidate in WINDOWS_FONT_CANDIDATES + MAC_FONT_CANDIDATES + LINUX_FONT_CANDIDATES:
        if candidate.exists():
            return candidate

    return None


def draw_text(frame, text: str, pos: tuple[int, int], *, lang: str, font_path: str | None, size: int, color):
    if lang != "zh":
        import cv2

        cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, size / 32, color, 2)
        return frame

    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(image)
    selected_font = choose_font_path(font_path)
    font = ImageFont.truetype(str(selected_font), size) if selected_font else ImageFont.load_default()
    draw.text(pos, text, font=font, fill=color)
    return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
