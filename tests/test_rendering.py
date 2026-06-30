from pathlib import Path

from rps_gesture.rendering import choose_font_path


def test_choose_font_path_prefers_explicit_existing_font(tmp_path):
    font = tmp_path / "demo.ttf"
    font.write_bytes(b"font")

    assert choose_font_path(str(font)) == font


def test_choose_font_path_returns_none_for_missing_explicit_font(tmp_path):
    assert choose_font_path(str(tmp_path / "missing.ttf")) is None
