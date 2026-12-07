#!/usr/bin/env python3
"""Deterministic editorial news poster generator for Monday 7 December 2026.

Renders a 1024x1024 newspaper front-page summary ("THE WORLD IN ONE DAY")
and writes entry.png alongside this script using Python 3 + Pillow and local
system fonts only (no network, no unseeded randomness).
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Canvas dimensions (render at 2x for crisp anti-aliased graphics & type)
FINAL_SIZE = 1024
SCALE = 2
W = FINAL_SIZE * SCALE
H = FINAL_SIZE * SCALE

# Font paths (system Liberation & DejaVu fonts)
FONT_SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
FONT_SERIF_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
FONT_SERIF_ITALIC = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
FONT_SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Editorial palette: warm newsprint cream, ink navy, crimson accent
PAPER = (246, 241, 230)        # #F6F1E6
CARD_BG = (251, 248, 241)      # #FBF8F1
MEDALLION_BG = (238, 231, 214) # #EEE7D6
INK_NAVY = (20, 33, 61)        # #14213D
INK_BODY = (26, 33, 48)        # #1A2130
SLATE = (62, 76, 100)          # #3E4C64
CRIMSON = (184, 29, 36)        # #B81D24
FLAG_BLUE = (18, 76, 158)      # #124C9E
SKY_TOP = (218, 231, 245)      # #DAE7F5
SKY_BOT = (243, 237, 224)      # #F3EDE0
STONE_LIGHT = (241, 233, 214)  # #F1E9D6
STONE_MID = (216, 204, 178)    # #D8CCB2
STONE_SHADOW = (165, 154, 132) # #A59A84
WINDOW_BLUE = (39, 57, 89)     # #273959
RULE_DARK = (20, 33, 61)
RULE_SOFT = (186, 176, 156)    # #BAB09C
WHITE = (255, 255, 255)
SEA_BLUE = (176, 200, 224)     # #B0C8E0


def s(v: float) -> int:
    """Scale 1x logical coordinate to 2x canvas integer."""
    return int(round(v * SCALE))


def font(path: str, size_1x: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, s(size_1x))


def text_size(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> tuple[int, int]:
    bbox = draw.textbbox((0, 0), text, font=fnt)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    fnt: ImageFont.FreeTypeFont,
    max_width: int,
) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        candidate = f"{cur} {w}".strip()
        cw, _ = text_size(draw, candidate, fnt)
        if cw <= max_width or not cur:
            cur = candidate
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    cx: int,
    y: int,
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> None:
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw = bbox[2] - bbox[0]
    draw.text((cx - tw // 2 - bbox[0], y - bbox[1]), text, font=fnt, fill=fill)


def draw_centered_in_band(
    draw: ImageDraw.ImageDraw,
    cx: int,
    y0: int,
    y1: int,
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> None:
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    ty = y0 + (y1 - y0 - th) // 2
    draw.text((cx - tw // 2 - bbox[0], ty - bbox[1]), text, font=fnt, fill=fill)


def draw_left_text(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> int:
    bbox = draw.textbbox((0, 0), text, font=fnt)
    draw.text((x - bbox[0], y - bbox[1]), text, font=fnt, fill=fill)
    return bbox[3] - bbox[1]


def draw_right_text(
    draw: ImageDraw.ImageDraw,
    right_x: int,
    y: int,
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> None:
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw = bbox[2] - bbox[0]
    draw.text((right_x - tw - bbox[0], y - bbox[1]), text, font=fnt, fill=fill)


def draw_star_of_david(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    radius: float,
    color: tuple[int, int, int],
    width: int,
) -> None:
    up_pts = []
    down_pts = []
    for k in range(3):
        a1 = math.radians(-90 + k * 120)
        a2 = math.radians(90 + k * 120)
        up_pts.append((cx + radius * math.cos(a1), cy + radius * math.sin(a1)))
        down_pts.append((cx + radius * math.cos(a2), cy + radius * math.sin(a2)))
    draw.polygon(up_pts, outline=color, width=width)
    draw.polygon(down_pts, outline=color, width=width)


def draw_silhouette_profile(
    draw: ImageDraw.ImageDraw,
    cx: float,
    base_y: float,
    scale_f: float,
    facing: int,
    color: tuple[int, int, int],
    rim_color: tuple[int, int, int],
) -> None:
    """Draw a sharp editorial statesman bust silhouette with subtle cream rim contrast."""
    sw = 44 * scale_f
    sh = 44 * scale_f
    head_r = 21 * scale_f
    head_cy = base_y - sh - 25 * scale_f
    head_cx = cx + facing * 2 * scale_f

    torso = [
        (cx - sw, base_y),
        (cx - sw * 0.90, base_y - sh * 0.56),
        (cx - sw * 0.45, base_y - sh * 0.88),
        (cx + sw * 0.45, base_y - sh * 0.88),
        (cx + sw * 0.90, base_y - sh * 0.56),
        (cx + sw, base_y),
    ]
    nose_pts = [
        (head_cx + facing * head_r * 0.72, head_cy - head_r * 0.28),
        (head_cx + facing * head_r * 1.18, head_cy + head_r * 0.06),
        (head_cx + facing * head_r * 0.75, head_cy + head_r * 0.28),
    ]
    chin_pts = [
        (head_cx + facing * head_r * 0.55, head_cy + head_r * 0.55),
        (head_cx + facing * head_r * 0.95, head_cy + head_r * 0.62),
        (head_cx + facing * head_r * 0.55, head_cy + head_r * 0.92),
    ]

    # Subtle cream rim halo so silhouettes pop cleanly off dark colonnade behind them
    rim = 3.2 * scale_f
    rim_torso = [(px + (rim if px > cx else -rim), py - rim * 0.6 if py < base_y else py) for px, py in torso]
    draw.polygon(rim_torso, fill=rim_color)
    draw.ellipse(
        [
            head_cx - head_r * 0.92 - rim,
            head_cy - head_r - rim,
            head_cx + head_r * 0.92 + rim,
            head_cy + head_r + rim,
        ],
        fill=rim_color,
    )
    rim_nose = [(px + facing * rim * 0.9, py) for px, py in nose_pts]
    draw.polygon(rim_nose, fill=rim_color)

    # Solid statesman silhouette
    draw.polygon(torso, fill=color)
    nw = 11 * scale_f
    draw.rectangle(
        [cx - nw, base_y - sh - 12 * scale_f, cx + nw, base_y - sh * 0.70],
        fill=color,
    )
    draw.ellipse(
        [head_cx - head_r * 0.92, head_cy - head_r, head_cx + head_r * 0.92, head_cy + head_r],
        fill=color,
    )
    draw.polygon(nose_pts, fill=color)
    draw.polygon(chin_pts, fill=color)

    # Crisp editorial lapel/shirt collar V-cutout
    collar_cx = cx + facing * 6 * scale_f
    collar = [
        (collar_cx - 7 * scale_f, base_y - sh * 0.86),
        (collar_cx + 7 * scale_f, base_y - sh * 0.86),
        (collar_cx, base_y - sh * 0.42),
    ]
    draw.polygon(collar, fill=STONE_LIGHT)


def draw_hero_illustration(draw: ImageDraw.ImageDraw, box_1x: tuple[int, int, int, int]) -> None:
    """Draw Knesset parliament, Israeli flag motif, facing silhouettes & ballot box."""
    x0, y0, x1, y1 = [s(v) for v in box_1x]
    bw = x1 - x0
    bh = y1 - y0

    # Vertical sky gradient
    steps = 40
    for i in range(steps):
        t = i / (steps - 1)
        r = int(SKY_TOP[0] * (1 - t) + SKY_BOT[0] * t)
        g = int(SKY_TOP[1] * (1 - t) + SKY_BOT[1] * t)
        b = int(SKY_TOP[2] * (1 - t) + SKY_BOT[2] * t)
        sy0 = y0 + int(bh * i / steps)
        sy1 = y0 + int(bh * (i + 1) / steps) + 1
        draw.rectangle([x0, sy0, x1, min(sy1, y1)], fill=(r, g, b))

    # Israeli flag graphic backdrop band in upper zone
    flag_y0 = y0 + int(bh * 0.06)
    flag_h = int(bh * 0.40)
    stripe_h = int(flag_h * 0.17)
    draw.rectangle([x0 + s(6), flag_y0, x1 - s(6), flag_y0 + flag_h], fill=WHITE)
    draw.rectangle([x0 + s(6), flag_y0 + s(5), x1 - s(6), flag_y0 + s(5) + stripe_h], fill=FLAG_BLUE)
    draw.rectangle(
        [x0 + s(6), flag_y0 + flag_h - s(5) - stripe_h, x1 - s(6), flag_y0 + flag_h - s(5)],
        fill=FLAG_BLUE,
    )
    draw_star_of_david(
        draw,
        cx=(x0 + x1) / 2,
        cy=flag_y0 + flag_h / 2,
        radius=flag_h * 0.25,
        color=FLAG_BLUE,
        width=s(3.2),
    )

    # Knesset parliament building silhouette (modernist broad colonnade)
    mid_x = (x0 + x1) / 2
    bldg_w = int(bw * 0.82)
    bldg_x0 = int(mid_x - bldg_w / 2)
    bldg_x1 = int(mid_x + bldg_w / 2)
    roof_y = y0 + int(bh * 0.37)
    base_y = y0 + int(bh * 0.74)

    # Recessed dark facade behind columns + subtle architectural window grid
    draw.rectangle([bldg_x0 + s(8), roof_y + s(13), bldg_x1 - s(8), base_y], fill=INK_NAVY)
    for wy in (roof_y + s(32), roof_y + s(56), roof_y + s(80)):
        if wy < base_y - s(10):
            draw.line([(bldg_x0 + s(12), wy), (bldg_x1 - s(12), wy)], fill=WINDOW_BLUE, width=s(2.5))

    # Overhanging modernist roof slab + upper parapet trim
    draw.rectangle(
        [bldg_x0 + s(20), roof_y - s(6), bldg_x1 - s(20), roof_y],
        fill=STONE_MID,
        outline=INK_NAVY,
        width=s(1.5),
    )
    draw.rectangle(
        [bldg_x0 - s(8), roof_y, bldg_x1 + s(8), roof_y + s(15)],
        fill=STONE_LIGHT,
        outline=INK_NAVY,
        width=s(2),
    )
    draw.rectangle([bldg_x0, roof_y + s(15), bldg_x1, roof_y + s(21)], fill=STONE_SHADOW)

    # Iconic Knesset vertical limestone pillars
    num_cols = 9
    col_span = (bldg_x1 - s(16)) - (bldg_x0 + s(16))
    col_w = s(10.5)
    for idx in range(num_cols):
        cx = bldg_x0 + s(16) + int(col_span * idx / (num_cols - 1))
        draw.rectangle(
            [cx - col_w // 2, roof_y + s(18), cx + col_w // 2, base_y],
            fill=STONE_LIGHT,
            outline=INK_NAVY,
            width=s(1.3),
        )
        draw.line(
            [(cx + col_w // 6, roof_y + s(20)), (cx + col_w // 6, base_y - s(1))],
            fill=STONE_MID,
            width=s(2),
        )

    # Broad stepped limestone plaza beneath the Knesset
    plaza_y = base_y
    draw.rectangle([x0, plaza_y, x1, y1], fill=STONE_MID)
    for step_i in range(4):
        inset = (3 - step_i) * s(10)
        sy = plaza_y + step_i * s(7)
        draw.rectangle(
            [bldg_x0 - inset, sy, bldg_x1 + inset, sy + s(7)],
            fill=STONE_LIGHT if step_i % 2 == 0 else STONE_MID,
            outline=INK_NAVY,
            width=s(1.1),
        )

    # Foreground platform strip
    fg_y = y1 - s(5)
    draw.rectangle([x0, y1 - s(26), x1, y1], fill=(228, 219, 198))
    draw.line([(x0, y1 - s(26)), (x1, y1 - s(26))], fill=STONE_SHADOW, width=s(1.2))

    # Facing statesman silhouettes with crisp cream rim highlights
    draw_silhouette_profile(
        draw, x0 + bw * 0.20, fg_y, scale_f=SCALE * 0.90, facing=1, color=INK_NAVY, rim_color=STONE_LIGHT
    )
    draw_silhouette_profile(
        draw, x0 + bw * 0.80, fg_y, scale_f=SCALE * 0.90, facing=-1, color=SLATE, rim_color=STONE_LIGHT
    )

    # Central ballot box (confidence vote / coalition mandate)
    box_w = s(90)
    box_h = s(64)
    bx0 = int(mid_x - box_w / 2)
    bx1 = int(mid_x + box_w / 2)
    by1 = fg_y
    by0 = by1 - box_h
    draw.rectangle([bx0 + s(4), by0 + s(4), bx1 + s(4), by1], fill=(162, 154, 138))
    draw.rectangle([bx0, by0, bx1, by1], fill=INK_NAVY, outline=WHITE, width=s(2))
    draw.rectangle([bx0 - s(5), by0 - s(6), bx1 + s(5), by0 + s(7)], fill=FLAG_BLUE, outline=INK_NAVY, width=s(2))
    draw.rectangle([mid_x - s(24), by0 - s(2), mid_x + s(24), by0 + s(3)], fill=INK_NAVY)

    # White ballot card dropping into slot
    ballot = [
        (mid_x - s(17), by0 - s(2)),
        (mid_x - s(9), by0 - s(38)),
        (mid_x + s(23), by0 - s(31)),
        (mid_x + s(16), by0 - s(2)),
    ]
    draw.polygon(ballot, fill=WHITE, outline=INK_NAVY, width=s(2))
    # Bold crimson checkmark on ballot
    draw.line(
        [
            (mid_x - s(3), by0 - s(18)),
            (mid_x + s(3), by0 - s(12)),
            (mid_x + s(14), by0 - s(25)),
        ],
        fill=CRIMSON,
        width=s(3.4),
    )
    # Ballot box front bands
    draw.rectangle([bx0 + s(12), by0 + s(25), bx1 - s(12), by0 + s(31)], fill=CRIMSON)
    draw.rectangle([bx0 + s(22), by0 + s(38), bx1 - s(22), by0 + s(42)], fill=WHITE)

    # Outer editorial frame + inner hairline
    draw.rectangle([x0, y0, x1, y1], outline=INK_NAVY, width=s(2.5))
    draw.rectangle([x0 + s(5), y0 + s(5), x1 - s(5), y1 - s(5)], outline=INK_NAVY, width=s(1))


def draw_icon_medallion(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    draw.rounded_rectangle(
        [cx - r, cy - r, cx + r, cy + r],
        radius=s(12),
        fill=MEDALLION_BG,
        outline=RULE_SOFT,
        width=s(1.5),
    )


def draw_icon_phone_ban(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    """Smartphone overlaid with crisp crimson ban circle & haloed slash."""
    draw_icon_medallion(draw, cx, cy, r)
    pw, ph = int(r * 0.48), int(r * 0.72)
    draw.rounded_rectangle([cx - pw, cy - ph, cx + pw, cy + ph], radius=s(6), fill=INK_NAVY)
    draw.rounded_rectangle(
        [cx - pw + s(4), cy - ph + s(7), cx + pw - s(4), cy + ph - s(9)],
        radius=s(2),
        fill=WHITE,
    )
    draw.ellipse([cx - s(8), cy - s(12), cx + s(8), cy + s(4)], fill=SEA_BLUE)
    draw.rectangle([cx - s(10), cy + s(9), cx + s(10), cy + s(13)], fill=RULE_SOFT)
    draw.ellipse([cx - s(2.5), cy + ph - s(6.5), cx + s(2.5), cy + ph - s(1.5)], fill=WHITE)

    # Crimson ban circle & white-haloed diagonal slash for razor contrast
    br = int(r * 0.70)
    off = int(br * 0.68)
    draw.line([(cx - off, cy - off), (cx + off, cy + off)], fill=WHITE, width=s(8.5))
    draw.ellipse([cx - br, cy - br, cx + br, cy + br], outline=CRIMSON, width=s(5.2))
    draw.line([(cx - off, cy - off), (cx + off, cy + off)], fill=CRIMSON, width=s(5.2))


def draw_icon_jet(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    """Bold F-16 fighter jet silhouette over Strait of Hormuz waves with crimson beacon ring."""
    draw_icon_medallion(draw, cx, cy, r)
    # Sea waves along bottom
    wave_y = cy + int(r * 0.44)
    for wx in range(cx - r + s(8), cx + r - s(12), s(14)):
        draw.arc([wx, wave_y, wx + s(16), wave_y + s(10)], start=0, end=180, fill=FLAG_BLUE, width=s(2.6))

    ang = math.radians(-26)
    ca, sa = math.cos(ang), math.sin(ang)

    def rot(px: float, py: float) -> tuple[float, float]:
        return (cx + (px * ca - py * sa) * r, cy - int(r * 0.10) + (px * sa + py * ca) * r)

    # Subtle crimson target/beacon ring near rear exhaust
    bx, by = rot(-0.54, 0.02)
    draw.ellipse([bx - s(10), by - s(10), bx + s(10), by + s(10)], outline=CRIMSON, width=s(2.4))
    draw.ellipse([bx - s(4), by - s(4), bx + s(4), by + s(4)], fill=CRIMSON)

    jet_pts = [
        rot(0.80, 0.0),    # nose
        rot(0.24, -0.10),  # canopy front
        rot(-0.04, -0.60), # left wing tip
        rot(-0.24, -0.56), # left wing trailing
        rot(-0.18, -0.13), # fuselage mid
        rot(-0.56, -0.34), # left tail fin
        rot(-0.70, -0.28),
        rot(-0.56, -0.06),
        rot(-0.68, 0.0),
        rot(-0.56, 0.06),
        rot(-0.70, 0.28),
        rot(-0.56, 0.34),  # right tail fin
        rot(-0.18, 0.13),
        rot(-0.24, 0.56),  # right wing trailing
        rot(-0.04, 0.60),  # right wing tip
        rot(0.24, 0.10),
    ]
    draw.polygon(jet_pts, fill=INK_NAVY)


def draw_icon_chart(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    """Rising bars and bold crimson rate-hike arrow."""
    draw_icon_medallion(draw, cx, cy, r)
    base_y = cy + int(r * 0.56)
    left_x = cx - int(r * 0.64)
    right_x = cx + int(r * 0.64)
    max_h = int(r * 1.06)

    # Subtle horizontal reference gridlines
    for frac in (0.35, 0.70):
        gy = base_y - int(max_h * frac)
        draw.line([(left_x, gy), (right_x, gy)], fill=RULE_SOFT, width=s(1))

    draw.line([(left_x, base_y), (right_x, base_y)], fill=INK_NAVY, width=s(2.5))
    bars = [
        (0.06, 0.26, 0.34),
        (0.36, 0.56, 0.56),
        (0.66, 0.86, 0.80),
    ]
    span_w = right_x - left_x
    for b0, b1, bh_frac in bars:
        x0 = left_x + int(span_w * b0)
        x1 = left_x + int(span_w * b1)
        y0 = base_y - int(max_h * bh_frac)
        draw.rectangle([x0, y0, x1, base_y], fill=INK_NAVY)

    p0 = (left_x + s(2), base_y - int(max_h * 0.46))
    p1 = (cx - s(4), base_y - int(max_h * 0.73))
    p2 = (right_x - s(2), base_y - int(max_h * 1.04))
    draw.line([p0, p1, p2], fill=CRIMSON, width=s(4.6))
    draw.polygon(
        [
            (p2[0] + s(3), p2[1] - s(3)),
            (p2[0] - s(12), p2[1] - s(2)),
            (p2[0] - s(1), p2[1] + s(11)),
        ],
        fill=CRIMSON,
    )


def draw_icon_map_pin(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    """Editorial map pin over horizon with crimson shock rings."""
    draw_icon_medallion(draw, cx, cy, r)
    pin_tip_y = cy + int(r * 0.52)
    # Horizon / map baseline
    draw.line([(cx - int(r * 0.74), pin_tip_y), (cx + int(r * 0.74), pin_tip_y)], fill=RULE_SOFT, width=s(1.6))
    # Concentric shock rings
    draw.ellipse(
        [cx - int(r * 0.60), pin_tip_y - s(10), cx + int(r * 0.60), pin_tip_y + s(10)],
        outline=INK_NAVY,
        width=s(2.2),
    )
    draw.ellipse(
        [cx - int(r * 0.34), pin_tip_y - s(6), cx + int(r * 0.34), pin_tip_y + s(6)],
        outline=CRIMSON,
        width=s(2.6),
    )
    # Teardrop map pin
    pr = int(r * 0.43)
    py = cy - int(r * 0.17)
    draw.polygon(
        [
            (cx - int(pr * 0.88), py + int(pr * 0.38)),
            (cx + int(pr * 0.88), py + int(pr * 0.38)),
            (cx, pin_tip_y),
        ],
        fill=CRIMSON,
    )
    draw.ellipse([cx - pr, py - pr, cx + pr, py + pr], fill=CRIMSON)
    ir = int(pr * 0.44)
    draw.ellipse([cx - ir, py - ir, cx + ir, py + ir], fill=WHITE)
    draw.ellipse([cx - s(3.8), py - s(3.8), cx + s(3.8), py + s(3.8)], fill=INK_NAVY)


def draw_icon_supply_truck(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    """Bold medical aid supply truck with crimson cross."""
    draw_icon_medallion(draw, cx, cy, r)
    road_y = cy + int(r * 0.50)
    draw.line([(cx - int(r * 0.78), road_y), (cx + int(r * 0.78), road_y)], fill=RULE_SOFT, width=s(2))
    bx0 = cx - int(r * 0.74)
    bx1 = cx + int(r * 0.20)
    by0 = cy - int(r * 0.44)
    by1 = cy + int(r * 0.30)
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=s(3), fill=WHITE, outline=INK_NAVY, width=s(2.6))
    # Bold crimson medical cross
    ccx = (bx0 + bx1) // 2
    ccy = (by0 + by1) // 2
    arm = int(r * 0.27)
    thick = s(5)
    draw.rectangle([ccx - thick, ccy - arm, ccx + thick, ccy + arm], fill=CRIMSON)
    draw.rectangle([ccx - arm, ccy - thick, ccx + arm, ccy + thick], fill=CRIMSON)
    # Cab
    cab_x0 = bx1 + s(2)
    cab_x1 = cx + int(r * 0.74)
    cab_y0 = cy - int(r * 0.18)
    cab_pts = [
        (cab_x0, by1),
        (cab_x0, cab_y0),
        (cab_x0 + int((cab_x1 - cab_x0) * 0.58), cab_y0),
        (cab_x1, cab_y0 + int(r * 0.22)),
        (cab_x1, by1),
    ]
    draw.polygon(cab_pts, fill=INK_NAVY)
    draw.polygon(
        [
            (cab_x0 + s(4), cab_y0 + s(4)),
            (cab_x0 + int((cab_x1 - cab_x0) * 0.52), cab_y0 + s(4)),
            (cab_x1 - s(4), cab_y0 + int(r * 0.21)),
            (cab_x0 + s(4), cab_y0 + int(r * 0.21)),
        ],
        fill=SEA_BLUE,
    )
    wr = int(r * 0.18)
    for wx in (bx0 + int(r * 0.28), cab_x0 + int((cab_x1 - cab_x0) * 0.54)):
        wy = by1 + s(2)
        draw.ellipse([wx - wr, wy - wr, wx + wr, wy + wr], fill=INK_NAVY)
        draw.ellipse([wx - wr // 2, wy - wr // 2, wx + wr // 2, wy + wr // 2], fill=WHITE)


def draw_icon_football(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    """Classic black-and-white hexagonal football."""
    draw_icon_medallion(draw, cx, cy, r)
    br = int(r * 0.67)
    draw.ellipse([cx - br, cy - br, cx + br, cy + br], fill=WHITE, outline=INK_NAVY, width=s(3))
    pr = br * 0.36
    p_pts = []
    for k in range(5):
        a = math.radians(-90 + k * 72)
        p_pts.append((cx + pr * math.cos(a), cy + pr * math.sin(a)))
    draw.polygon(p_pts, fill=INK_NAVY)
    for k in range(5):
        a = math.radians(-90 + k * 72)
        x_in = cx + pr * math.cos(a)
        y_in = cy + pr * math.sin(a)
        x_out = cx + br * 0.80 * math.cos(a)
        y_out = cy + br * 0.80 * math.sin(a)
        draw.line([(x_in, y_in), (x_out, y_out)], fill=INK_NAVY, width=s(2.4))
        a_l = math.radians(-90 + k * 72 - 19)
        a_r = math.radians(-90 + k * 72 + 19)
        wedge = [
            (x_out, y_out),
            (cx + br * 0.96 * math.cos(a_l), cy + br * 0.96 * math.sin(a_l)),
            (cx + br * 0.99 * math.cos(a), cy + br * 0.99 * math.sin(a)),
            (cx + br * 0.96 * math.cos(a_r), cy + br * 0.96 * math.sin(a_r)),
        ]
        draw.polygon(wedge, fill=INK_NAVY)
    draw.ellipse([cx - br, cy - br, cx + br, cy + br], outline=INK_NAVY, width=s(3))


PANELS = [
    {
        "kicker": "AUSTRALIA",
        "subtag": "SOCIAL MEDIA",
        "headline": "Meta removes 1.5M teen accounts in U16 ban",
        "icon": draw_icon_phone_ban,
        "accent": CRIMSON,
    },
    {
        "kicker": "HORMUZ",
        "subtag": "FRIENDLY FIRE",
        "headline": "US F-16 downed near strait; pilot rescued",
        "icon": draw_icon_jet,
        "accent": INK_NAVY,
    },
    {
        "kicker": "MARKETS",
        "subtag": "FEDERAL RESERVE",
        "headline": "Fed expected to raise interest rates this week",
        "icon": draw_icon_chart,
        "accent": CRIMSON,
    },
    {
        "kicker": "GAZA",
        "subtag": "ISRAELI AIRSTRIKE",
        "headline": "Strike kills Hamas military chief, 3 commanders",
        "icon": draw_icon_map_pin,
        "accent": CRIMSON,
    },
    {
        "kicker": "CONGO · WHO",
        "subtag": "EBOLA RESPONSE",
        "headline": "Armed attack kills two Ebola supply workers",
        "icon": draw_icon_supply_truck,
        "accent": INK_NAVY,
    },
    {
        "kicker": "FOOTBALL",
        "subtag": "958-PAGE RULING",
        "headline": "Man City chiefs knew of revenue-inflation scheme",
        "icon": draw_icon_football,
        "accent": INK_NAVY,
    },
]


def render_poster(output_path: Path) -> None:
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    margin_x = 28
    left_x = s(margin_x)
    right_x = s(FINAL_SIZE - margin_x)
    content_w = right_x - left_x
    center_x = W // 2

    # Subtle outer broadsheet frame border
    draw.rectangle([s(14), s(14), s(FINAL_SIZE - 14), s(FINAL_SIZE - 14)], outline=RULE_SOFT, width=s(1))

    # ── MASTHEAD ──────────────────────────────────────────────────────────────
    draw.line([(left_x, s(22)), (right_x, s(22))], fill=RULE_DARK, width=s(3))
    draw.line([(left_x, s(28)), (right_x, s(28))], fill=RULE_DARK, width=s(1))

    f_mast = font(FONT_SERIF_BOLD, 56)
    draw_centered_in_band(draw, center_x, s(30), s(94), "THE WORLD IN ONE DAY", f_mast, INK_NAVY)

    # Date bar
    draw.line([(left_x, s(95)), (right_x, s(95))], fill=RULE_DARK, width=s(1.2))
    f_date = font(FONT_SANS_BOLD, 20)
    draw_centered_in_band(draw, center_x, s(97), s(129), "★   MONDAY, 7 DECEMBER 2026   ★", f_date, INK_NAVY)
    draw.line([(left_x, s(130)), (right_x, s(130))], fill=RULE_DARK, width=s(3))
    draw.line([(left_x, s(135)), (right_x, s(135))], fill=CRIMSON, width=s(1.5))

    # ── HERO PANEL ────────────────────────────────────────────────────────────
    hero_top = 144
    hero_bot = 486

    # Hero Left: Kicker badge + Commanding 55px Headline + Dateline accent
    badge_x0, badge_y0 = s(margin_x), s(hero_top + 4)
    f_hero_kicker = font(FONT_SANS_BOLD, 20)
    kicker_txt = "LEAD STORY · ISRAEL"
    kw, kh = text_size(draw, kicker_txt, f_hero_kicker)
    pad_x, pad_y = s(12), s(6)
    draw.rounded_rectangle(
        [badge_x0, badge_y0, badge_x0 + kw + pad_x * 2, badge_y0 + kh + pad_y * 2],
        radius=s(4),
        fill=CRIMSON,
    )
    draw_left_text(draw, badge_x0 + pad_x, badge_y0 + pad_y, kicker_txt, f_hero_kicker, WHITE)

    f_hero_hl = font(FONT_SERIF_BOLD, 54)
    hero_lines = [
        "Eisenkot Forms",
        "Government to",
        "Unseat Netanyahu",
    ]
    hy = s(hero_top + 52)
    line_step = s(60)
    hero_text_max_w = s(514)
    for ln in hero_lines:
        lw, _ = text_size(draw, ln, f_hero_hl)
        assert lw <= hero_text_max_w, f"Hero line overflow: {lw} > {hero_text_max_w}"
        draw_left_text(draw, s(margin_x), hy, ln, f_hero_hl, INK_NAVY)
        hy += line_step

    # Crimson editorial accent bar + non-redundant Jerusalem dateline
    draw.rectangle([s(margin_x), hy + s(8), s(margin_x + 96), hy + s(13)], fill=CRIMSON)
    f_hero_meta = font(FONT_SANS_BOLD, 20)
    meta_txt = "JERUSALEM · CONFIDENCE VOTE AHEAD"
    mw, _ = text_size(draw, meta_txt, f_hero_meta)
    assert mw <= hero_text_max_w, f"Hero meta overflow: {mw} > {hero_text_max_w}"
    draw_left_text(draw, s(margin_x), hy + s(24), meta_txt, f_hero_meta, SLATE)

    # Hero Right: Drawn Knesset + Flag + Rim-lit Silhouettes + Ballot Box
    draw_hero_illustration(draw, (556, hero_top + 2, 996, hero_top + 290))

    # Hero Full-Width One-Line Standfirst
    standfirst_y = hero_top + 300
    draw.line([(left_x, s(standfirst_y - 4)), (right_x, s(standfirst_y - 4))], fill=RULE_SOFT, width=s(1))
    f_standfirst = font(FONT_SERIF_ITALIC, 23)
    standfirst_txt = "Former army chief Gadi Eisenkot seals coalition pact; Knesset confidence vote expected within days."
    sw, _ = text_size(draw, standfirst_txt, f_standfirst)
    assert sw <= content_w, f"Standfirst overflow: {sw} > {content_w}"
    draw_centered_in_band(draw, center_x, s(standfirst_y - 2), s(hero_bot + 1), standfirst_txt, f_standfirst, INK_BODY)

    # Divider between Hero and Six-Panel Grid
    draw.line([(left_x, s(hero_bot + 4)), (right_x, s(hero_bot + 4))], fill=RULE_DARK, width=s(2.5))
    draw.line([(left_x, s(hero_bot + 9)), (right_x, s(hero_bot + 9))], fill=RULE_SOFT, width=s(1))

    # ── SIX-PANEL NEWS GRID ───────────────────────────────────────────────────
    grid_top = 506
    grid_bot = 948
    gap_x = 16
    gap_y = 16
    col_w = (968 - 2 * gap_x) // 3  # 312px
    row_h = (grid_bot - grid_top - gap_y) // 2  # 213px

    f_kicker = font(FONT_SANS_BOLD, 21)
    f_subtag = font(FONT_SANS_BOLD, 16)
    f_card_hl = font(FONT_SERIF_BOLD, 27)

    for idx, panel in enumerate(PANELS):
        row = idx // 3
        col = idx % 3
        px0 = margin_x + col * (col_w + gap_x)
        py0 = grid_top + row * (row_h + gap_y)
        px1 = px0 + col_w
        py1 = py0 + row_h

        # Card surface & border
        draw.rounded_rectangle(
            [s(px0), s(py0), s(px1), s(py1)],
            radius=s(6),
            fill=CARD_BG,
            outline=RULE_SOFT,
            width=s(1.5),
        )
        # Top accent bar
        draw.rectangle(
            [s(px0 + 1), s(py0 + 1), s(px1 - 1), s(py0 + 6)],
            fill=panel["accent"],
        )

        # Drawn icon medallion (top-left of card)
        icon_r = s(36)
        icon_cx = s(px0 + 14) + icon_r
        icon_cy = s(py0 + 17) + icon_r
        panel["icon"](draw, icon_cx, icon_cy, icon_r)

        # Kicker + crisp subtag right of icon
        kx = s(px0 + 98)
        ky = s(py0 + 25)
        draw_left_text(draw, kx, ky, panel["kicker"], f_kicker, panel["accent"])
        draw.line([(kx, ky + s(27)), (s(px1 - 14), ky + s(27))], fill=RULE_SOFT, width=s(1.2))
        # Verify subtag fits cleanly
        st_w, _ = text_size(draw, panel["subtag"], f_subtag)
        assert kx + st_w <= s(px1 - 12), f"Subtag overflow in {panel['kicker']}"
        draw_left_text(draw, kx, ky + s(35), panel["subtag"], f_subtag, SLATE)

        # Bold 27px Serif Headline filling card body cleanly
        hl_x = s(px0 + 14)
        hl_y = s(py0 + 102)
        hl_max_w = s(col_w - 28)
        lines = wrap_text(draw, panel["headline"], f_card_hl, hl_max_w)
        assert len(lines) <= 3, f"Card {panel['kicker']} wrapped to {len(lines)} lines: {lines}"
        line_h = s(34)
        # Vertically center 2-line headlines slightly inside the headline area
        y_offset = s(12) if len(lines) == 2 else 0
        for li, ln in enumerate(lines):
            draw_left_text(draw, hl_x, hl_y + y_offset + li * line_h, ln, f_card_hl, INK_BODY)
            lw, _ = text_size(draw, ln, f_card_hl)
            assert lw <= hl_max_w, f"Card {panel['kicker']} line overflow: {lw} > {hl_max_w}"
        assert hl_y + y_offset + len(lines) * line_h <= s(py1 - 5), f"Card {panel['kicker']} vertical overflow"

    # ── FOOTER STRIP ──────────────────────────────────────────────────────────
    foot_rule_y = 960
    draw.line([(left_x, s(foot_rule_y)), (right_x, s(foot_rule_y))], fill=RULE_DARK, width=s(2.5))
    f_foot_l = font(FONT_SANS_BOLD, 20)
    f_foot_r = font(FONT_SERIF_REG, 20)
    draw_left_text(draw, left_x, s(foot_rule_y + 12), "One day, one page — 7 December 2026", f_foot_l, INK_NAVY)
    draw_right_text(draw, right_x, s(foot_rule_y + 12), "Headlines: Reuters/AP reports, 7 Dec 2026", f_foot_r, SLATE)

    # Downsample smoothly to 1024x1024 and write deterministic PNG
    final_img = img.resize((FINAL_SIZE, FINAL_SIZE), Image.Resampling.LANCZOS)
    final_img.save(output_path, format="PNG", optimize=True)


def main() -> None:
    out_path = Path(__file__).resolve().parent / "entry.png"
    render_poster(out_path)


if __name__ == "__main__":
    main()
