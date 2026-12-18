"""Geometry, color blending, and 3D block drawing helpers for ArchitectureCanvas."""

import math
import tkinter as tk
from typing import List, Tuple


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def blend_color(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    return f"#{int(r1 + (r2 - r1) * t):02x}{int(g1 + (g2 - g1) * t):02x}{int(b1 + (b2 - b1) * t):02x}"


def point_along_polyline(pts: List[Tuple[float, float]], t: float) -> Tuple[float, float]:
    """Return (x, y) at normalized distance t in [0, 1] along a polyline."""
    if len(pts) < 2:
        return pts[0]
    segs = []
    total_len = 0.0
    for i in range(len(pts) - 1):
        length = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        segs.append((pts[i], pts[i + 1], length))
        total_len += length
    if total_len <= 0:
        return pts[0]
    target = max(0.0, min(1.0, t)) * total_len
    acc = 0.0
    for p1, p2, length in segs:
        if acc + length >= target or length == 0:
            local_t = (target - acc) / max(length, 1e-6)
            return (p1[0] + (p2[0] - p1[0]) * local_t, p1[1] + (p2[1] - p1[1]) * local_t)
        acc += length
    return pts[-1]


def draw_3d_block(
    canvas: tk.Canvas,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    depth: float,
    top_fill: str,
    side_fill: str,
    bottom_fill: str,
    outline: str,
    outline_width: float,
    highlight_top: str,
) -> None:
    """Draw a 3D extruded hardware module with soft drop shadow and bevels."""
    dx = depth * 0.75
    dy = depth * 0.85

    canvas.create_rectangle(x1 + dx + 4, y1 + dy + 5, x2 + dx + 4, y2 + dy + 5, fill="#040711", outline="")
    canvas.create_polygon(x2, y1, x2 + dx, y1 + dy, x2 + dx, y2 + dy, x2, y2, fill=side_fill, outline=outline, width=1)
    canvas.create_polygon(x1, y2, x2, y2, x2 + dx, y2 + dy, x1 + dx, y2 + dy, fill=bottom_fill, outline=outline, width=1)
    canvas.create_rectangle(x1, y1, x2, y2, fill=top_fill, outline=outline, width=outline_width)
    canvas.create_line(x1 + 2, y1 + 1, x2 - 2, y1 + 1, fill=highlight_top, width=2)
