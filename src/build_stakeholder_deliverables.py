"""Compile both final executive deliverables from verified 100k project data:
    1. reports/stakeholder_presentation.pptx  (14-slide executive PowerPoint deck)
    2. reports/report_findings.html           (comprehensive 10-section HTML report)
    3. reports/report_findings.pdf            (rendered via WeasyPrint or headless Edge/Chrome)

Usage:
    python src/build_stakeholder_deliverables.py
"""

from __future__ import annotations

import base64
import json
import shutil
import subprocess
import tempfile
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
PPTX_OUT = REPORTS_DIR / "stakeholder_presentation.pptx"
HTML_OUT = REPORTS_DIR / "report_findings.html"
PDF_OUT = REPORTS_DIR / "report_findings.pdf"

# Cohesive corporate financial-services palette
NAVY = RGBColor(0x14, 0x2D, 0x4E)
COBALT = RGBColor(0x24, 0x63, 0xB5)
TEAL = RGBColor(0x08, 0x7F, 0x8C)
TEAL_LIGHT = RGBColor(0xE0, 0xF1, 0xF3)
AMBER = RGBColor(0xA6, 0x6A, 0x12)
SLATE = RGBColor(0x3F, 0x58, 0x73)
BODY = RGBColor(0x1E, 0x35, 0x52)
BORDER = RGBColor(0xD8, 0xE1, 0xEB)
CANVAS = RGBColor(0xF4, 0xF7, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Calibri"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
TOTAL_SLIDES = 14
REPORT_DATE = "26 December 2026"
AUTHOR = "Tshepiso Promise Lewele"


def img_uri(filename: str) -> str:
    return "data:image/png;base64," + base64.b64encode((IMAGES_DIR / filename).read_bytes()).decode("ascii")


def rect(slide, left, top, width, height, fill=None, line=None, line_pt=0.8):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    if fill is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    else:
        sh.fill.background()
    if line is not None:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    return sh


def txt(slide, left, top, width, height, text="", size=11.5, bold=False, italic=False,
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
    p.line_spacing = 1.15
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def bullets(slide, left, top, width, height, items, size=11.2, space_after=8):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.18
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = f"{lead}: "
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = NAVY
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT
            r2.font.size = Pt(size)
            r2.font.color.rgb = BODY
        else:
            r = p.add_run()
            r.text = f"•  {item}"
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.color.rgb = BODY
    return tb


def fit_img(slide, filename: str, left, top, width, height):
    path = IMAGES_DIR / filename
    with Image.open(path) as im:
        iw, ih = im.size
    r = iw / ih
    br = width / height
    if r > br:
        dw, dh = width, width / r
    else:
        dh, dw = height, height * r
    return slide.shapes.add_picture(str(path), left + (width - dw) / 2, top + (height - dh) / 2, width=dw, height=dh)


def chrome(slide, title: str, kicker: str, num: int):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = CANVAS
    rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(0.10), fill=TEAL)
    txt(slide, Inches(0.60), Inches(0.24), Inches(11.0), Inches(0.26), kicker.upper(), size=9.2, bold=True, color=TEAL)
    txt(slide, Inches(0.60), Inches(0.49), Inches(12.13), Inches(0.54), title, size=22.5, bold=True, color=NAVY)
    rect(slide, Inches(0.60), Inches(1.10), Inches(12.13), Inches(0.018), fill=BORDER)
    txt(slide, Inches(0.60), Inches(7.09), Inches(10.2), Inches(0.28),
        f"South African Mobile Banking: App Quality & Customer Feedback  |  {REPORT_DATE}  |  Unnamed bank groups A to E",
        size=8.3, color=SLATE)
    txt(slide, Inches(11.55), Inches(7.09), Inches(1.18), Inches(0.28),
        f"{num} / {TOTAL_SLIDES}", size=8.3, bold=True, color=NAVY, align=PP_ALIGN.RIGHT)


def kpi(slide, left, top, w, h, label: str, val: str, sub: str, accent=TEAL):
    rect(slide, left, top, w, h, fill=WHITE, line=BORDER, line_pt=0.75)
    rect(slide, left, top, w, Inches(0.07), fill=accent)
    txt(slide, left + Inches(0.16), top + Inches(0.15), w - Inches(0.28), Inches(0.25), label.upper(), size=8.2, bold=True, color=SLATE)
    txt(slide, left + Inches(0.16), top + Inches(0.40), w - Inches(0.28), Inches(0.44), val, size=21.5, bold=True, color=NAVY)
    txt(slide, left + Inches(0.16), top + Inches(0.86), w - Inches(0.28), Inches(0.28), sub, size=8.8, color=SLATE)


def card(slide, left, top, w, h, kicker: str, title: str, body: str, accent=NAVY, title_size=12.5, body_size=10.0):
    rect(slide, left, top, w, h, fill=WHITE, line=BORDER, line_pt=0.75)
    rect(slide, left, top, w, Inches(0.07), fill=accent)
    txt(slide, left + Inches(0.17), top + Inches(0.15), w - Inches(0.32), Inches(0.24), kicker.upper(), size=8.0, bold=True, color=accent)
    txt(slide, left + Inches(0.17), top + Inches(0.40), w - Inches(0.32), Inches(0.42), title, size=title_size, bold=True, color=NAVY)
    txt(slide, left + Inches(0.17), top + Inches(0.85), w - Inches(0.32), h - Inches(0.95), body, size=body_size, color=BODY)


def note(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


def build_pptx(examples: dict) -> None:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]

    # 1. TITLE SLIDE
    s = prs.slides.add_slide(blank)
    rect(s, Inches(0), Inches(0), SLIDE_W, SLIDE_H, fill=NAVY)
    rect(s, Inches(0), Inches(0), Inches(0.26), SLIDE_H, fill=TEAL)
    rect(s, Inches(0.26), Inches(5.36), SLIDE_W - Inches(0.26), Inches(0.03), fill=COBALT)
    txt(s, Inches(0.95), Inches(1.42), Inches(10.8), Inches(0.34),
        "STAKEHOLDER PRESENTATION  |  EXECUTIVE BRIEFING", size=11.5, bold=True, color=RGBColor(0x8B, 0xB9, 0xD8))
    txt(s, Inches(0.95), Inches(1.92), Inches(11.4), Inches(1.80),
        "South African Mobile Banking:\nApp Quality & Customer Feedback", size=42, bold=True, color=WHITE)
    txt(s, Inches(0.95), Inches(3.86), Inches(10.6), Inches(0.90),
        "Turning 100,000 Google Play Store reviews (20,000 per unnamed bank group, A to E)\n"
        "into early release warnings, clearer priorities, and stronger customer trust.",
        size=17.5, color=BORDER)
    for i, (k, v) in enumerate([
        ("ANALYST", AUTHOR),
        ("REPORTING DATE", REPORT_DATE),
        ("DATASET", "100,000 unique reviews (Nov 2020 to Dec 2026)"),
    ]):
        x = Inches(0.95 + i * 3.92)
        txt(s, x, Inches(5.70), Inches(3.6), Inches(0.26), k, size=9.2, bold=True, color=RGBColor(0x8B, 0xB9, 0xD8))
        txt(s, x, Inches(6.00), Inches(3.8), Inches(0.42), v, size=12.8, color=WHITE)
    note(s, "Title slide. Note that Banks A to E are unnamed analytical groups and public reviews provide directional signals, not market share.")

    # 2. EXECUTIVE SUMMARY
    s = prs.slides.add_slide(blank)
    chrome(s, "Bank E Leads Clearly; Troubled Updates Drive Most 1-Star Risk", "Executive Summary", 2)
    kpi(s, Inches(0.60), Inches(1.38), Inches(2.86), Inches(1.22), "Unique Reviews", "100,000", "20,000 per bank (A to E)", NAVY)
    kpi(s, Inches(3.69), Inches(1.38), Inches(2.86), Inches(1.22), "Top Benchmark", "Bank E: 4.62", "Only 5.35% 1-star ratings", TEAL)
    kpi(s, Inches(6.78), Inches(1.38), Inches(2.86), Inches(1.22), "Low Ratings (<= 2)", "20.13%", "20,132 unhappy ratings", AMBER)
    kpi(s, Inches(9.87), Inches(1.38), Inches(2.86), Inches(1.22), "Mismatched Reviews", "6,522 (6.52%)", "2,280 hidden in 4 to 5 stars", COBALT)

    card(s, Inches(0.60), Inches(2.90), Inches(3.86), Inches(2.58), "Problem", "Updates hurt ratings before teams react",
         "When mobile app updates break sign-in, security codes, or stability, unhappy reviews surge immediately. Star averages alone react too slowly and miss complaints written inside high ratings.", NAVY)
    card(s, Inches(4.73), Inches(2.90), Inches(3.86), Inches(2.58), "Key Findings", "Clear gap between leaders & peers",
         "Bank E leads steadily (4.62 overall, 4.63 recent). Banks B, C, and D see 1 in 4 reviews at 1 star (21.8% to 23.0%), worst updates hit 60% to 69% low ratings, and 1,316 reviews combine update and security issues.", COBALT)
    card(s, Inches(8.87), Inches(2.90), Inches(3.86), Inches(2.58), "Recommended Actions", "Four practical steps to protect trust",
         "Roll out updates in stages with fast rollback, harden sign-in and security codes, check mismatched reviews weekly, and monitor progress against a 4.50+ rating and 10% low-rating target.", TEAL)

    rect(s, Inches(0.60), Inches(5.76), Inches(12.13), Inches(0.98), fill=TEAL_LIGHT, line=TEAL, line_pt=0.6)
    txt(s, Inches(0.84), Inches(5.90), Inches(11.65), Inches(0.70),
        "Core Takeaway: Larger data reversed the initial ranking (Bank A led at 2,500; Bank E leads decisively at 100,000). "
        "Actionable tracking focuses on low-rating share by app version, compound stability + security issues, and weekly review of mismatched comments.",
        size=11.6, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE)
    note(s, "One-minute overview for leadership covering the problem, main findings, and recommended actions.")

    # 3. BUSINESS CONTEXT
    s = prs.slides.add_slide(blank)
    chrome(s, "Why App Quality and Customer Feedback Matter for Banking Teams", "Business Context", 3)
    rect(s, Inches(0.60), Inches(1.40), Inches(5.88), Inches(5.28), fill=WHITE, line=BORDER, line_pt=0.75)
    txt(s, Inches(0.86), Inches(1.64), Inches(5.36), Inches(0.36), "Background & Motivation", size=15, bold=True, color=NAVY)
    bullets(s, Inches(0.86), Inches(2.14), Inches(5.36), Inches(4.20), [
        ("The app is the primary branch", "Everyday tasks such as checking balances, paying bills, and confirming cards happen inside the mobile app."),
        ("Visible reputational risk", "Public Play Store ratings and comments shape customer trust and new app downloads in real time."),
        ("Hidden support pressure", "Broken releases trigger avoidable calls and complaints across customer support desks."),
        ("Objective of this review", "Turn 100,000 public reviews into an objective peer benchmark, early warning signals, and clear improvement priorities."),
    ], size=11.5, space_after=13)

    rect(s, Inches(6.85), Inches(1.40), Inches(5.88), Inches(5.28), fill=WHITE, line=BORDER, line_pt=0.75)
    txt(s, Inches(7.11), Inches(1.64), Inches(5.36), Inches(0.36), "Key Business Questions Answered", size=15, bold=True, color=TEAL)
    for i, q in enumerate([
        ("1. Peer benchmark", "Which bank sets the quality bar, and are differences real or chance?"),
        ("2. Rating polarisation", "Are unhappy customers an isolated group or a recurring pattern?"),
        ("3. Release risk", "Which app versions and complaint areas drive the most low ratings?"),
        ("4. Hidden complaints", "How often do written comments disagree with star ratings?"),
        ("5. Priority actions", "Where should engineering, security, and support focus first?"),
    ]):
        y = Inches(2.18 + i * 0.84)
        rect(s, Inches(7.11), y, Inches(5.34), Inches(0.70), fill=CANVAS, line=BORDER, line_pt=0.5)
        txt(s, Inches(7.28), y + Inches(0.08), Inches(5.00), Inches(0.24), q[0].upper(), size=8.5, bold=True, color=TEAL)
        txt(s, Inches(7.28), y + Inches(0.31), Inches(5.00), Inches(0.34), q[1], size=10.6, color=NAVY)
    note(s, "Frames why leadership commissioned this analysis and links every subsequent slide directly back to these five questions.")

    # 4. DATA OVERVIEW
    s = prs.slides.add_slide(blank)
    chrome(s, "100,000 Verified Play Store Reviews With All 10 Quality Checks Passed", "Data Overview & Limitations", 4)
    kpi(s, Inches(0.60), Inches(1.38), Inches(2.86), Inches(1.18), "Total Reviews", "100,000", "20,000 per bank (A to E)", NAVY)
    kpi(s, Inches(3.69), Inches(1.38), Inches(2.86), Inches(1.18), "Date Coverage", "2020 to 2026", "Nov 2020 to Dec 2026", COBALT)
    kpi(s, Inches(6.78), Inches(1.38), Inches(2.86), Inches(1.18), "Missing App Version", "12,087", "Labelled 'Unknown' (12.1%)", SLATE)
    kpi(s, Inches(9.87), Inches(1.38), Inches(2.86), Inches(1.18), "Empty Comments", "23", "Retained for rating counts", TEAL)

    rect(s, Inches(0.60), Inches(2.84), Inches(5.88), Inches(3.88), fill=WHITE, line=BORDER, line_pt=0.75)
    txt(s, Inches(0.86), Inches(3.04), Inches(5.36), Inches(0.34), "Quality & Privacy Checks (10 / 10 Passed)", size=14, bold=True, color=TEAL)
    bullets(s, Inches(0.86), Inches(3.48), Inches(5.36), Inches(3.00), [
        "0 duplicate review IDs and 0 duplicate wording fingerprints.",
        "Exact balance: 20,000 unique reviews for each bank (A to E).",
        "All star ratings strictly between 1 and 5 (zero missing).",
        "All automated tone scores complete and bounded between -1 and +1.",
        "0 leaked email addresses and 0 leaked South African phone numbers.",
        "Four connected database tables verified with zero orphan records.",
    ], size=11.0, space_after=9)

    rect(s, Inches(6.85), Inches(2.84), Inches(5.88), Inches(3.88), fill=WHITE, line=BORDER, line_pt=0.75)
    txt(s, Inches(7.11), Inches(3.04), Inches(5.36), Inches(0.34), "Key Data Scope & Limitations", size=14, bold=True, color=AMBER)
    bullets(s, Inches(7.11), Inches(3.48), Inches(5.36), Inches(3.00), [
        ("Who posts reviews", "Public reviews capture vocal users, not every active customer or market share."),
        ("Uneven history length", "Slower-volume apps reach back to Nov 2020 (Bank D), while Bank B starts Jun 2024."),
        ("Fair trend window", "Trend comparisons use June 2024 to December 2026 (69,991 rows, all 5 banks active)."),
        ("Unnamed groups", "Banks A to E are anonymised labels, not confirmed brand-level rankings."),
        ("Language nuance", "Automated tone checks can misread sarcasm, emojis, or mixed opinions."),
    ], size=11.0, space_after=9)
    note(s, "Transparently discloses the 12,087 missing app_version records, 23 empty comments, and uneven calendar span.")

    # 5. ANALYTICAL APPROACH
    s = prs.slides.add_slide(blank)
    chrome(s, "A Four-Step Plain-English Process From Raw Reviews to Action", "Analytical Approach", 5)
    steps = [
        ("STEP 1", "Collect & Protect", "Gather 100,000 public South African Play Store reviews in paused, polite sessions. Remove duplicates, redact personal details, and anonymise bank names.", NAVY),
        ("STEP 2", "Organise & Check", "Store reviews in four linked tables (banks, reviews, wording tone, complaint topics). Run 10 automated checks confirming zero repeats and complete scores.", COBALT),
        ("STEP 3", "Analyse & Test", "Compare star ratings, written wording tone, app versions, and overlapping complaints. Run statistical tests to separate real differences from chance.", AMBER),
        ("STEP 4", "Prioritise & Share", "Translate patterns into plain-English goals, an interactive dashboard, a detailed report, and a weekly action plan for engineering and support.", TEAL),
    ]
    for i, (st_lbl, title, body, col) in enumerate(steps):
        x = Inches(0.60 + i * 3.11)
        card(s, x, Inches(1.52), Inches(2.82), Inches(3.45), st_lbl, title, body, col, title_size=13.5, body_size=10.6)
        if i < 3:
            txt(s, x + Inches(2.84), Inches(3.00), Inches(0.26), Inches(0.45), "➜", size=18, bold=True, color=TEAL, align=PP_ALIGN.CENTER)

    rect(s, Inches(0.60), Inches(5.30), Inches(12.13), Inches(1.38), fill=WHITE, line=BORDER, line_pt=0.75)
    rect(s, Inches(0.60), Inches(5.30), Inches(0.09), Inches(1.38), fill=NAVY)
    txt(s, Inches(0.86), Inches(5.48), Inches(11.6), Inches(0.28), "WHY THIS APPROACH FITS THE BUSINESS PROBLEM", size=9.2, bold=True, color=TEAL)
    txt(s, Inches(0.86), Inches(5.78), Inches(11.6), Inches(0.76),
        "Every technique serves a business decision: matching words against stars finds hidden complaints; tracking app versions pins down troubled releases; "
        "multi-topic tagging catches problems that happen together; and statistical testing prevents chasing random monthly bumps.",
        size=11.3, color=BODY)
    note(s, "Explains the methodology without jargon so non-technical executives trust how results were produced.")

    # 6. KEY PERFORMANCE INDICATORS
    s = prs.slides.add_slide(blank)
    chrome(s, "Five Practical Metrics Turn Feedback Into Manageable Targets", "Key Performance Indicators", 6)
    kpis_tbl = [
        ("Metric", "100k Overall", "Suggested Goal", "Why It Matters to the Business"),
        ("Average Star Rating", "4.07 / 5", ">= 4.50 / 5", "Visible store rating shaping downloads and brand trust."),
        ("Low-Rating Share (1 or 2 stars)", "20.13%", "<= 10.0%", "Tracks serious frustration that drives calls and churn risk."),
        ("Mismatched Review Rate", "6.52%", "<= 5.0%", "Flags gaps where written comments contradict star ratings."),
        ("Low Ratings per App Version", "Up to 68.6%", "<= 10.0% per build", "Pins down broken releases fast so teams can undo safely."),
        ("Community Helpful Votes", "218,664 total", "Prioritise 5+ votes", "4,164 reviews carry 5+ votes showing widely shared pain."),
    ]
    tbl = s.shapes.add_table(len(kpis_tbl), 4, Inches(0.60), Inches(1.48), Inches(12.13), Inches(4.02)).table
    for ci, cw in enumerate([Inches(2.95), Inches(1.65), Inches(1.95), Inches(5.58)]):
        tbl.columns[ci].width = cw
    for ri, row in enumerate(kpis_tbl):
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.12)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if ci in (1, 2) else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = FONT
            r.font.size = Pt(11.0 if ri == 0 else 10.8)
            r.font.bold = (ri == 0 or ci == 0)
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = NAVY
                r.font.color.rgb = WHITE
            else:
                cell.fill.fore_color.rgb = WHITE if ri % 2 == 1 else CANVAS
                r.font.color.rgb = TEAL if ci == 2 else (NAVY if ci == 0 else BODY)

    rect(s, Inches(0.60), Inches(5.78), Inches(12.13), Inches(0.95), fill=TEAL_LIGHT, line=TEAL, line_pt=0.6)
    txt(s, Inches(0.82), Inches(5.92), Inches(11.68), Inches(0.68),
        "Note on targets: Suggested goals are practical benchmarks grounded in Bank E's verified performance (4.62 stars, 6.47% low ratings, 3.71% mismatched). "
        "They are project recommendations, not confirmed industry standards.",
        size=11.0, color=NAVY, valign=MSO_ANCHOR.MIDDLE)
    note(s, "Defines the five operational metrics and why helpful-vote weighting (4,164 high-impact reviews) matters.")

    # 7. FINDING 1: SLOPE CHART (2,500 vs 100k)
    s = prs.slides.add_slide(blank)
    chrome(s, "Scaling to 100,000 Reviews Reversed the Top-Ranked Bank", "Key Finding 1  |  Benchmark Shift", 7)
    rect(s, Inches(0.60), Inches(1.38), Inches(8.18), Inches(5.32), fill=WHITE, line=BORDER, line_pt=0.75)
    fit_img(s, "19-100k-slope-2500-vs-100k.png", Inches(0.74), Inches(1.52), Inches(7.90), Inches(5.04))
    card(s, Inches(9.04), Inches(1.38), Inches(3.69), Inches(1.66), "What Happened", "Bank E jumped to #1",
         "At 500 recent reviews/bank, Bank A led (4.22). Across 20,000/bank, Bank E leads clearly at 4.62 (4.63 in the recent overlap).", NAVY)
    card(s, Inches(9.04), Inches(3.22), Inches(3.69), Inches(1.66), "Recent Shift", "Bank C improved notably",
         "Bank C averages 3.79 across all history but climbs to 4.05 since June 2024, showing recent stability improvements.", COBALT)
    card(s, Inches(9.04), Inches(5.06), Inches(3.69), Inches(1.64), "Business Implication", "Avoid tiny snapshots",
         "Decisions based on a few hundred recent reviews can pick the wrong target and react to temporary bumps.", TEAL)
    note(s, "Highlights why investing in the automated 100k collection pipeline fundamentally improved decision accuracy.")

    # 8. FINDING 2: POLARISATION
    s = prs.slides.add_slide(blank)
    chrome(s, "Nearly 1 in 4 Reviews for Banks B, C, and D Is a 1-Star Rating", "Key Finding 2  |  Rating Polarisation", 8)
    rect(s, Inches(0.60), Inches(1.38), Inches(12.13), Inches(3.74), fill=WHITE, line=BORDER, line_pt=0.75)
    fit_img(s, "17-100k-diverging-ratings.png", Inches(0.76), Inches(1.50), Inches(11.81), Inches(3.50))
    card(s, Inches(0.60), Inches(5.32), Inches(3.86), Inches(1.42), "Leader Advantage", "Bank E: 5.4% 1-star",
         "82.8% of Bank E reviews are 5 stars, proving high reliability prevents polarised anger.", NAVY)
    card(s, Inches(4.73), Inches(5.32), Inches(3.86), Inches(1.42), "Bottom Cluster", "Banks C & D are tied",
         "9 of 10 bank pairs differ meaningfully; only Bank C vs. D (p = 0.926) show no real difference overall.", AMBER)
    card(s, Inches(8.87), Inches(5.32), Inches(3.86), Inches(1.42), "Business Implication", "Track 1-star share",
         "Average scores conceal how often users leave angry 1-star ratings. Watch both metrics together.", TEAL)
    note(s, "Diverging bar centred on 3 stars makes U-shaped banking rating distributions instantly visible.")

    # 9. FINDING 3: SHARED OVERLAP TRENDS
    s = prs.slides.add_slide(blank)
    chrome(s, "Shared 5-Bank Period Confirms Bank E Stability Over 31 Months", "Key Finding 3  |  Trends Over Time", 9)
    rect(s, Inches(0.60), Inches(1.38), Inches(12.13), Inches(3.96), fill=WHITE, line=BORDER, line_pt=0.75)
    fit_img(s, "15-100k-overlap-trends.png", Inches(0.76), Inches(1.50), Inches(11.81), Inches(3.72))
    card(s, Inches(0.60), Inches(5.52), Inches(3.86), Inches(1.24), "Fair Comparison", "June 2024 to Dec 2026",
         "All five banks are active in every month (69,991 rows), eliminating uneven-history distortion.", NAVY)
    card(s, Inches(4.73), Inches(5.52), Inches(3.86), Inches(1.24), "Steady Leader", "Bank E stays under 10%",
         "Consistently holds ~4.63 stars with 6.39% low ratings across 18,574 recent reviews.", TEAL)
    card(s, Inches(8.87), Inches(5.52), Inches(3.86), Inches(1.24), "Recent Pressure", "Bank D at 30.8% low",
         "Highest low-rating share in the shared window (3.65 average stars across 5,095 reviews).", AMBER)
    note(s, "Explains why the shared overlap window is essential for fair trend analysis.")

    # 10. FINDING 4: TROUBLED RELEASES & COMPOUND FAILURES
    s = prs.slides.add_slide(blank)
    chrome(s, "Specific App Updates Spike Low Ratings; Problems Arrive Together", "Key Finding 4  |  Releases & Compound Failures", 10)
    rect(s, Inches(0.60), Inches(1.38), Inches(7.05), Inches(5.30), fill=WHITE, line=BORDER, line_pt=0.75)
    fit_img(s, "16-100k-friction-and-releases.png", Inches(0.72), Inches(1.52), Inches(6.81), Inches(5.02))
    rect(s, Inches(7.88), Inches(1.38), Inches(4.85), Inches(3.38), fill=WHITE, line=BORDER, line_pt=0.75)
    fit_img(s, "20-100k-complaint-cooccurrence.png", Inches(8.02), Inches(1.50), Inches(4.57), Inches(3.14))
    card(s, Inches(7.88), Inches(4.92), Inches(4.85), Inches(1.76), "Key Operational Insight", "1,316 compound complaints",
         "Worst builds hit 60% to 69% low ratings (Bank C v3.39.2: 68.6%, Bank B v3.1.5: 68.3%, v3.1.7: 67.3%). "
         "Updates and sign-in/card failures occur together in 1,316 negative reviews; test them together before release.", NAVY)
    note(s, "Combines release-level diagnostics with multi-label co-occurrence to justify integrated release testing.")

    # 11. FINDING 5: MISMATCHED REVIEWS & REAL VOICES
    s = prs.slides.add_slide(blank)
    chrome(s, "6,522 Reviews Disagree With Their Stars, Including 2,280 Hidden Issues", "Key Finding 5  |  Mismatched Reviews", 11)
    rect(s, Inches(0.60), Inches(1.38), Inches(6.95), Inches(5.30), fill=WHITE, line=BORDER, line_pt=0.75)
    fit_img(s, "18-100k-rating-vs-tone-matrix.png", Inches(0.74), Inches(1.52), Inches(6.67), Inches(5.02))

    ex_items = [
        ("Hidden complaint in 5 stars", examples["hidden_bug"], AMBER),
        ("Positive words, 1-star rating", examples["positive_low_star"], COBALT),
        (f"Most upvoted ({examples['clear_stability']['thumbs_up']:,} votes)", examples["clear_stability"], TEAL),
    ]
    for i, (k, ex, col) in enumerate(ex_items):
        card(s, Inches(7.82), Inches(1.38 + i * 1.81), Inches(4.91), Inches(1.66),
             k, f"{ex['bank_label']}  |  {ex['review_month_ym']}  |  v{ex['app_version']}",
             f"“{ex['text'][:150]}”", col, title_size=11.5, body_size=9.8)
    note(s, "Shows the 5x3 rating-vs-tone matrix and three real anonymised snippets proving why written wording must be monitored alongside stars.")

    # 12. BUSINESS IMPLICATIONS & RECOMMENDATIONS
    s = prs.slides.add_slide(blank)
    chrome(s, "Four Evidence-Backed Recommendations to Improve App Quality", "Recommendations", 12)
    recs = [
        ("1. GRADUAL ROLLOUTS & FAST UNDO", NAVY, "Stop Bad Updates Before They Snowball",
         "Evidence: Bank B (2,237) & D (2,120) stability complaints; worst builds hit 60% to 69% low ratings.\n\n"
         "Action: Release updates in stages (5% -> 25% -> 100%), watch low ratings per version daily, and keep an under-30-minute undo plan."),
        ("2. SIGN-IN & CARD RELIABILITY", COBALT, "Protect Core Everyday Banking Tasks",
         "Evidence: Cards & Security peak in Bank C (974) and D (592); 1,316 reviews combine update and security issues.\n\n"
         "Action: Add backup delivery for security codes, write plain error messages, and offer self-service card freeze and limits."),
        ("3. WEEKLY MISMATCH CHECKS", AMBER, "Catch Hidden Complaints Early",
         "Evidence: 6,522 mismatched reviews (2,280 high-star negative wording; 60.9% of Bank E's flagged items).\n\n"
         "Action: Route mismatched reviews into a weekly support review list and label the 200-review validation sample."),
        ("4. CLOSE THE PEER GAP", TEAL, "Build Toward 4.50+ Stars Steadily",
         "Evidence: Bank E holds 4.62 stars with only 42 ease-of-use and 40 notification complaints.\n\n"
         "Action: Target Bank A parity (4.33) first, then Bank E (4.62), while limiting unwanted promotional alerts."),
    ]
    for (k, col, title, body), (x, y) in zip(recs, [
        (Inches(0.60), Inches(1.42)), (Inches(6.82), Inches(1.42)),
        (Inches(0.60), Inches(4.14)), (Inches(6.82), Inches(4.14)),
    ]):
        card(s, x, y, Inches(5.91), Inches(2.50), k, title, body, col, title_size=13, body_size=10.2)
    note(s, "Four clear recommendations tied directly to observed evidence, without inventing unverified financial savings.")

    # 13. IMPLEMENTATION PRIORITIES
    s = prs.slides.add_slide(blank)
    chrome(s, "Suggested Implementation Plan, Owners, and Timelines", "Implementation Priorities", 13)
    impl_rows = [
        ("Priority", "Action", "Responsible Team", "Effort", "Timeline", "Suggested Goal"),
        ("1. High", "Staged app rollouts & version monitoring", "Mobile Engineering", "Medium", "0 to 30 days", "App open 99.5%+; undo < 30 min"),
        ("2. High", "Security code backup & card controls", "Security & Cards", "High", "30 to 90 days", "Payments 99.8%+; sign-in fail < 1%"),
        ("3. Medium", "Weekly check of mismatched feedback", "Customer Support", "Low", "0 to 30 days", "100% reviewed in 5 business days"),
        ("4. Medium", "Label 200-review wording check sample", "Data & Analytics", "Low", "0 to 14 days", "Publish precision, recall & F1"),
        ("5. Ongoing", "Reduce unwanted promo alerts", "Product & Marketing", "Low", "30 to 90 days", "Alert turn-off rate < 10%"),
    ]
    itbl = s.shapes.add_table(len(impl_rows), 6, Inches(0.60), Inches(1.52), Inches(12.13), Inches(4.30)).table
    for ci, cw in enumerate([Inches(1.25), Inches(3.25), Inches(2.05), Inches(1.05), Inches(1.45), Inches(3.08)]):
        itbl.columns[ci].width = cw
    for ri, row in enumerate(impl_rows):
        for ci, val in enumerate(row):
            cell = itbl.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.10)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if ci in (0, 3, 4) else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = FONT
            r.font.size = Pt(10.5 if ri == 0 else 10.2)
            r.font.bold = (ri == 0 or ci == 0)
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = NAVY
                r.font.color.rgb = WHITE
            else:
                cell.fill.fore_color.rgb = WHITE if ri % 2 == 1 else CANVAS
                r.font.color.rgb = TEAL if ci == 0 and "High" in val else (NAVY if ci == 0 else BODY)

    rect(s, Inches(0.60), Inches(6.05), Inches(12.13), Inches(0.72), fill=TEAL_LIGHT, line=TEAL, line_pt=0.6)
    txt(s, Inches(0.82), Inches(6.16), Inches(11.68), Inches(0.50),
        "Quick wins (low effort, first 30 days): launch weekly mismatch checks and finish the 200-review manual validation alongside staged rollout alerts.",
        size=11.0, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE)
    note(s, "Gives managers a realistic, phased sequence starting with low-effort quick wins.")

    # 14. LIMITATIONS, NEXT STEPS & CONCLUSION
    s = prs.slides.add_slide(blank)
    chrome(s, "Key Limitations, Next Steps, and Final Conclusion", "Conclusion & Next Steps", 14)
    rect(s, Inches(0.60), Inches(1.40), Inches(5.88), Inches(3.96), fill=WHITE, line=BORDER, line_pt=0.75)
    txt(s, Inches(0.86), Inches(1.62), Inches(5.36), Inches(0.34), "Important Limitations", size=14.5, bold=True, color=AMBER)
    bullets(s, Inches(0.86), Inches(2.06), Inches(5.36), Inches(3.10), [
        ("Vocal reviewers", "Public reviews do not represent all customers, market share, or revenue share."),
        ("Association, not causation", "Observed spikes show correlation with app versions and topics, not proven root cause."),
        ("Wording checks need review", "Automated tone checks can misread sarcasm, emojis, and banking phrases."),
        ("Unnamed cohorts", "Banks A to E are anonymised groups rather than confirmed brand rankings."),
        ("No fabricated savings", "Expected benefits are framed as operational quality targets, not invented rand values."),
    ], size=10.6, space_after=8)

    rect(s, Inches(6.85), Inches(1.40), Inches(5.88), Inches(3.96), fill=WHITE, line=BORDER, line_pt=0.75)
    txt(s, Inches(7.11), Inches(1.62), Inches(5.36), Inches(0.34), "Recommended Next Steps", size=14.5, bold=True, color=TEAL)
    bullets(s, Inches(7.11), Inches(2.06), Inches(5.36), Inches(3.10), [
        ("Validate tone scoring", "Complete the 200-review manual sample and publish measured accuracy."),
        ("Automate ongoing tracking", "Schedule weekly review pulls to detect new release issues automatically."),
        ("Link to internal tickets", "Combine public reviews with support-desk and crash-log data for root-cause proof."),
        ("Test stronger language tools", "Compare the current tone checker against a banking-tuned language model."),
        ("Explore live", "Use the 6-tab Streamlit dashboard (streamlit_app.py) for ongoing reviews."),
    ], size=10.6, space_after=8)

    rect(s, Inches(0.60), Inches(5.60), Inches(12.13), Inches(1.18), fill=NAVY)
    txt(s, Inches(0.88), Inches(5.78), Inches(11.57), Inches(0.84),
        "Conclusion: Across 100,000 verified reviews, steady reliability (Bank E: 4.62 stars, 5.4% 1-star) separates leaders from the rest. "
        "Gradual app rollouts, rock-solid sign-in, and weekly review of mismatched feedback give teams a clear, evidence-backed path to higher trust.",
        size=12.4, bold=True, color=WHITE, valign=MSO_ANCHOR.MIDDLE)
    note(s, "Final takeaway slide. Invite stakeholder questions and point to report_findings.pdf for full supporting tables and appendix.")

    prs.save(str(PPTX_OUT))
    print(f"[OK] Saved {PPTX_OUT} ({PPTX_OUT.stat().st_size:,} bytes, {TOTAL_SLIDES} slides)")


