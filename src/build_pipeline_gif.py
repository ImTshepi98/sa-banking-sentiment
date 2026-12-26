"""Generate a crisp, high-resolution animated pipeline GIF for the 100k project.

Supersampled at 2x resolution (2400x760) and downsampled to 1200x380 with LANCZOS
for razor-sharp text and vector icons on GitHub READMEs and high-DPI displays.

Output:
    docs/images/project_outline.gif
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_GIF = PROJECT_ROOT / "docs" / "images" / "project_outline.gif"

# 2x supersampling for crisp anti-aliasing
S = 2
W, H = 1200 * S, 380 * S

# Unified Navy + Teal + Slate palette matching .streamlit/config.toml
BG = (244, 247, 251)        # #F4F7FB
WHITE = (255, 255, 255)
NAVY = (20, 45, 78)         # #142D4E
SLATE_TEXT = (51, 78, 104)  # #334E68
MUTED = (90, 109, 130)      # #5A6D82
TEAL = (8, 127, 140)        # #087F8C
TEAL_MID = (43, 158, 171)   # #2B9EAB
TEAL_SOFT = (128, 198, 206) # #80C6CE
TEAL_TINT = (229, 243, 245) # #E5F3F5
BORDER = (212, 222, 232)    # #D4DEE8
SHADOW = (223, 231, 239)

STAGES = [
    ("01 COLLECT", "Google Play", "100k reviews", "20k / bank API", "play"),
    ("02 CLEAN & PII", "Python", "Redact & normalise", "Emails & phones", "code"),
    ("03 VALIDATE", "Audit Suite", "10 / 10 Checks", "Zero duplicates", "check"),
    ("04 SQL MODEL", "MySQL", "CTEs & Windows", "4 linked tables", "db"),
    ("05 ANALYSE", "Tone & Stats", "VADER | Kruskal", "Holm post-hoc", "stats"),
    ("06 VISUALISE", "Charts", "7 active figures", "Heatmaps & trends", "chart"),
    ("07 DELIVER", "App & Reports", "6-tab Streamlit", "PDF | PPTX | Docs", "app"),
]


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, int(size * S))
    return ImageFont.load_default()


FONT_HEADER = load_font(16, bold=True)
FONT_SUB = load_font(10.5, bold=False)
FONT_STEP = load_font(8.5, bold=True)
FONT_TITLE = load_font(11.5, bold=True)
FONT_DETAIL = load_font(9.5, bold=False)
FONT_DETAIL2 = load_font(8.5, bold=False)
FONT_FOOT = load_font(9, bold=False)


def draw_icon(draw: ImageDraw.ImageDraw, kind: str, cx: int, cy: int, active: bool) -> None:
    fg = TEAL if active else NAVY
    accent = TEAL_MID if active else TEAL
    r = 21 * S

    badge_bg = TEAL_TINT if active else (240, 244, 248)
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=badge_bg, outline=accent if active else BORDER, width=2 * S)

    if kind == "play":
        pts = [(cx - 6 * S, cy - 9 * S), (cx - 6 * S, cy + 9 * S), (cx + 10 * S, cy)]
        draw.polygon(pts, fill=fg)
    elif kind == "code":
        w = int(2.6 * S)
        draw.line([(cx - 9 * S, cy), (cx - 4 * S, cy - 6 * S)], fill=fg, width=w)
        draw.line([(cx - 9 * S, cy), (cx - 4 * S, cy + 6 * S)], fill=fg, width=w)
        draw.line([(cx + 9 * S, cy), (cx + 4 * S, cy - 6 * S)], fill=fg, width=w)
        draw.line([(cx + 9 * S, cy), (cx + 4 * S, cy + 6 * S)], fill=fg, width=w)
        draw.line([(cx - 2 * S, cy + 8 * S), (cx + 2 * S, cy - 8 * S)], fill=accent, width=w)
    elif kind == "check":
        w = int(3 * S)
        draw.line([(cx - 8 * S, cy + 1 * S), (cx - 2 * S, cy + 7 * S), (cx + 9 * S, cy - 6 * S)], fill=fg, width=w)
    elif kind == "db":
        draw.ellipse((cx - 10 * S, cy - 10 * S, cx + 10 * S, cy - 3 * S), fill=WHITE, outline=fg, width=2 * S)
        draw.arc((cx - 10 * S, cy - 3 * S, cx + 10 * S, cy + 4 * S), 0, 180, fill=fg, width=2 * S)
        draw.arc((cx - 10 * S, cy + 4 * S, cx + 10 * S, cy + 11 * S), 0, 180, fill=fg, width=2 * S)
        draw.line([(cx - 10 * S, cy - 6 * S), (cx - 10 * S, cy + 8 * S)], fill=fg, width=2 * S)
        draw.line([(cx + 10 * S, cy - 6 * S), (cx + 10 * S, cy + 8 * S)], fill=fg, width=2 * S)
    elif kind == "stats":
        draw.arc((cx - 11 * S, cy - 8 * S, cx + 11 * S, cy + 14 * S), 180, 360, fill=BORDER, width=3 * S)
        draw.arc((cx - 11 * S, cy - 8 * S, cx + 11 * S, cy + 14 * S), 240, 360, fill=fg, width=3 * S)
        draw.line([(cx, cy + 5 * S), (cx + 6 * S, cy - 4 * S)], fill=accent, width=3 * S)
        draw.ellipse((cx - 3 * S, cy + 2 * S, cx + 3 * S, cy + 8 * S), fill=NAVY)
    elif kind == "chart":
        draw.rectangle((cx - 10 * S, cy + 2 * S, cx - 5 * S, cy + 9 * S), fill=TEAL_SOFT)
        draw.rectangle((cx - 2.5 * S, cy - 4 * S, cx + 2.5 * S, cy + 9 * S), fill=TEAL_MID)
        draw.rectangle((cx + 5 * S, cy - 10 * S, cx + 10 * S, cy + 9 * S), fill=fg)
        draw.line([(cx - 12 * S, cy + 9 * S), (cx + 12 * S, cy + 9 * S)], fill=NAVY, width=2 * S)
    elif kind == "app":
        draw.rounded_rectangle((cx - 11 * S, cy - 8 * S, cx + 11 * S, cy + 8 * S), radius=3 * S, fill=WHITE, outline=fg, width=2 * S)
        draw.line([(cx - 11 * S, cy - 2 * S), (cx + 11 * S, cy - 2 * S)], fill=fg, width=2 * S)
        draw.rectangle((cx - 7 * S, cy + 1 * S, cx - 2 * S, cy + 5 * S), fill=accent)
        draw.rectangle((cx + 1 * S, cy + 1 * S, cx + 7 * S, cy + 5 * S), fill=TEAL_SOFT)


def render_frame(frame_idx: int, total_frames: int) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # Top accent bar
    draw.rectangle((0, 0, W, 6 * S), fill=TEAL)

    # Header
    draw.text((30 * S, 24 * S), "South African Mobile Banking: App Quality & Customer Feedback", font=FONT_HEADER, fill=NAVY)
    draw.text(
        (30 * S, 50 * S),
        "End-to-end 7-step workflow: 100,000 Google Play Store reviews (Banks A to E, 2020-11 to 2026-12) to launch guardrails",
        font=FONT_SUB,
        fill=MUTED,
    )

    # Card geometry for 7 balanced stages
    n = len(STAGES)
    margin_x = 30 * S
    gap = 20 * S
    card_w = (W - 2 * margin_x - (n - 1) * gap) // n
    card_h = 214 * S
    card_y = 92 * S

    progress = (frame_idx / total_frames) * n
    active_stage = int(progress) % n
    dot_frac = progress - math.floor(progress)

    # Connecting arrows
    arrow_y = card_y + card_h // 2
    for i in range(n - 1):
        x1 = margin_x + i * (card_w + gap) + card_w + 2 * S
        x2 = x1 + gap - 4 * S
        line_col = TEAL if i == active_stage else BORDER
        draw.line([(x1, arrow_y), (x2 - 4 * S, arrow_y)], fill=line_col, width=3 * S)
        draw.polygon(
            [(x2, arrow_y), (x2 - 7 * S, arrow_y - 4.5 * S), (x2 - 7 * S, arrow_y + 4.5 * S)],
            fill=line_col,
        )
        if i == active_stage:
            dx = int(x1 + (x2 - 5 * S - x1) * dot_frac)
            draw.ellipse((dx - 6 * S, arrow_y - 6 * S, dx + 6 * S, arrow_y + 6 * S), fill=TEAL_SOFT)
            draw.ellipse((dx - 3.5 * S, arrow_y - 3.5 * S, dx + 3.5 * S, arrow_y + 3.5 * S), fill=TEAL)

    # Stage cards
    for i, (step, title, detail1, detail2, icon_kind) in enumerate(STAGES):
        x = margin_x + i * (card_w + gap)
        is_active = i == active_stage
        lift = -5 * S if is_active else 0
        cy_top = card_y + lift

        draw.rounded_rectangle(
            (x + 2 * S, cy_top + 4 * S, x + card_w + 2 * S, cy_top + card_h + 4 * S),
            radius=11 * S,
            fill=SHADOW,
        )
        outline_col = TEAL if is_active else BORDER
        outline_w = 2 * S if is_active else 1 * S
        draw.rounded_rectangle(
            (x, cy_top, x + card_w, cy_top + card_h),
            radius=11 * S,
            fill=WHITE,
            outline=outline_col,
            width=outline_w,
        )
        stripe_col = TEAL if is_active else NAVY
        draw.rounded_rectangle((x, cy_top, x + card_w, cy_top + 7 * S), radius=11 * S, fill=stripe_col)
        draw.rectangle((x, cy_top + 4 * S, x + card_w, cy_top + 8 * S), fill=stripe_col)

        cx = x + card_w // 2
        draw.text((cx, cy_top + 28 * S), step, font=FONT_STEP, fill=TEAL if is_active else MUTED, anchor="mm")
        draw_icon(draw, icon_kind, cx, cy_top + 76 * S, active=is_active)
        draw.text((cx, cy_top + 130 * S), title, font=FONT_TITLE, fill=NAVY, anchor="mm")
        draw.text((cx, cy_top + 158 * S), detail1, font=FONT_DETAIL, fill=SLATE_TEXT, anchor="mm")
        draw.text((cx, cy_top + 181 * S), detail2, font=FONT_DETAIL2, fill=MUTED, anchor="mm")

    # Footer progress dots + summary
    foot_y = 342 * S
    draw.text(
        (30 * S, foot_y),
        "Anonymised cohorts (Banks A to E)  |  Shared overlap window: 2024-06 to 2026-12 (69,991 rows)  |  Directional Play Store signals",
        font=FONT_FOOT,
        fill=MUTED,
        anchor="lm",
    )
    for i in range(n):
        px = W - 30 * S - (n - 1 - i) * 16 * S
        r = 4.5 * S if i == active_stage else 3 * S
        col = TEAL if i == active_stage else BORDER
        draw.ellipse((px - r, foot_y - r, px + r, foot_y + r), fill=col)

    return img.resize((1200, 380), Image.Resampling.LANCZOS)


def main() -> None:
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    total_frames = 42  # 6 frames per stage across 7 stages
    frames = [render_frame(i, total_frames) for i in range(total_frames)]

    frames[0].save(
        str(OUT_GIF),
        save_all=True,
        append_images=frames[1:],
        duration=110,
        loop=0,
        optimize=True,
    )
    print(f"[OK] Saved crisp 7-step GIF: {OUT_GIF}")
    print(f"Size: {frames[0].size} | Frames: {len(frames)} | File: {OUT_GIF.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
