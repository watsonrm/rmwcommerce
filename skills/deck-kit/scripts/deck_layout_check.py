#!/usr/bin/env python3
"""Layout gate for a rendered deck: text wrapping and lines, checked on the PDF.

Catches the layout failures a token-leak scan cannot see, page by page:
  OFF-SLIDE   a text line runs past the slide edge
  OVERLAP     two text lines overlap
              (a title wrapping into its subtitle, a cover title into the date pill)
  STRUCK      a rule line, or the top/bottom edge of a box, cuts through a text line
              (a two-line heading crossed by its underline, a bullet wrapping into a divider)

Checks the RENDER, not the .pptx XML, because wrapping only exists once a renderer has laid
the text out. Run it on what the reader will see: for a Google Slides deliverable, the PDF
Slides itself exports (File > Download > PDF); for a .pptx, LibreOffice's
render (this script renders a .pptx for you when `soffice` is on PATH).

    python3 deck_layout_check.py deck.pdf            # report; exit 1 on any finding
    python3 deck_layout_check.py deck.pptx           # renders with soffice first
    python3 deck_layout_check.py deck.pdf --json
    python3 deck_layout_check.py --selftest

Needs PyMuPDF (`pip install pymupdf`). Exit codes: 0 clean, 1 findings, 2 cannot run.
"""
import argparse
import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

try:
    import fitz  # PyMuPDF
except ImportError:  # pragma: no cover - reported at run time
    fitz = None

CAP, DESC = 0.72, 0.18  # ink band around the baseline, as a share of font size
MIN_OVERLAP = 0.15   # share of the smaller line's area two lines must share to count
EDGE_INSET = 0.25    # a rule must cross the middle half of a line's height, not graze it
MIN_CROSS_PT = 6.0   # and run under at least this much of the line's width
MIN_RULE_PT = 12.0   # shorter strokes are glyph or icon detail
THIN_PT = 2.0        # a filled rect thinner than this is a rule, not a box


def _lines(page):
    """Visible text lines as (glyph_rect, text).

    The rect is the INK band, built from each span's baseline and font size (cap height
    above, descender below), not the renderer's line box: LibreOffice pads line boxes with
    line spacing, so neighbouring wrapped lines would "overlap" and an underline set just
    below a heading would "strike" it. On the ink band, both renderers agree.
    """
    out = []
    for b in page.get_text("dict")["blocks"]:
        if b.get("type") != 0:
            continue
        for ln in b["lines"]:
            spans = [sp for sp in ln["spans"] if sp["text"].strip()]
            if not spans:
                continue
            r = fitz.Rect()
            for sp in spans:
                x0, _, x1, _ = sp["bbox"]
                base, size = sp["origin"][1], sp["size"]
                r |= fitz.Rect(x0, base - CAP * size, x1, base + DESC * size)
            out.append((r, "".join(sp["text"] for sp in ln["spans"]).strip()))
    return out


def _rules(page):
    """Horizontal segments that can strike text: drawn lines, thin rects, box top/bottom edges."""
    segs = []
    for d in page.get_drawings():
        for item in d["items"]:
            if item[0] == "l":
                # a rule is a STROKED segment with some length. LibreOffice exports title text
                # as fill-only glyph outlines, whose horizontal edges are not rules; Google
                # Slides exports a rule as a stroke with a transparent fill, so test the stroke.
                if "s" not in (d.get("type") or ""):
                    continue
                p, q = item[1], item[2]
                if abs(p.y - q.y) <= 1.0 and abs(p.x - q.x) >= MIN_RULE_PT:
                    segs.append((min(p.x, q.x), max(p.x, q.x), (p.y + q.y) / 2, "line"))
            elif item[0] == "re":
                r = item[1]
                if r.height <= THIN_PT:
                    segs.append((r.x0, r.x1, (r.y0 + r.y1) / 2, "rule"))
                elif (d.get("fill") is not None and r.width < page.rect.width * 0.95
                      and min(d["fill"]) < 0.95 and (d.get("fill_opacity") or 0) > 0.1):
                    # a visible box's edges strike text that crosses them. A full-width band is
                    # a background; a white cell on a white slide, or a transparent text frame
                    # (Google Slides exports every text box as one), cannot be seen.
                    segs.append((r.x0, r.x1, r.y0, "box edge"))
                    segs.append((r.x0, r.x1, r.y1, "box edge"))
    return segs