def build_report_html(examples: dict, posthoc: list[dict]) -> str:
    c14 = img_uri("14-100k-cohort-benchmarks.png")
    c15 = img_uri("15-100k-overlap-trends.png")
    c16 = img_uri("16-100k-friction-and-releases.png")
    c17 = img_uri("17-100k-diverging-ratings.png")
    c18 = img_uri("18-100k-rating-vs-tone-matrix.png")
    c19 = img_uri("19-100k-slope-2500-vs-100k.png")
    c20 = img_uri("20-100k-complaint-cooccurrence.png")

    hb = examples["hidden_bug"]
    pl = examples["positive_low_star"]
    cs = examples["clear_stability"]

    posthoc_lines = []
    for r in posthoc:
        p_txt = "&lt; 0.0001" if r["p_holm"] < 1e-4 else f"{r['p_holm']:.4f}"
        sig_txt = "Yes" if r["significant_005"] else "No"
        posthoc_lines.append(
            f"<tr><td>{r['pair']}</td>"
            f"<td class='num'>{r['mean_diff']:+.3f}</td>"
            f"<td class='num'>{r['z']:+.2f}</td>"
            f"<td class='num'>{p_txt}</td>"
            f"<td class='num'>{r['rank_biserial_r']:+.4f}</td>"
            f"<td class='num'>{sig_txt}</td></tr>"
        )
    posthoc_rows = "\n".join(posthoc_lines)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>South African Mobile Banking: App Quality &amp; Customer Feedback</title>
