"""Build stakeholder-ready 100k Findings Report (HTML + PDF) with all 7 charts embedded.

Outputs:
    reports/findings_report.html
    reports/findings_report.pdf  (via WeasyPrint if installed, or headless Edge/Chrome)
"""

from __future__ import annotations

import base64
import json
import shutil
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
IMAGES_DIR = PROJECT_ROOT / "docs" / "images"
REPORTS_DIR = PROJECT_ROOT / "reports"


def img_uri(filename: str) -> str:
    data = (IMAGES_DIR / filename).read_bytes()
    return "data:image/png;base64," + base64.b64encode(data).decode("ascii")


def build_html(examples: dict) -> str:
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

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>South African Mobile Banking: App Quality &amp; Customer Feedback</title>
<style>
  @page {{ size: A4 portrait; margin: 13mm 14mm 14mm 14mm; }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Segoe UI", Calibri, Arial, sans-serif;
    color: #142D4E;
    margin: 0; padding: 0;
    font-size: 9.3pt;
    line-height: 1.48;
  }}
  .cover {{
    background: #142D4E;
    color: #FFFFFF;
    padding: 24px 26px;
    border-left: 8px solid #087F8C;
    margin-bottom: 14px;
  }}
  .kicker {{ font-size: 7.6pt; font-weight: 700; letter-spacing: 1.1px; color: #8BB9D8; text-transform: uppercase; margin-bottom: 5px; }}
  .cover h1 {{ margin: 0 0 6px 0; font-size: 20pt; line-height: 1.18; }}
  .cover p {{ margin: 0; font-size: 9.8pt; color: #D8E1EB; }}
  .meta-strip {{
    display: flex; gap: 16px; margin-top: 12px; padding-top: 9px;
    border-top: 1px solid #2463B5; font-size: 7.9pt; color: #E6ECF3;
  }}
  h2 {{
    font-size: 12pt; color: #142D4E;
    margin: 14px 0 6px 0; padding-bottom: 3px;
    border-bottom: 2px solid #087F8C;
    page-break-after: avoid;
  }}
  p {{ margin: 0 0 7px 0; color: #1E3552; }}
  .kpi-row {{ display: flex; gap: 8px; margin: 9px 0 11px 0; page-break-inside: avoid; }}
  .kpi {{
    flex: 1; border: 1px solid #D8E1EB; border-top: 3px solid #087F8C;
    padding: 8px 10px; background: #F4F7FB;
  }}
  .kpi .lbl {{ font-size: 6.8pt; font-weight: 700; color: #3F5873; text-transform: uppercase; }}
  .kpi .val {{ font-size: 13.5pt; font-weight: 700; color: #142D4E; margin: 2px 0; }}
  .kpi .sub {{ font-size: 7.1pt; color: #3F5873; }}
  .callout {{
    background: #E0F1F3; border: 1px solid #A8D0D6; border-left: 4px solid #087F8C;
    padding: 8px 11px; margin: 8px 0 10px 0; font-size: 8.8pt; color: #142D4E;
    page-break-inside: avoid;
  }}
  table {{ width: 100%; border-collapse: collapse; margin: 7px 0 10px 0; font-size: 8.2pt; page-break-inside: avoid; }}
  th {{ background: #142D4E; color: #FFFFFF; text-align: left; padding: 5px 6px; font-weight: 600; }}
  td {{ padding: 5px 6px; border-bottom: 1px solid #D8E1EB; color: #1E3552; }}
  tr:nth-child(even) td {{ background: #F4F7FB; }}
  .num {{ text-align: center; }}
  .hi td {{ background: #E0F1F3 !important; font-weight: 600; color: #142D4E; }}
  .chart {{
    border: 1px solid #D8E1EB; padding: 6px 8px; margin: 8px 0 10px 0;
    background: #FFFFFF; page-break-inside: avoid;
  }}
  .chart img {{ width: 100%; height: auto; display: block; }}
  .cap {{ font-size: 7.5pt; color: #3F5873; margin-top: 3px; }}
  .voices {{ display: flex; gap: 9px; margin: 8px 0 10px 0; page-break-inside: avoid; }}
  .voice {{
    flex: 1; border: 1px solid #D8E1EB; border-top: 3px solid #2463B5;
    padding: 8px 10px; background: #FFFFFF; font-size: 8pt;
  }}
  .voice.amber {{ border-top-color: #A66A12; }}
  .voice.teal {{ border-top-color: #087F8C; }}
  .vk {{ font-size: 6.7pt; font-weight: 700; text-transform: uppercase; color: #087F8C; margin-bottom: 2px; }}
  .vt {{ font-weight: 700; color: #142D4E; margin-bottom: 4px; }}
  .action-grid {{ display: flex; flex-wrap: wrap; gap: 9px; margin-top: 8px; page-break-inside: avoid; }}
  .action-card {{
    width: 48.8%; border: 1px solid #D8E1EB; border-top: 4px solid #142D4E;
    padding: 9px 11px; background: #FFFFFF; font-size: 8.2pt;
  }}
  .action-card.cobalt {{ border-top-color: #2463B5; }}
  .action-card.amber {{ border-top-color: #A66A12; }}
  .action-card.teal {{ border-top-color: #087F8C; }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>
  <div class="cover">
    <div class="kicker">Analyst Findings Report for Stakeholders  |  100,000 Reviews</div>
    <h1>South African Mobile Banking:<br>App Quality &amp; Customer Feedback</h1>
    <p>Plain-English evidence on what frustrates users, which app updates cause problems, and how to improve app quality.</p>
    <div class="meta-strip">
      <span><strong>Reviews:</strong> 100,000 unique (20,000 / bank)</span>
      <span><strong>Period:</strong> Nov 2020 to Dec 2026</span>
      <span><strong>Shared window:</strong> Jun 2024 to Dec 2026</span>
      <span><strong>Prepared by:</strong> Tshepiso Promise Lewele</span>
    </div>
  </div>

  <h2>1. Executive Brief (Read in 60 Seconds)</h2>
  <p>When a mobile banking app update introduces crashes, sign-in trouble, or delayed security codes, customers leave 1-star reviews and contact support. By comparing <strong>star ratings</strong> with <strong>written review wording</strong> across 100,000 public Google Play Store reviews (five unnamed bank groups, A to E), four clear decisions stand out:</p>
  <div class="kpi-row">
    <div class="kpi"><div class="lbl">Unique Reviews</div><div class="val">100,000</div><div class="sub">10 / 10 quality checks passed</div></div>
    <div class="kpi"><div class="lbl">Leading Bank</div><div class="val">Bank E (4.62)</div><div class="sub">Only 5.4% 1-star ratings</div></div>
    <div class="kpi"><div class="lbl">Low Ratings (&le; 2)</div><div class="val">20.1%</div><div class="sub">20,132 unhappy ratings</div></div>
    <div class="kpi"><div class="lbl">Mismatched Reviews</div><div class="val">6,522 (6.5%)</div><div class="sub">2,280 hidden in 4 to 5 stars</div></div>
  </div>
  <div class="callout">
    <strong>Bottom Line:</strong> Roll out app updates gradually with a fast undo plan, make sign-in and security codes rock solid, and check mismatched reviews every week. Together, these actions protect customer trust and help close the gap toward <strong>4.50+ average stars</strong>.
  </div>

  <h2>2. Why Scaling to 100,000 Reviews Changed the Story</h2>
  <p>Our initial 2,500-review snapshot (500 recent reviews per bank) pointed to Bank A as the leader (4.22). Expanding to <strong>20,000 unique reviews per bank</strong> revealed that <strong>Bank E is the decisive benchmark (4.62 overall, 4.63 in the shared 2024 to 2026 window)</strong>, while Bank C recovered meaningfully in recent months (3.79 overall to 4.05).</p>
  <div class="chart">
    <img src="{c19}" alt="Slope chart comparing 2,500 snapshot vs 100,000 full dataset vs recent overlap">
    <div class="cap">Figure 1. Bank rankings shift substantially between a small recent snapshot (n = 2,500) and the full 100,000-review dataset.</div>
  </div>
  <table>
    <thead>
      <tr>
        <th>Bank</th><th class="num">Average Rating</th><th class="num">Review Tone</th>
        <th class="num">1-Star Share</th><th class="num">Low Ratings (&le; 2)</th>
        <th class="num">Mismatched</th><th class="num">Shared Period (2024-06+)</th>
      </tr>
    </thead>
    <tbody>
      <tr class="hi"><td>Bank E</td><td class="num">4.62 / 5</td><td class="num">0.453</td><td class="num">5.35%</td><td class="num">6.47%</td><td class="num">3.71% (741)</td><td class="num">4.63 (n = 18,574)</td></tr>
      <tr><td>Bank A</td><td class="num">4.33 / 5</td><td class="num">0.404</td><td class="num">10.96%</td><td class="num">13.64%</td><td class="num">4.82% (964)</td><td class="num">4.33 (n = 15,576)</td></tr>
      <tr><td>Bank B</td><td class="num">3.84 / 5</td><td class="num">0.280</td><td class="num">21.84%</td><td class="num">26.27%</td><td class="num">8.04% (1,608)</td><td class="num">3.84 (n = 20,000)</td></tr>
      <tr><td>Bank C</td><td class="num">3.79 / 5</td><td class="num">0.286</td><td class="num">22.35%</td><td class="num">26.86%</td><td class="num">8.07% (1,615)</td><td class="num">4.05 (n = 10,746)</td></tr>
      <tr><td>Bank D</td><td class="num">3.77 / 5</td><td class="num">0.284</td><td class="num">23.02%</td><td class="num">27.43%</td><td class="num">7.97% (1,594)</td><td class="num">3.65 (n = 5,095)</td></tr>
    </tbody>
  </table>

  <div class="page-break"></div>

  <h2>3. Ratings Are Sharply Polarised Across Banks</h2>
  <p>Average scores hide how divided customer opinions are. Nearly <strong>1 in 4 reviews</strong> for Banks B, C, and D is a <strong>1-star rating</strong> (21.8% to 23.0%), compared with just <strong>5.4% for Bank E</strong>. Pairwise statistical testing confirms 9 of 10 bank pairs differ meaningfully; only <strong>Bank C vs. Bank D</strong> (p = 0.926) are tied across the full dataset.</p>
  <div class="chart">
    <img src="{c17}" alt="Diverging stacked bar chart showing rating polarisation">
    <div class="cap">Figure 2. Diverging star-rating distribution centred on 3 stars (neutral). Negative ratings extend left; positive ratings extend right.</div>
  </div>
  <div class="chart">
    <img src="{c14}" alt="100k cohort benchmarks with confidence intervals">
    <div class="cap">Figure 3. Average star rating (with 95% confidence range), low-rating share, and mismatched review rate across all five banks.</div>
  </div>

  <h2>4. Monthly Trends (Fair Shared Period: June 2024 to December 2026)</h2>
  <p>Because quieter apps stretch further back in time (Bank D to Nov 2020 vs. Bank B to Jun 2024), comparing trends inside the shared <strong>June 2024 to December 2026 period (69,991 reviews)</strong> keeps every bank on an equal footing.</p>
  <div class="chart">
    <img src="{c15}" alt="Monthly average star rating and low-rating share inside the shared 5-bank period">
    <div class="cap">Figure 4. Bank E stays consistently near 4.63 stars and below 10% low ratings; Bank D carries the highest recent low-rating share (30.8%).</div>
  </div>

  <div class="page-break"></div>

  <h2>5. What Breaks &amp; Where Complaints Overlap</h2>
  <p>Filtering strictly to <strong>1- and 2-star reviews</strong> isolates true complaints. Stability &amp; Updates drive the largest volume (Bank B: 2,237; Bank D: 2,120; Bank C: 1,621), while specific updates spike above 60% low ratings (<code>v3.39.2</code>: 68.6%, <code>v3.1.5</code>: 68.3%, <code>v3.1.7</code>: 67.3%). Crucially, <strong>1,316 negative reviews</strong> report <em>both</em> update trouble and card/sign-in trouble in the same message.</p>
  <div class="chart">
    <img src="{c16}" alt="Friction counts and most flagged app versions">
    <div class="cap">Figure 5. Operational complaint counts alongside the eight app versions with the highest low-rating share (at least 100 reviews each).</div>
  </div>
  <div class="chart">
    <img src="{c20}" alt="Overlapping complaints in 1- and 2-star reviews">
    <div class="cap">Figure 6. Co-occurrence matrix inside 1- and 2-star reviews. Diagonal shows total complaints per topic; off-diagonal shows pairs mentioned together.</div>
  </div>

  <div class="page-break"></div>

  <h2>6. Mismatched Reviews &amp; Real Customer Voices</h2>
  <p>Automated wording checks flagged <strong>6,522 reviews (6.5%)</strong> where the star rating and written comment disagree: <strong>2,280 high-star reviews with negative wording</strong> (hidden complaints) and <strong>4,242 low-star reviews with positive wording</strong> (accidental ratings or sarcasm).</p>
  <div class="chart">
    <img src="{c18}" alt="Star rating vs written review tone matrix">
    <div class="cap">Figure 7. Full 5 x 3 matrix comparing star ratings with written review tone across 100,000 reviews. Dashed boxes mark flagged mismatches.</div>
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

  <h2>7. Recommended Action Plan</h2>
  <div class="action-grid">
    <div class="action-card">
      <div class="vk" style="color:#142D4E;">1. High Priority &bull; Mobile Engineering</div>
      <div class="vt">Release Updates Gradually &amp; Catch Bad Builds</div>
      Roll out updates in stages (5% &rarr; 25% &rarr; 100%), watch low ratings per app version daily, and keep a fast undo plan.<br>
      <strong>Suggested goal:</strong> App stays open 99.5%+; undo in &lt; 30 min; low ratings &le; 10%.
    </div>
    <div class="action-card cobalt">
      <div class="vk" style="color:#2463B5;">2. High Priority &bull; Security &amp; Cards Team</div>
      <div class="vt">Harden Sign-In, Security Codes &amp; Card Controls</div>
      Add backup security code delivery, clearer error messages, and self-service card freeze and limits before release.<br>
      <strong>Suggested goal:</strong> Payment success 99.8%+; sign-in failures &lt; 1%.
    </div>
    <div class="action-card amber">
      <div class="vk" style="color:#A66A12;">3. Medium Priority &bull; Customer Support</div>
      <div class="vt">Check Mismatched Feedback Every Week</div>
      Review flagged high-star negative comments weekly (2,280 total) and complete the 200-review manual check sample.<br>
      <strong>Suggested goal:</strong> Check 100% weekly within 5 business days; rate &le; 5%.
    </div>
    <div class="action-card teal">
      <div class="vk" style="color:#087F8C;">4. Ongoing &bull; Product &amp; Leadership</div>
      <div class="vt">Close the Gap With the Leading Bank</div>
      Aim to match Bank A (4.33) first, then build toward Bank E (4.62) by keeping updates steady and limiting unwanted alerts.<br>
      <strong>Suggested goal:</strong> Average rating 4.50+; notification turn-off rate &lt; 10%.
    </div>
  </div>

  <h2>8. Scope, Quality &amp; Next Steps</h2>
  <p>Public Play Store reviews reflect users who chose to post feedback, not market share, revenue share, or every active customer. Automated checks passed <strong>10 / 10</strong> (`src/validate_pipeline.py`), with zero leaked emails or phone numbers. Technical formulas, pairwise test tables, and database design live in <code>docs/METHODOLOGY.md</code> and <code>docs/DATA_DICTIONARY.md</code>. Explore interactively in <code>streamlit_app.py</code>.</p>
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


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    examples = json.loads((REPORTS_DIR / "example_reviews_100k.json").read_text(encoding="utf-8"))
    html_path = REPORTS_DIR / "findings_report.html"
    pdf_path = REPORTS_DIR / "findings_report.pdf"
    html_path.write_text(build_html(examples), encoding="utf-8")
    print(f"[OK] Saved {html_path} ({html_path.stat().st_size:,} bytes)")

    try:
        from weasyprint import HTML  # type: ignore
        HTML(filename=str(html_path)).write_pdf(str(pdf_path))
        print(f"[OK] Saved {pdf_path} via weasyprint ({pdf_path.stat().st_size:,} bytes)")
        return
    except ImportError:
        pass

    browser = find_browser()
    if not browser:
        print("[WARN] No PDF engine found. Open findings_report.html and Print to PDF.")
        return
    try:
        res = subprocess.run(
            [browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
             f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri()],
            capture_output=True, text=True, check=False, timeout=60,
        )
        if res.returncode == 0 and pdf_path.exists():
            print(f"[OK] Saved {pdf_path} via {Path(browser).name} ({pdf_path.stat().st_size:,} bytes)")
        else:
            print(f"[WARN] PDF export failed ({res.stderr.strip()}). Use Print to PDF from Edge.")
    except subprocess.TimeoutExpired:
        print("[WARN] Headless Edge timed out in sandbox; open findings_report.html in Edge and Print to PDF.")


if __name__ == "__main__":
    main()