def check_page(page):
    findings = []
    area = page.rect
    lines = _lines(page)
    for r, text in lines:
        if r.x0 < area.x0 - 1 or r.y0 < area.y0 - 1 or r.x1 > area.x1 + 1 or r.y1 > area.y1 + 1:
            findings.append(("OFF-SLIDE", text))
    for i in range(len(lines)):
        ri, ti = lines[i]
        for j in range(i + 1, len(lines)):
            rj, tj = lines[j]
            inter = ri & rj
            if inter.is_empty:
                continue
            small = min(ri.get_area(), rj.get_area()) or 1
            if inter.get_area() / small >= MIN_OVERLAP:
                findings.append(("OVERLAP", f"{ti!r} / {tj!r}"))
    for x0, x1, y, kind in _rules(page):
        for r, text in lines:
            inset = r.height * EDGE_INSET
            if not (r.y0 + inset < y < r.y1 - inset):
                continue
            if min(x1, r.x1) - max(x0, r.x0) >= MIN_CROSS_PT:
                findings.append(("STRUCK", f"{kind} through {text!r}"))
    seen, uniq = set(), []
    for f in findings:
        if f not in seen:
            seen.add(f)
            uniq.append(f)
    return uniq


def _unhide(path, outdir):
    """Copy of the deck with every slide shown: LibreOffice leaves hidden slides out of the PDF,
    and a hidden slide still has to read cleanly in the editor and when presented."""
    out = os.path.join(outdir, os.path.basename(path))
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        seen = set()
        for item in src.infolist():
            if item.filename in seen:
                continue
            seen.add(item.filename)
            data = src.read(item.filename)
            if re.fullmatch(r"ppt/slides/slide\d+\.xml", item.filename):
                data = data.replace(b' show="0"', b"")
            dst.writestr(item, data)
    return out


def render_pptx(path, outdir):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        sys.exit("deck_layout_check: no soffice on PATH to render the .pptx; pass a PDF instead (exit 2)")
    path = _unhide(path, outdir)
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", outdir, path],
                   check=True, capture_output=True)
    pdf = os.path.join(outdir, os.path.splitext(os.path.basename(path))[0] + ".pdf")
    if not os.path.exists(pdf):
        sys.exit("deck_layout_check: soffice produced no PDF (exit 2)")
    return pdf


def check(path):
    with tempfile.TemporaryDirectory() as tmp:
        pdf = render_pptx(path, tmp) if path.lower().endswith((".pptx", ".odp")) else path
        doc = fitz.open(pdf)
        return {i + 1: f for i, page in enumerate(doc) if (f := check_page(page))}, len(doc)


def report(findings, n):
    """Printable report lines for a check result."""
    lines = [f"slide {page:>3}  {kind:<9} {detail}"
             for page, fs in findings.items() for kind, detail in fs]
    total = len(lines)
    lines.append(f"deck-layout: {total} finding(s) on {len(findings)} of {n} slides"
                 + ("" if total else " — clean"))
    return lines


def selftest():
    doc = fitz.open()
    clean = doc.new_page(width=720, height=405)
    clean.insert_text((40, 60), "A heading that fits", fontsize=24)
    clean.draw_line((40, 75), (400, 75))
    clean.insert_text((40, 120), "Body text below the rule", fontsize=12)

    struck = doc.new_page(width=720, height=405)
    struck.insert_text((40, 60), "Heading line one", fontsize=24)
    struck.draw_line((40, 53), (400, 53))             # underline drawn through the text

    overlap = doc.new_page(width=720, height=405)
    tw = fitz.TextWriter(overlap.rect)
    tw.append((40, 60), "Title that wrapped", fontsize=24)
    tw.write_text(overlap)
    tw2 = fitz.TextWriter(overlap.rect)
    tw2.append((45, 62), "Subtitle underneath", fontsize=14)
    tw2.write_text(overlap)

    off = doc.new_page(width=720, height=405)
    off.insert_text((600, 60), "This line runs past the slide edge", fontsize=24)

    box = doc.new_page(width=720, height=405)
    box.draw_rect(fitz.Rect(30, 55, 200, 90), fill=(0.2, 0.4, 0.7))
    box.insert_text((40, 62), "Session", fontsize=24)  # the pill's top edge cuts the word

    got = {i + 1: check_page(p) for i, p in enumerate(doc)}
    kinds = {n: {k for k, _ in f} for n, f in got.items()}
    expect = {1: set(), 2: {"STRUCK"}, 3: {"OVERLAP"}, 4: {"OFF-SLIDE"}, 5: {"STRUCK"}}
    ok = all(expect[n] <= kinds[n] and (expect[n] or not kinds[n]) for n in expect)
    for n in expect:
        print(f"  page {n}: expected {sorted(expect[n]) or 'clean'} → got {sorted(kinds[n]) or 'clean'}")
    print("selftest:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path", nargs="?", help="rendered deck .pdf, or a .pptx to render with soffice")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if fitz is None:
        print("deck_layout_check: PyMuPDF is not installed (pip install pymupdf). "
              "Look at every slide by eye instead, and say the gate did not run.", file=sys.stderr)
        return 2
    if a.selftest:
        return selftest()
    if not a.path:
        ap.error("a path is required")
    try:
        findings, n = check(a.path)
    except RuntimeError as e:
        print(f"deck_layout_check: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps({"slides": n, "findings": {str(k): v for k, v in findings.items()}}, indent=2))
    else:
        print("\n".join(report(findings, n)))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