<style>
  @page {{ size: A4 portrait; margin: 14mm 15mm 15mm 15mm; }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Segoe UI", Calibri, Arial, sans-serif;
    color: #142D4E;
    margin: 0; padding: 0;
    font-size: 9.2pt;
    line-height: 1.48;
  }}
  .cover {{
    background: #142D4E;
    color: #FFFFFF;
    padding: 36px 32px;
    border-left: 10px solid #087F8C;
    margin-bottom: 20px;
  }}
  .kicker {{ font-size: 8.2pt; font-weight: 700; letter-spacing: 1.2px; color: #8BB9D8; text-transform: uppercase; margin-bottom: 8px; }}
  .cover h1 {{ margin: 0 0 10px 0; font-size: 25pt; line-height: 1.18; }}
  .cover p {{ margin: 0; font-size: 11pt; color: #D8E1EB; max-width: 92%; }}
  .meta-grid {{
    display: flex; flex-wrap: wrap; gap: 18px; margin-top: 22px; padding-top: 14px;
    border-top: 1px solid #2463B5; font-size: 8.5pt; color: #E6ECF3;
  }}
  .toc {{
    background: #F4F7FB; border: 1px solid #D8E1EB; border-left: 4px solid #142D4E;
    padding: 12px 16px; margin: 14px 0; font-size: 8.7pt;
  }}
  .toc strong {{ color: #142D4E; }}
  .toc ol {{ margin: 6px 0 0 0; padding-left: 18px; columns: 2; }}
  .toc li {{ margin-bottom: 3px; color: #1E3552; }}
  h2 {{
    font-size: 12.6pt; color: #142D4E;
    margin: 15px 0 6px 0; padding-bottom: 3px;
    border-bottom: 2px solid #087F8C;
    page-break-after: avoid;
  }}
  h3 {{ font-size: 10.1pt; color: #2463B5; margin: 10px 0 4px 0; page-break-after: avoid; }}
  p {{ margin: 0 0 7px 0; color: #1E3552; }}
  ul {{ margin: 4px 0 8px 0; padding-left: 18px; color: #1E3552; }}
  li {{ margin-bottom: 3px; }}
  .kpi-row {{ display: flex; gap: 8px; margin: 9px 0 11px 0; page-break-inside: avoid; }}
  .kpi {{
    flex: 1; border: 1px solid #D8E1EB; border-top: 3px solid #087F8C;
    padding: 8px 10px; background: #F4F7FB;
  }}
  .kpi .lbl {{ font-size: 6.7pt; font-weight: 700; color: #3F5873; text-transform: uppercase; }}
  .kpi .val {{ font-size: 13.5pt; font-weight: 700; color: #142D4E; margin: 2px 0; }}
  .kpi .sub {{ font-size: 7.1pt; color: #3F5873; }}
  .callout {{
    background: #E0F1F3; border: 1px solid #A8D0D6; border-left: 4px solid #087F8C;
    padding: 8px 11px; margin: 8px 0 10px 0; font-size: 8.6pt; color: #142D4E;
    page-break-inside: avoid;
  }}
  .finding-box {{
    border: 1px solid #D8E1EB; border-left: 4px solid #2463B5;
    padding: 7px 10px; margin: 6px 0 9px 0; background: #FFFFFF; font-size: 8.5pt;
    page-break-inside: avoid;
  }}
  table {{ width: 100%; border-collapse: collapse; margin: 6px 0 10px 0; font-size: 8.0pt; page-break-inside: avoid; }}
  th {{ background: #142D4E; color: #FFFFFF; text-align: left; padding: 5px 6px; font-weight: 600; }}
  td {{ padding: 4.5px 6px; border-bottom: 1px solid #D8E1EB; color: #1E3552; }}
  tr:nth-child(even) td {{ background: #F4F7FB; }}
  .num {{ text-align: center; }}
  .hi td {{ background: #E0F1F3 !important; font-weight: 600; color: #142D4E; }}
  .chart {{
    border: 1px solid #D8E1EB; padding: 6px 8px; margin: 7px 0 9px 0;
    background: #FFFFFF; page-break-inside: avoid;
  }}
  .chart img {{ width: 100%; height: auto; display: block; }}
  .cap {{ font-size: 7.4pt; color: #3F5873; margin-top: 3px; }}
  .voices {{ display: flex; gap: 9px; margin: 8px 0 10px 0; page-break-inside: avoid; }}
  .voice {{
    flex: 1; border: 1px solid #D8E1EB; border-top: 3px solid #2463B5;
    padding: 8px 10px; background: #FFFFFF; font-size: 7.9pt;
  }}
  .voice.amber {{ border-top-color: #A66A12; }}
  .voice.teal {{ border-top-color: #087F8C; }}
  .vk {{ font-size: 6.7pt; font-weight: 700; text-transform: uppercase; color: #087F8C; margin-bottom: 2px; }}
  .vt {{ font-weight: 700; color: #142D4E; margin-bottom: 4px; }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>
  <!-- COVER PAGE -->
  <div class="cover">
    <div class="kicker">Comprehensive Written Findings Report</div>
    <h1>South African Mobile Banking:<br>App Quality &amp; Customer Feedback</h1>
    <p>An evidence-based review of 100,000 Google Play Store reviews across five anonymised South African banking groups, translating customer feedback into release safeguards, review-triage priorities, and measurable quality targets.</p>
    <div class="meta-grid">
      <span><strong>Analyst:</strong> {AUTHOR}</span>
      <span><strong>Reporting Date:</strong> {REPORT_DATE}</span>
      <span><strong>Dataset:</strong> 100,000 unique reviews</span>
      <span><strong>Time Span:</strong> Nov 2020 to Dec 2026</span>
      <span><strong>Companion File:</strong> stakeholder_presentation.pptx</span>
    </div>
  </div>

  <div class="toc">
    <strong>Contents</strong>
    <ol>
      <li>Executive Summary</li>
      <li>Business Background and Objectives</li>
      <li>Data Sources and Scope</li>
      <li>Data Preparation and Quality</li>
      <li>Analytical Methodology</li>
      <li>Detailed Findings</li>
      <li>Recommendations and Priorities</li>
      <li>Limitations and Assumptions</li>
      <li>Conclusion and Next Steps</li>
      <li>Appendix: Supporting Tables &amp; Tests</li>
    </ol>
  </div>

  <h2>1. Executive Summary</h2>
  <p>This report analyses <strong>100,000 unique Google Play Store reviews</strong> (20,000 per unnamed banking group, Banks A to E) posted between November 2020 and December 2026. The goal is to help leadership, mobile engineering, security, and customer support teams spot troubled app updates early, catch complaints hidden inside high star ratings, and close the gap with leading peers.</p>
  <div class="kpi-row">
    <div class="kpi"><div class="lbl">Unique Reviews</div><div class="val">100,000</div><div class="sub">10 / 10 quality checks passed</div></div>
    <div class="kpi"><div class="lbl">Leading Bank</div><div class="val">Bank E (4.62)</div><div class="sub">Only 5.35% 1-star ratings</div></div>
    <div class="kpi"><div class="lbl">Low Ratings (&le; 2)</div><div class="val">20.13%</div><div class="sub">20,132 unhappy ratings</div></div>
    <div class="kpi"><div class="lbl">Mismatched Reviews</div><div class="val">6,522 (6.52%)</div><div class="sub">2,280 hidden in 4 to 5 stars</div></div>
  </div>
  <div class="callout">
    <strong>Core Conclusion &amp; Recommended Actions:</strong> Steady app reliability separates top performers from peers. Teams should (1) release updates gradually with fast rollback plans, (2) strengthen sign-in, security code delivery, and card controls, (3) review mismatched feedback weekly, and (4) track progress toward <strong>4.50+ average stars</strong> and <strong>10% or fewer low ratings</strong>.
  </div>

  <h2>2. Business Background and Objectives</h2>
  <p>For South African retail banking customers, the mobile app is the primary branch. Core everyday tasks such as checking balances, sending payments, managing cards, and approving transactions happen inside the app. When an update introduces crashes, login failures, or delayed security codes, public ratings fall and support desks absorb avoidable call spikes.</p>
  <p><strong>Objectives and key questions investigated:</strong></p>
  <ul>
    <li>Establish an objective peer quality benchmark and test whether differences between banks are meaningful.</li>
    <li>Examine rating polarisation and whether low-star pressure changed over time within a fair comparison window.</li>
    <li>Identify which complaint areas and specific app versions align with elevated low-rating shares.</li>
    <li>Measure how often written comments disagree with numeric star ratings, surfacing hidden complaints.</li>
    <li>Translate findings into practical, prioritised recommendations without inventing unverified financial savings.</li>
  </ul>

  <div class="page-break"></div>

  <h2>3. Data Sources and Scope</h2>
  <p>Because no internal banking dataset was available, public Google Play Store reviews (South Africa locale, English language) were collected using the unofficial <code>google-play-scraper</code> Python library in automated, rate-limit-safe sessions of 2,500 reviews (500 unique per bank per run). Each row represents one unique review posted by one user.</p>
  <table>
    <thead><tr><th>Bank Group</th><th class="num">Unique Reviews</th><th class="num">Earliest Review</th><th class="num">Latest Review</th><th class="num">In Shared Window (2024-06+)</th></tr></thead>
    <tbody>
      <tr><td>Bank A</td><td class="num">20,000</td><td class="num">2023-10-23</td><td class="num">2026-12-22</td><td class="num">15,576</td></tr>
      <tr><td>Bank B</td><td class="num">20,000</td><td class="num">2024-06-10</td><td class="num">2026-12-22</td><td class="num">20,000</td></tr>
      <tr><td>Bank C</td><td class="num">20,000</td><td class="num">2021-11-05</td><td class="num">2026-12-22</td><td class="num">10,746</td></tr>
      <tr><td>Bank D</td><td class="num">20,000</td><td class="num">2020-11-12</td><td class="num">2026-12-21</td><td class="num">5,095</td></tr>
      <tr class="hi"><td>Bank E</td><td class="num">20,000</td><td class="num">2024-03-08</td><td class="num">2026-12-22</td><td class="num">18,574</td></tr>
      <tr><td><strong>Total</strong></td><td class="num"><strong>100,000</strong></td><td class="num"><strong>2020-11-12</strong></td><td class="num"><strong>2026-12-22</strong></td><td class="num"><strong>69,991</strong></td></tr>
    </tbody>
  </table>
  <p><strong>Key variables:</strong> anonymised <code>review_id</code>, <code>bank_label</code> (Banks A to E), <code>review_date</code>, <code>score</code> (1 to 5 stars), PII-redacted <code>clean_text</code>, <code>thumbs_up</code> (218,664 total helpful votes; 4,164 reviews carry 5+ votes), and <code>app_version</code>.</p>

  <h2>4. Data Preparation and Quality</h2>
  <ul>
    <li><strong>Duplicates:</strong> Dual global deduplication checked both the SHA-256 hash of Play Store's native <code>reviewId</code> and a normalised content fingerprint across both the new 100k dataset and the earlier 2,500 snapshot. Result: <strong>0 duplicates</strong>.</li>
    <li><strong>Missing values:</strong> <strong>12,087 reviews (12.1%)</strong> lacked an <code>app_version</code> tag and were labelled <code>Unknown</code> (excluded from version diagnostics). <strong>23 reviews (0.02%)</strong> had empty written text and were retained for rating counts with neutral <code>0.0</code> tone.</li>
    <li><strong>Privacy &amp; formatting:</strong> Email addresses and South African mobile numbers were scrubbed before storage. Automated verification (<code>src/validate_pipeline.py</code>) confirmed <strong>0 leaked emails</strong> and <strong>0 leaked SA phone numbers</strong>.</li>
    <li><strong>Data modelling:</strong> Organised into four linked relational tables (<code>bank_metadata</code>, <code>bank_reviews</code>, <code>sentiment_analysis</code>, <code>friction_categories</code>) with zero orphan records.</li>
    <li><strong>Automated audit result:</strong> <strong>10 / 10 checks passed</strong> across row counts, uniqueness, cohort balance, score bounds, key completeness, tone bounds, and privacy redaction.</li>
  </ul>

  <h2>5. Analytical Methodology</h2>
  <p>Methods were selected for business clarity and suitability for skewed, ordinal star-rating data:</p>
  <ul>
    <li><strong>Automated wording tone scoring (VADER):</strong> Assigns each written review a score from <code>-1.0</code> (strongly negative) to <code>+1.0</code> (strongly positive). Flagging reviews where stars and wording disagree surfaces candidate mismatches for manual checking.</li>
    <li><strong>Multi-label negative complaint tagging:</strong> Isolates 1- and 2-star reviews and allows a single review to match more than one topic (removing positive praise such as &ldquo;simple&rdquo; that distorts all-rating keyword counts).</li>
    <li><strong>Fair comparison window:</strong> Restricts cross-bank monthly trend comparisons to June 2024 to December 2026 (69,991 rows), where all five banks are active in every month.</li>
    <li><strong>Statistical validation:</strong> Non-parametric Kruskal-Wallis omnibus tests check whether cohorts differ overall, followed by pairwise Mann-Whitney U tests (Holm-Bonferroni corrected) and 95% bootstrap confidence intervals.</li>
  </ul>

  <div class="page-break"></div>

  <h2>6. Detailed Findings</h2>

  <h3>Finding 1: Scaling to 100,000 Reviews Reversed the Benchmark Leader</h3>
  <div class="finding-box">
    <strong>Supporting evidence:</strong> Initial 2,500 snapshot ranked Bank A first (4.22) and Bank E second (4.13). Across 100,000 reviews, <strong>Bank E leads clearly at 4.62 / 5</strong> (95% CI: 4.61 to 4.64), followed by Bank A (4.33), Bank B (3.84), Bank C (3.79), and Bank D (3.77). Bank C rises to 4.05 inside the recent shared period.<br>
    <strong>Interpretation &amp; implication:</strong> Small recent snapshots reflect whichever bank happened to have a quiet or noisy few weeks. Relying on them risks choosing the wrong quality target.
  </div>
  <div class="chart">
    <img src="{c19}" alt="Slope chart comparing 2,500 snapshot, 100,000 full dataset, and recent overlap">
    <div class="cap">Figure 1. Average star rating shift across the 2,500 snapshot, full 100,000 dataset, and June 2024 to December 2026 shared window.</div>
  </div>

  <h3>Finding 2: Banking Ratings Are Sharply Polarised</h3>
  <div class="finding-box">
    <strong>Supporting evidence:</strong> Nearly 1 in 4 reviews for Banks B (21.84%), C (22.35%), and D (23.02%) is a 1-star rating, versus <strong>5.35%</strong> for Bank E (82.76% 5-star). Pairwise testing confirms 9 of 10 bank pairs differ significantly; only <strong>Bank C vs. Bank D</strong> (p = 0.926, r = +0.0005) are tied overall.<br>
    <strong>Interpretation &amp; implication:</strong> High-level averages mask the severity of unhappy-user pockets. Teams should monitor 1- and 2-star share directly alongside average rating.
  </div>
  <div class="chart">
    <img src="{c17}" alt="Diverging stacked bar chart of star rating polarisation">
    <div class="cap">Figure 2. Diverging distribution centred on 3 stars (neutral). Source: 100,000 Google Play Store reviews (20,000 per bank).</div>
  </div>

  <h3>Finding 3: Bank E Holds Steady Across the Shared 31-Month Window</h3>
  <div class="finding-box">
    <strong>Supporting evidence:</strong> Between June 2024 and December 2026 (69,991 reviews), Bank E holds 4.63 average stars and 6.39% low ratings. Bank A holds 4.33 (13.86% low), Bank C reaches 4.05 (20.43% low), Bank B sits at 3.84 (26.27% low), and Bank D records 3.65 (30.79% low).<br>
    <strong>Interpretation &amp; implication:</strong> Bank E's lead is persistent rather than a one-month anomaly. Bank C's stronger recent performance demonstrates that sustained improvement is achievable.
  </div>
  <div class="chart">
    <img src="{c15}" alt="Monthly average star rating and low-rating share in the shared window">
    <div class="cap">Figure 3. Monthly average star rating and low-rating share (&le; 2 stars) across the shared June 2024 to December 2026 window.</div>
  </div>

  <div class="page-break"></div>

  <h3>Finding 4: Troubled App Updates &amp; Compound Failures Drive Low Ratings</h3>
  <div class="finding-box">
    <strong>Supporting evidence:</strong> Among 1- and 2-star reviews, Stability &amp; Updates lead (Bank B: 2,237; Bank D: 2,120; Bank C: 1,621 vs. Bank E: 486). Cards &amp; Security peak in Bank C (974) and Bank D (592 vs. Bank E: 149). Specific versions exceed 60% low ratings: Bank C <code>3.39.2</code> (68.57%, n=140), Bank B <code>3.1.5</code> (68.27%, n=104), Bank B <code>3.1.7</code> (67.31%, n=104), and Bank D <code>8.3.1-0-prod</code> (60.00%, n=210). Multi-label matching shows <strong>1,316 negative reviews</strong> report <em>both</em> update trouble and card/sign-in trouble together.<br>
    <strong>Interpretation &amp; implication:</strong> Association does not prove causation for every build, but version-level monitoring gives engineering teams a fast early-warning trigger. Release testing should verify updates alongside sign-in and security codes.
  </div>
  <div class="chart">
    <img src="{c16}" alt="Friction counts and most flagged app versions">
    <div class="cap">Figure 4. Operational complaint counts alongside the eight app versions with the highest low-rating share (at least 100 reviews).</div>
  </div>
  <div class="chart">
    <img src="{c20}" alt="Multi-label complaint co-occurrence heatmap">
    <div class="cap">Figure 5. Overlapping complaints inside 1- and 2-star reviews. Diagonal shows total topic mentions; off-diagonal shows pairs mentioned together.</div>
  </div>

  <div class="page-break"></div>

  <h3>Finding 5: 6,522 Reviews Disagree With Their Stars, Including 2,280 Hidden Complaints</h3>
  <div class="finding-box">
    <strong>Supporting evidence:</strong> Across 100,000 reviews, <strong>6,522 (6.52%)</strong> show disagreement between stars and automated tone: <strong>2,280 give 4 or 5 stars with negative wording</strong> (60.9% of Bank E's flagged items: 451 / 741) and <strong>4,242 give 1 or 2 stars with positive wording</strong> (accidental ratings or sarcasm).<br>
    <strong>Interpretation &amp; implication:</strong> These are candidates for manual checking, not confirmed errors. Reviewing the high-star negative group weekly uncovers real friction missed by star-only alerts.
  </div>
  <div class="chart">
    <img src="{c18}" alt="5x3 matrix of star ratings versus written review tone">
    <div class="cap">Figure 6. Complete 5 &times; 3 matrix comparing star ratings with written tone across 100,000 reviews. Dashed cells mark flagged mismatches.</div>
  </div>
  <div class="voices">
    <div class="voice amber">
      <div class="vk">Hidden complaint ({hb['score']} stars)</div>
      <div class="vt">{hb['bank_label']} | {hb['review_month_ym']}</div>
      &ldquo;{hb['text']}&rdquo;
    </div>
    <div class="voice">
      <div class="vk">Positive words, {pl['score']} star</div>
      <div class="vt">{pl['bank_label']} | {pl['review_month_ym']}</div>
      &ldquo;{pl['text']}&rdquo;
    </div>
    <div class="voice teal">
      <div class="vk">Most upvoted ({cs['thumbs_up']:,} helpful votes)</div>
      <div class="vt">{cs['bank_label']} | v{cs['app_version']}</div>
      &ldquo;{cs['text']}&rdquo;
    </div>
  </div>

  <h2>7. Recommendations and Implementation Priorities</h2>
  <table>
    <thead>
      <tr>
        <th>Priority</th><th>Recommendation &amp; Action</th><th>Owner</th>
        <th class="num">Effort</th><th class="num">Timeline</th><th>Suggested Goal</th>
      </tr>
    </thead>
    <tbody>
      <tr><td><strong>High</strong></td><td>Release app updates gradually (5% &rarr; 25% &rarr; 100%), watch low ratings per version daily, and maintain a fast undo plan.</td><td>Mobile Engineering</td><td class="num">Medium</td><td class="num">0 to 30 days</td><td>App open &ge; 99.5%; undo &lt; 30 min; low ratings &le; 10%</td></tr>
      <tr><td><strong>High</strong></td><td>Add backup delivery for security codes, clearer error messages, and self-service card freeze and limits.</td><td>Security &amp; Cards</td><td class="num">High</td><td class="num">30 to 90 days</td><td>Payments &ge; 99.8%; sign-in failures &lt; 1%</td></tr>
      <tr><td><strong>Medium</strong></td><td>Check high-star negative wording candidates weekly instead of relying on average stars alone.</td><td>Customer Support</td><td class="num">Low</td><td class="num">0 to 30 days</td><td>100% reviewed in 5 business days; rate &le; 5%</td></tr>
      <tr><td><strong>Medium</strong></td><td>Manually label the 200-review validation sample to measure tone-scoring accuracy.</td><td>Data &amp; Analytics</td><td class="num">Low</td><td class="num">0 to 14 days</td><td>Publish precision, recall &amp; F1-score</td></tr>
      <tr><td><strong>Ongoing</strong></td><td>Limit unwanted promotional alerts and track progress toward Bank A (4.33) and Bank E (4.62).</td><td>Product &amp; Marketing</td><td class="num">Low</td><td class="num">30 to 90 days</td><td>Average rating &ge; 4.50; turn-off rate &lt; 10%</td></tr>
    </tbody>
  </table>

  <h2>8. Limitations and Assumptions</h2>
  <ul>
    <li><strong>Self-selection bias:</strong> Public reviews over-represent very happy or very frustrated users and do not reflect market share, revenue share, or every active customer.</li>
    <li><strong>Association, not causation:</strong> High low-rating shares on specific app versions flag correlation; internal crash logs and support tickets are needed to confirm root causes.</li>
    <li><strong>Automated wording limits:</strong> VADER can misread sarcasm, emojis, and banking phrases; the 6,522 flagged mismatches are candidates requiring human review.</li>
    <li><strong>Anonymised cohorts &amp; non-financial targets:</strong> Banks A to E are unnamed analytical labels. Suggested goals are operational targets grounded in peer evidence, not invented rand savings.</li>
  </ul>

  <h2>9. Conclusion and Next Steps</h2>
  <p>Across 100,000 verified reviews, sustained reliability (Bank E: 4.62 stars, 5.35% 1-star ratings) separates leaders from peers. Gradual rollouts, stronger sign-in and security-code flows, and weekly review of mismatched feedback offer a practical, evidence-based roadmap. Immediate next steps are to complete the 200-review manual check, schedule weekly review monitoring, and pair public feedback with internal support-ticket and crash telemetry.</p>

  <div class="page-break"></div>

  <h2>10. Appendix: Supporting Statistical Tables</h2>
  <h3>A. Pairwise Mann-Whitney U Post-Hoc Tests (Star Ratings, Holm-Bonferroni Corrected)</h3>
  <p>Omnibus Kruskal-Wallis tests across all 100,000 reviews: star ratings <code>H = 4,620.18 (p &lt; 0.0001)</code>; written wording tone <code>H = 2,952.50 (p &lt; 0.0001)</code>.</p>
  <table>
    <thead><tr><th>Bank Pair</th><th class="num">Mean Diff (Stars)</th><th class="num">z-stat</th><th class="num">Holm p-value</th><th class="num">Effect Size (r)</th><th class="num">Significant?</th></tr></thead>
    <tbody>{posthoc_rows}</tbody>
  </table>

  <h3>B. Negative-Only Complaint Counts (1- and 2-Star Reviews, Single-Label Primary Tag)</h3>
  <table>
    <thead><tr><th>Bank</th><th class="num">Stability &amp; Updates</th><th class="num">Cards &amp; Security</th><th class="num">Notifications &amp; Marketing</th><th class="num">Ease of Use</th></tr></thead>
    <tbody>
      <tr><td>Bank A</td><td class="num">754</td><td class="num">330</td><td class="num">107</td><td class="num">178</td></tr>
      <tr><td>Bank B</td><td class="num">2,237</td><td class="num">507</td><td class="num">79</td><td class="num">115</td></tr>
      <tr><td>Bank C</td><td class="num">1,621</td><td class="num">974</td><td class="num">230</td><td class="num">242</td></tr>
      <tr><td>Bank D</td><td class="num">2,120</td><td class="num">592</td><td class="num">165</td><td class="num">192</td></tr>
      <tr class="hi"><td>Bank E</td><td class="num">486</td><td class="num">149</td><td class="num">40</td><td class="num">42</td></tr>
    </tbody>
  </table>

  <h3>C. Benchmark Summary Chart</h3>
  <div class="chart">
    <img src="{c14}" alt="100k cohort benchmarks with 95% confidence intervals">
    <div class="cap">Figure A1. Average star rating (95% bootstrap CI), low-rating share (&le; 2 stars), and mismatched review rate across all five banks.</div>
  </div>
</body>
</html>
"""


def find_browser() -> str | None:
    for p in [
        shutil.which("msedge"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        shutil.which("chrome"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]:
        if p and Path(p).exists():
            return str(p)
    return None


def compile_pdf(html_path: Path, pdf_path: Path) -> None:
    try:
        from weasyprint import HTML  # type: ignore
        HTML(filename=str(html_path)).write_pdf(str(pdf_path))
        print(f"[OK] Saved {pdf_path} via weasyprint ({pdf_path.stat().st_size:,} bytes)")
        return
    except ImportError:
        pass

    browser = find_browser()
    if not browser:
        print("[WARN] No PDF engine available on this machine.")
        return

    with tempfile.TemporaryDirectory() as tmp_profile:
        cmd = [
            browser,
            "--headless",
            "--no-sandbox",
            "--disable-gpu",
            "--disable-extensions",
            f"--user-data-dir={tmp_profile}",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            html_path.resolve().as_uri(),
        ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=45)
            if res.returncode == 0 and pdf_path.exists() and pdf_path.stat().st_size > 10_000:
                print(f"[OK] Saved {pdf_path} via {Path(browser).name} ({pdf_path.stat().st_size:,} bytes)")
            else:
                print(f"[WARN] Headless browser exited {res.returncode}: {res.stderr.strip()[:200]}")
        except subprocess.TimeoutExpired:
            print("[WARN] Headless Edge timed out; HTML is ready at reports/report_findings.html.")


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    examples = json.loads((REPORTS_DIR / "example_reviews_100k.json").read_text(encoding="utf-8"))
    posthoc = json.loads((REPORTS_DIR / "pairwise_posthoc_100k.json").read_text(encoding="utf-8"))

    build_pptx(examples)
    HTML_OUT.write_text(build_report_html(examples, posthoc), encoding="utf-8")
    print(f"[OK] Saved {HTML_OUT} ({HTML_OUT.stat().st_size:,} bytes)")
    compile_pdf(HTML_OUT, PDF_OUT)


if __name__ == "__main__":
    main()
