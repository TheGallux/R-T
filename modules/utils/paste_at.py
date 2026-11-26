"""
Image utilities for profile rendering.

Provides helper functions for positioning and compositing Pillow images.
"""

from PIL import Image


def paste_at(canvas: Image.Image, overlay: Image.Image, x: int, y: int,
             position: str = "center"):
    """
    Paste overlay onto canvas at (x, y), using position as its anchor.

    Supported positions:
        top_left, top, top_right
        left, center, right
        bottom_left, bottom, bottom_right
    """

    positions = {
        "top_left": (0, 0),
        "top": (0.5, 0),
        "top_right": (1, 0),

        "left": (0, 0.5),
        "center": (0.5, 0.5),
        "right": (1, 0.5),

        "bottom_left": (0, 1),
        "bottom": (0.5, 1),
        "bottom_right": (1, 1),
    }

    if position not in positions:
        raise ValueError(f"Invalid position: {position}")

    anchor_x, anchor_y = positions[position]

    left = round(x - overlay.width * anchor_x)
    top = round(y - overlay.height * anchor_y)

    canvas.paste(
        overlay,
        (left, top),
        overlay if overlay.mode == "RGBA" else None
    )

    return canvas
