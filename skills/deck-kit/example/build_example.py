"""Before/after example slides for the deck article. Invented data, labelled as such.

    python3 build_example.py <outdir>
Writes before.pptx, after.pptx and chart.png into <outdir>.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

OUT = sys.argv[1]
NAVY, ACCENT, GREY, DARK = "1F3D6E", "478ABE", "434343", "061F32"
W, H = Inches(10), Inches(5.625)


def rgb(h):
    return RGBColor.from_string(h)


def deck():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    return prs, prs.slides.add_slide(prs.slide_layouts[6])


def text(slide, x, y, w, h, s, size, color=DARK, bold=False, font="Open Sans"):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    lines = s if isinstance(s, list) else [s]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text = line
        r.font.size, r.font.bold, r.font.name = Pt(size), bold, font
        r.font.color.rgb = rgb(color)
        p.space_after = Pt(6)
    return tb


# ── BEFORE: what "make me a slide about retention" usually returns ───────────────────
prs, s = deck()
text(s, 0.4, 0.3, 9.2, 0.7, "Key Findings: Customer Retention Landscape", 26, NAVY, True, "Montserrat")
text(s, 0.5, 1.2, 9.0, 4.0, [
    "• This slide summarizes the key retention insights from our analysis",
    "• Repeat customer share declined from 41% to 29% over six quarters",
    "• Loyalty members acquired via coupon show 1.2 average orders vs 2.8 for others",
    "• Retention is a critical lever for sustainable, profitable growth",
    "• Opportunity to leverage personalization to unlock repeat revenue",
    "• Next steps: further analysis recommended",
], 16, GREY)
prs.save(os.path.join(OUT, "before.pptx"))

# ── the chart, drawn in code in the deck palette ──────────────────────────────────────
for f in ("~/Library/Fonts/OpenSans-Variable.ttf", "~/Library/Fonts/Montserrat-Variable.ttf"):
    p = os.path.expanduser(f)
    if os.path.exists(p):
        font_manager.fontManager.addfont(p)
plt.rcParams["font.family"] = "Open Sans"
q = ["Q1 25", "Q2 25", "Q3 25", "Q4 25", "Q1 26", "Q2 26"]
v = [41, 39, 37, 34, 31, 29]
fig, ax = plt.subplots(figsize=(6.2, 3.6), dpi=200)
ax.plot(q, v, color="#" + NAVY, lw=3, marker="o", ms=6)
for i in (0, len(v) - 1):
    ax.annotate(f"{v[i]}%", (i, v[i]), textcoords="offset points", xytext=(0, 10),
                ha="center", fontsize=13, fontweight="bold", color="#" + NAVY)
ax.set_ylim(20, 46)
ax.set_ylabel("Repeat customers, % of orders", fontsize=10, color="#" + GREY)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.tick_params(colors="#" + GREY, labelsize=10)
ax.grid(axis="y", color="#DEE7F0")
fig.tight_layout()
chart = os.path.join(OUT, "chart.png")
fig.savefig(chart, transparent=False, facecolor="white")

# ── AFTER: short title, rule, one-sentence claim, the chart, a source line ────────────
prs, s = deck()
text(s, 0.26, 0.09, 9.4, 0.5, "Repeat Buyers Are Leaving", 18, NAVY, False, "Montserrat")
rule = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(0.30), Inches(0.62), Inches(9.71), Inches(0.62))
rule.line.color.rgb, rule.line.width = rgb(NAVY), Pt(1.5)
box = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.30), Inches(0.72), Inches(9.41), Inches(0.46))
box.fill.solid()
box.fill.fore_color.rgb = rgb("FFFFFF")
box.line.color.rgb, box.line.width = rgb("264072"), Pt(0.75)
box.shadow.inherit = False
tf = box.text_frame
tf.margin_left = Inches(0.12)
tf.paragraphs[0].alignment = PP_ALIGN.LEFT
r = tf.paragraphs[0].add_run()
r.text = "Repeat customers fell from 41% to 29% of orders in six quarters."
r.font.size, r.font.name, r.font.color.rgb = Pt(12), "Open Sans", rgb(DARK)
s.shapes.add_picture(chart, Inches(0.45), Inches(1.35), width=Inches(6.2))
text(s, 6.9, 1.6, 2.8, 0.5, "−12 pts", 34, ACCENT, True, "Open Sans")
text(s, 6.9, 2.35, 2.8, 1.2, "Coupon joiners average 1.2 orders. Everyone else averages 2.8.", 13, GREY)
text(s, 0.4, 5.15, 9.2, 0.3, "Source: order history, Q1 2025 to Q2 2026. Illustrative data.", 9, GREY)
prs.save(os.path.join(OUT, "after.pptx"))
print("ok")
