"""Build a 10-slide executive PPTX deck: SA Mobile Banking App Quality & Customer Feedback (100k reviews).

Usage:
    pip install python-pptx Pillow
    python src/build_presentation.py

Output:
    reports/sa_banking_benchmarking_deck.pptx
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


PROJECT_ROOT = Path(__file__).resolve().parent.parent
IMAGES_DIR = PROJECT_ROOT / "docs" / "images"
REPORTS_DIR = PROJECT_ROOT / "reports"
OUTPUT_PPTX = REPORTS_DIR / "sa_banking_benchmarking_deck.pptx"

# Cohesive premium banking palette
NAVY = RGBColor(0x14, 0x2D, 0x4E)
COBALT = RGBColor(0x24, 0x63, 0xB5)
TEAL = RGBColor(0x08, 0x7F, 0x8C)
TEAL_LIGHT = RGBColor(0xE0, 0xF1, 0xF3)
AMBER = RGBColor(0xA6, 0x6A, 0x12)
SLATE = RGBColor(0x3F, 0x58, 0x73)
BORDER = RGBColor(0xD8, 0xE1, 0xEB)
CANVAS = RGBColor(0xF4, 0xF7, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BODY = RGBColor(0x1E, 0x35, 0x52)

FONT_NAME = "Calibri"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
TOTAL_SLIDES = 10


def add_rect(slide, left, top, width, height, fill_color=None, line_color=None, line_pt=1.0):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    if fill_color is not None:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color is not None:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_pt)
    else:
        shape.line.fill.background()
    return shape


def add_textbox(slide, left, top, width, height, text="", font_size=12, bold=False, italic=False,
                color=NAVY, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT_NAME
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return tb


def add_bullets(slide, left, top, width, height, items, font_size=11.5, color=BODY, space_after=8):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.2
        if isinstance(item, tuple):
            lead, body = item
            r1 = p.add_run()
            r1.text = f"{lead}: "
            r1.font.name = FONT_NAME
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = NAVY
            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT_NAME
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = f"•  {item}"
            r.font.name = FONT_NAME
            r.font.size = Pt(font_size)
            r.font.color.rgb = color
    return tb


def add_image_fit(slide, image_path: Path, box_left, box_top, box_width, box_height):
    with Image.open(image_path) as im:
        img_w, img_h = im.size
    ratio = img_w / img_h
    box_ratio = box_width / box_height
    if ratio > box_ratio:
        draw_w = box_width
        draw_h = box_width / ratio
    else:
        draw_h = box_height
        draw_w = box_height * ratio
    left = box_left + (box_width - draw_w) / 2
    top = box_top + (box_height - draw_h) / 2
    return slide.shapes.add_picture(str(image_path), left, top, width=draw_w, height=draw_h)


def add_chrome(slide, title: str, kicker: str, slide_num: int):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = CANVAS
    add_rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(0.10), fill_color=TEAL)
    add_textbox(slide, Inches(0.62), Inches(0.24), Inches(11.0), Inches(0.28),
                kicker.upper(), font_size=9.5, bold=True, color=TEAL)
    add_textbox(slide, Inches(0.62), Inches(0.50), Inches(12.1), Inches(0.56),
                title, font_size=23.5, bold=True, color=NAVY)
    add_rect(slide, Inches(0.62), Inches(1.12), Inches(12.09), Inches(0.02), fill_color=BORDER)
    add_textbox(
        slide, Inches(0.62), Inches(7.09), Inches(10.0), Inches(0.28),
        "SA Mobile Banking: App Quality & Customer Feedback (100,000 Reviews)  |  Unnamed bank groups A to E",
        font_size=8.5, color=SLATE,
    )
    add_textbox(slide, Inches(11.5), Inches(7.09), Inches(1.21), Inches(0.28),
                f"{slide_num} / {TOTAL_SLIDES}", font_size=8.5, bold=True, color=NAVY, align=PP_ALIGN.RIGHT)


def add_kpi(slide, left, top, width, height, label: str, value: str, sub: str, accent=TEAL):
    add_rect(slide, left, top, width, height, fill_color=WHITE, line_color=BORDER, line_pt=0.75)
    add_rect(slide, left, top, width, Inches(0.07), fill_color=accent)
    add_textbox(slide, left + Inches(0.16), top + Inches(0.15), width - Inches(0.28), Inches(0.26),
                label.upper(), font_size=8.5, bold=True, color=SLATE)
    add_textbox(slide, left + Inches(0.16), top + Inches(0.41), width - Inches(0.28), Inches(0.44),
                value, font_size=22, bold=True, color=NAVY)
    add_textbox(slide, left + Inches(0.16), top + Inches(0.86), width - Inches(0.28), Inches(0.28),
                sub, font_size=9, color=SLATE)


def add_card(slide, left, top, width, height, kicker: str, title: str, body: str, accent=NAVY):
    add_rect(slide, left, top, width, height, fill_color=WHITE, line_color=BORDER, line_pt=0.75)
    add_rect(slide, left, top, width, Inches(0.07), fill_color=accent)
    add_textbox(slide, left + Inches(0.18), top + Inches(0.16), width - Inches(0.32), Inches(0.25),
                kicker.upper(), font_size=8.5, bold=True, color=accent)
    add_textbox(slide, left + Inches(0.18), top + Inches(0.42), width - Inches(0.32), Inches(0.40),
                title, font_size=13, bold=True, color=NAVY)
    add_textbox(slide, left + Inches(0.18), top + Inches(0.86), width - Inches(0.32), height - Inches(0.98),
                body, font_size=10.3, color=BODY)


def notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


def build_deck() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    examples = json.loads((REPORTS_DIR / "example_reviews_100k.json").read_text(encoding="utf-8"))

    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]

    # SLIDE 1: COVER
    s1 = prs.slides.add_slide(blank)
    add_rect(s1, Inches(0), Inches(0), SLIDE_W, SLIDE_H, fill_color=NAVY)
    add_rect(s1, Inches(0), Inches(0), Inches(0.26), SLIDE_H, fill_color=TEAL)
    add_rect(s1, Inches(0.26), Inches(5.38), SLIDE_W - Inches(0.26), Inches(0.03), fill_color=COBALT)
    add_textbox(s1, Inches(0.95), Inches(1.42), Inches(10.8), Inches(0.36),
                "ANALYST FINDINGS REPORT FOR STAKEHOLDERS", font_size=12, bold=True, color=RGBColor(0x8B, 0xB9, 0xD8))
    add_textbox(s1, Inches(0.95), Inches(1.92), Inches(11.4), Inches(1.85),
                "South African Mobile Banking:\nApp Quality & Customer Feedback", font_size=42, bold=True, color=WHITE)
    add_textbox(s1, Inches(0.95), Inches(3.92), Inches(10.6), Inches(0.92),
                "Comparing 100,000 Google Play Store reviews (20,000 per unnamed bank group, 2020 to 2026)\n"
                "to spot troubled updates, uncover hidden complaints, and guide practical improvements.",
                font_size=17.5, color=BORDER)
    for i, (k, v) in enumerate([
        ("REVIEWS ANALYSED", "100,000 unique (20,000 per bank)"),
        ("SHARED COMPARISON PERIOD", "June 2024 to December 2026"),
        ("PREPARED BY", "Tshepiso Promise Lewele"),
    ]):
        x = Inches(0.95 + i * 3.92)
        add_textbox(s1, x, Inches(5.72), Inches(3.6), Inches(0.26), k, font_size=9.5, bold=True, color=RGBColor(0x8B, 0xB9, 0xD8))
        add_textbox(s1, x, Inches(6.02), Inches(3.6), Inches(0.42), v, font_size=13, color=WHITE)
    notes(s1, "Executive opening. Clarify that Banks A to E are unnamed groups and public reviews show directional feedback, not market share.")

    # SLIDE 2: EXECUTIVE SUMMARY
    s2 = prs.slides.add_slide(blank)
    add_chrome(s2, "Bank E Leads Clearly; Troubled Updates Drive Most 1-Star Risk", "01  |  Executive Summary", 2)
    add_kpi(s2, Inches(0.62), Inches(1.42), Inches(2.85), Inches(1.24), "Unique Reviews", "100,000", "20,000 per bank (A to E)", NAVY)
    add_kpi(s2, Inches(3.70), Inches(1.42), Inches(2.85), Inches(1.24), "Leading Bank", "Bank E: 4.62", "Only 5.4% 1-star ratings", TEAL)
    add_kpi(s2, Inches(6.78), Inches(1.42), Inches(2.85), Inches(1.24), "Low Ratings (<= 2)", "20.1%", "20,132 unhappy ratings", AMBER)
    add_kpi(s2, Inches(9.86), Inches(1.42), Inches(2.85), Inches(1.24), "Mismatched Reviews", "6,522 (6.5%)", "2,280 hidden in 4 to 5 stars", COBALT)

    add_card(s2, Inches(0.62), Inches(3.00), Inches(3.84), Inches(2.55), "Headline 1", "Sample size flipped the leader",
             "With 500 recent reviews per bank, Bank A led (4.22). At 20,000 per bank, Bank E leads clearly (4.62 overall, 4.63 in the shared 2024 to 2026 period).", NAVY)
    add_card(s2, Inches(4.74), Inches(3.00), Inches(3.84), Inches(2.55), "Headline 2", "Updates & sign-in break together",
             "Stability and update issues dominate negative feedback. In 1,316 low-rated reviews, customers reported BOTH update trouble and card/sign-in trouble in the same message.", COBALT)
    add_card(s2, Inches(8.86), Inches(3.00), Inches(3.85), Inches(2.55), "Headline 3", "Star averages hide real issues",
             "2,280 reviews give 4 or 5 stars while describing bad service or broken features. Reading mismatched feedback weekly catches issues before ratings drop.", TEAL)

    add_rect(s2, Inches(0.62), Inches(5.82), Inches(12.09), Inches(0.95), fill_color=TEAL_LIGHT, line_color=TEAL, line_pt=0.6)
    add_textbox(s2, Inches(0.84), Inches(5.96), Inches(11.65), Inches(0.68),
                "Key Decision: Roll out app updates gradually (5% -> 25% -> 100%) with fast rollback, harden sign-in and security codes, "
                "and check mismatched reviews every week. Together, these steps target 4.50+ average stars and 10% or fewer low ratings.",
                font_size=12, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE)
    notes(s2, "60-second summary for busy stakeholders. Every finding links directly to a clear action on Slide 10.")

    # SLIDE 3: SCOPE & DATA QUALITY
    s3 = prs.slides.add_slide(blank)
    add_chrome(s3, "Built on Verified, Clean Data With All 10 Quality Checks Passed", "02  |  Data & Quality Assurance", 3)
    add_rect(s3, Inches(0.62), Inches(1.42), Inches(5.86), Inches(5.26), fill_color=WHITE, line_color=BORDER, line_pt=0.75)
    add_textbox(s3, Inches(0.88), Inches(1.64), Inches(5.30), Inches(0.36), "How the Data Was Collected & Cleaned", font_size=15, bold=True, color=NAVY)
    add_bullets(s3, Inches(0.88), Inches(2.12), Inches(5.30), Inches(4.20), [
        ("Public Play Store source", "Collected in safe, paused sessions of 2,500 reviews (500 per bank) with polite delays and resume checkpoints."),
        ("Zero duplicates", "Checked every review against both its hashed unique ID and its wording fingerprint across the entire dataset."),
        ("Privacy protected", "Emails and South African phone numbers were automatically scrubbed; banks are unnamed (A to E)."),
        ("Structured storage", "Organised across four connected database tables (banks, reviews, tone scores, and complaint topics) with zero orphan rows."),
        ("Honest limits", "Public reviews reflect people who chose to post feedback, not market share or every active customer."),
    ], font_size=11.4, space_after=11)

    add_rect(s3, Inches(6.85), Inches(1.42), Inches(5.86), Inches(5.26), fill_color=WHITE, line_color=BORDER, line_pt=0.75)
    add_textbox(s3, Inches(7.11), Inches(1.64), Inches(5.30), Inches(0.36), "Automated Quality Audit: 10 / 10 Passed", font_size=15, bold=True, color=TEAL)
    checks = [
        ("Raw & cleaned row counts", "Exactly 100,000 rows"),
        ("Unique review identifiers", "100,000 unique (0 repeats)"),
        ("Balanced bank coverage", "Exactly 20,000 per bank"),
        ("Valid star ratings", "All strictly 1 to 5 (0 missing)"),
        ("Complete key fields", "0 missing bank, date, or ID"),
        ("Complete tone scores", "All between -1.0 and +1.0"),
        ("Personal details removed", "0 emails, 0 SA phone numbers"),
    ]
    for i, (k, v) in enumerate(checks):
        y = Inches(2.18 + i * 0.60)
        add_rect(s3, Inches(7.11), y, Inches(5.32), Inches(0.49), fill_color=CANVAS, line_color=BORDER, line_pt=0.5)
        add_textbox(s3, Inches(7.24), y + Inches(0.05), Inches(2.55), Inches(0.38), f"✓  {k}", font_size=10.5, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s3, Inches(9.82), y + Inches(0.05), Inches(2.48), Inches(0.38), v, font_size=10.2, color=TEAL, bold=True, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)
    notes(s3, "Reassure stakeholders on data trustworthiness before sharing rankings. All 10 automated checks in src/validate_pipeline.py passed.")

    # SLIDE 4: WHY 100K CHANGED THE RANKING
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4, "Scaling From 2,500 to 100,000 Reviews Reversed the Top Bank", "03  |  Why Sample Size Matters", 4)
    add_rect(s4, Inches(0.62), Inches(1.40), Inches(12.09), Inches(4.15), fill_color=WHITE, line_color=BORDER, line_pt=0.75)
    add_image_fit(s4, IMAGES_DIR / "19-100k-slope-2500-vs-100k.png", Inches(0.78), Inches(1.52), Inches(11.77), Inches(3.91))
    add_card(s4, Inches(0.62), Inches(5.72), Inches(3.84), Inches(1.18), "Full 100k Leader", "Bank E: 4.62 / 5", "Only 6.5% low ratings across 20,000 reviews.", NAVY)
    add_card(s4, Inches(4.74), Inches(5.72), Inches(3.84), Inches(1.18), "Strong Runner-Up", "Bank A: 4.33 / 5", "Consistent in both full and recent periods.", COBALT)
    add_card(s4, Inches(8.86), Inches(5.72), Inches(3.85), Inches(1.18), "Recent Recovery", "Bank C: 3.79 → 4.05", "Stronger in June 2024 to December 2026.", TEAL)
    notes(s4, "Explain why expanding from 500 to 20,000 reviews per bank prevented the wrong benchmark choice.")

    # SLIDE 5: BENCHMARKS & POLARISATION
    s5 = prs.slides.add_slide(blank)
    add_chrome(s5, "Nearly 1 in 4 Reviews for Banks B, C, and D Is a 1-Star Rating", "04  |  Rating Polarisation", 5)
    add_rect(s5, Inches(0.62), Inches(1.40), Inches(12.09), Inches(3.82), fill_color=WHITE, line_color=BORDER, line_pt=0.75)
    add_image_fit(s5, IMAGES_DIR / "17-100k-diverging-ratings.png", Inches(0.78), Inches(1.52), Inches(11.77), Inches(3.58))
    add_rect(s5, Inches(0.62), Inches(5.42), Inches(12.09), Inches(1.36), fill_color=WHITE, line_color=BORDER, line_pt=0.75)
    add_rect(s5, Inches(0.62), Inches(5.42), Inches(0.09), Inches(1.36), fill_color=TEAL)
    add_bullets(s5, Inches(0.86), Inches(5.54), Inches(11.6), Inches(1.14), [
        ("Sharp divide across banks", "Bank E sees only 5.4% 1-star ratings (82.8% 5-star), while Banks B, C, and D see 21.8% to 23.0% 1-star ratings."),
        ("Confirmed statistical separation", "9 of 10 bank pairs differ meaningfully after statistical testing; only Bank C vs. Bank D (p = 0.926) are tied at the bottom."),
    ], font_size=11.6, space_after=8)
    notes(s5, "Highlight the diverging bar centred on 3 stars: banking reviews are polarised (mostly 5-star or 1-star).")

    # SLIDE 6: TRENDS IN SHARED PERIOD
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, "Shared 5-Bank Period Confirms Bank E Consistency & Bank C Gains", "05  |  Trends (2024-06 to 2026-12)", 6)
    add_rect(s6, Inches(0.62), Inches(1.40), Inches(12.09), Inches(4.06), fill_color=WHITE, line_color=BORDER, line_pt=0.75)
    add_image_fit(s6, IMAGES_DIR / "15-100k-overlap-trends.png", Inches(0.78), Inches(1.52), Inches(11.77), Inches(3.82))
    add_card(s6, Inches(0.62), Inches(5.64), Inches(3.84), Inches(1.22), "Why this period?", "Apples-to-apples view", "All five banks have active reviews in every month (69,991 reviews total).", NAVY)
    add_card(s6, Inches(4.74), Inches(5.64), Inches(3.84), Inches(1.22), "Most consistent", "Bank E holds ~4.63", "Stays below 10% low ratings month after month.", TEAL)
    add_card(s6, Inches(8.86), Inches(5.64), Inches(3.85), Inches(1.22), "Needs attention", "Bank D at 3.65", "30.8% low ratings inside the most recent shared period.", AMBER)
    notes(s6, "Slower-velocity apps stretch back to 2020, while Bank B only reaches June 2024. Comparing inside the shared period keeps trends fair.")

    # SLIDE 7: FRICTION & FLAGGED APP VERSIONS
    s7 = prs.slides.add_slide(blank)
    add_chrome(s7, "Specific App Updates Spike Low Ratings Above 60% to 69%", "06  |  Complaints & App Updates", 7)
    add_rect(s7, Inches(0.62), Inches(1.40), Inches(12.09), Inches(4.10), fill_color=WHITE, line_color=BORDER, line_pt=0.75)
    add_image_fit(s7, IMAGES_DIR / "16-100k-friction-and-releases.png", Inches(0.78), Inches(1.52), Inches(11.77), Inches(3.86))
    add_card(s7, Inches(0.62), Inches(5.68), Inches(3.84), Inches(1.18), "Top complaint area", "Stability & Updates", "Bank B (2,237 negative) and Bank D (2,120) vs. only 486 for Bank E.", NAVY)
    add_card(s7, Inches(4.74), Inches(5.68), Inches(3.84), Inches(1.18), "Worst releases", "60% to 69% low ratings", "Bank C v3.39.2 (68.6%), Bank B v3.1.5 (68.3%), v3.1.7 (67.3%).", COBALT)
    add_card(s7, Inches(8.86), Inches(5.68), Inches(3.85), Inches(1.18), "Cards & Security", "Bank C highest (974)", "6.5 times more negative tags than Bank E (149).", AMBER)
    notes(s7, "Emphasise how version-level tracking lets engineering teams roll back one bad build immediately rather than waiting for monthly averages to fall.")

    # SLIDE 8: OVERLAPPING COMPLAINTS
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, "Updates & Sign-In Problems Happen Together in 1,316 Reviews", "07  |  Compound Failures", 8)
    add_rect(s8, Inches(0.62), Inches(1.40), Inches(7.40), Inches(5.26), fill_color=WHITE, line_color=BORDER, line_pt=0.75)
    add_image_fit(s8, IMAGES_DIR / "20-100k-complaint-cooccurrence.png", Inches(0.78), Inches(1.54), Inches(7.08), Inches(4.98))
    add_rect(s8, Inches(8.30), Inches(1.40), Inches(4.41), Inches(5.26), fill_color=WHITE, line_color=BORDER, line_pt=0.75)
    add_textbox(s8, Inches(8.54), Inches(1.66), Inches(3.92), Inches(0.36), "Why This Matters", font_size=15, bold=True, color=NAVY)
    add_bullets(s8, Inches(8.54), Inches(2.14), Inches(3.92), Inches(4.20), [
        ("1,316 compound failures", "Stability & Updates and Cards & Security appear together inside the same 1- or 2-star review."),
        ("486 update + usability hits", "Broken releases also coincide with hard-to-use layouts and confusing flows."),
        ("376 security + usability hits", "Sign-in and card steps add friction when error messages are unclear."),
        ("Action for engineering", "Test sign-in, security codes, and card controls together before releasing any app update."),
    ], font_size=11.4, space_after=13)
    notes(s8, "Single-category counts miss the compound pain when an update breaks authentication.")

    # SLIDE 9: MISMATCHED REVIEWS & REAL VOICES
    s9 = prs.slides.add_slide(blank)
    add_chrome(s9, "6,522 Reviews Show Gaps Between Stars and Written Wording", "08  |  Real Customer Voices", 9)
    add_rect(s9, Inches(0.62), Inches(1.40), Inches(6.95), Inches(5.26), fill_color=WHITE, line_color=BORDER, line_pt=0.75)
    add_image_fit(s9, IMAGES_DIR / "18-100k-rating-vs-tone-matrix.png", Inches(0.76), Inches(1.54), Inches(6.67), Inches(4.98))

    # 3 real anonymised example review cards on right
    ex_specs = [
        ("Hidden complaint in 5 stars", examples["hidden_bug"], AMBER),
        ("Positive words, 1-star rating", examples["positive_low_star"], COBALT),
        (f"Most upvoted ({examples['clear_stability']['thumbs_up']:,} votes)", examples["clear_stability"], TEAL),
    ]
    for i, (kicker, ex, col) in enumerate(ex_specs):
        y = Inches(1.40 + i * 1.80)
        add_card(
            s9, Inches(7.84), y, Inches(4.87), Inches(1.66),
            kicker,
            f"{ex['bank_label']}  |  {ex['review_month_ym']}  |  v{ex['app_version']}",
            f"“{ex['text'][:155]}”",
            col,
        )
    notes(s9, "Real anonymised examples immediately show why teams cannot rely on star averages alone. Note the most-upvoted complaint earned 4,358 helpful votes.")

    # SLIDE 10: ACTION PLAN & NEXT STEPS
    s10 = prs.slides.add_slide(blank)
    add_chrome(s10, "Four Clear Actions to Raise App Quality and Protect Trust", "09  |  Recommended Action Plan", 10)
    plan = [
        ("1. HIGH PRIORITY  |  MOBILE ENGINEERING", NAVY, "Release Updates Gradually & Catch Bad Builds Fast",
         "Roll out updates in stages (5% -> 25% -> 100%), watch low ratings by app version daily, and keep a fast undo plan.\n\nSuggested goal: App stays open 99.5%+; undo bad updates in under 30 minutes; low ratings 10% or less."),
        ("2. HIGH PRIORITY  |  SECURITY & CARDS TEAM", COBALT, "Make Sign-In, Security Codes & Cards Rock Solid",
         "Add backup delivery for security codes, clearer error messages, and self-service card freeze and limits.\n\nSuggested goal: Payment success 99.8%+; sign-in failures under 1%."),
        ("3. MEDIUM PRIORITY  |  CUSTOMER SUPPORT", AMBER, "Read Mismatched Feedback Every Week",
         "Check high-star reviews with negative wording weekly (2,280 flagged) and complete the 200-review manual check sample.\n\nSuggested goal: Check 100% of weekly flagged reviews within 5 business days; rate 5% or less."),
        ("4. ONGOING  |  PRODUCT & LEADERSHIP", TEAL, "Close the Gap With the Leading Bank",
         "Aim to match Bank A (4.33) first, then build toward Bank E (4.62) by keeping updates steady and limiting unwanted promotional alerts.\n\nSuggested goal: Average rating 4.50+; notification turn-off rate under 10%."),
    ]
    coords = [(Inches(0.62), Inches(1.42)), (Inches(6.82), Inches(1.42)), (Inches(0.62), Inches(4.02)), (Inches(6.82), Inches(4.02))]
    for (kicker, col, title, body), (x, y) in zip(plan, coords):
        add_card(s10, x, y, Inches(5.89), Inches(2.38), kicker, title, body, col)

    add_rect(s10, Inches(0.62), Inches(6.58), Inches(12.09), Inches(0.40), fill_color=TEAL_LIGHT, line_color=TEAL, line_pt=0.6)
    add_textbox(s10, Inches(0.80), Inches(6.62), Inches(11.73), Inches(0.32),
                "Explore live: streamlit_app.py (6 plain-English tabs)  |  Full method & tests: docs/METHODOLOGY.md  |  Schema: docs/DATA_DICTIONARY.md",
                font_size=9.5, bold=True, color=NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    notes(s10, "Close with clear owners and measurable suggested goals. Remind stakeholders that targets are recommendations based on peer results.")

    prs.save(str(OUTPUT_PPTX))
    print(f"[OK] Saved 10-slide PPTX deck: {OUTPUT_PPTX} ({OUTPUT_PPTX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_deck()
