#!/usr/bin/env python3
"""Story gate for a client deck: reads the deck as a whole, the way the client will.

The copy gate (voice_lint) reads sentences and the layout gate (deck_layout_check) reads
pixels. Neither sees a deck that repeats one slide 22 times, titles that say nothing, or a
deck that keeps describing itself. A 52-slide workshop deck once passed both and still
read like slop. This gate exists for that failure.

HIGH (fails the gate):
  REPEAT       the same sentence on 3+ slides
  NARRATOR     the deck describes itself ("this slide", "hidden slide", "not conclusions")
  HIDDEN       hidden/skipped slides in a client file (facilitator notes go in a separate doc)
  HOMEWORK     attendee asks on a room slide ("Bring:", "bring a laptop") — pre-read email
  TITLE-SLOP   padded or empty title words ("not yet", "in X's favor", "unlock", "key takeaways")
  VOICE        optional: any HIGH from your own voice_lint.py, if one sits next to this file
  FLAT         2+ slides that are one picture with no real text: the
               words are baked into an image and nobody can edit them (.pptx input only)
MED (warns; fails with --strict):
  PHOTO-ONLY   a single picture-only slide (a photo is fine; words inside a picture are not)
  TITLE-LONG   title over 7 words or 50 characters — say the claim on the line under it
  LABEL-TITLE  "Label: Label" title with no number and no verb ("What We Heard: First Themes")
  ECHO         the claim line repeats the title
  TEMPLATE     one slide shape carries 40%+ of a 10+ slide deck
  LABEL-BULLETS most slides are bullets of the form "Label: sentence"
  NUMBERS      4+ figures on a slide with no chart, image or table
  ISO-DATE     2026-11-11 in client text; write November 11

Inputs: a .pptx; a Google Slides presentations.get JSON dump (the Slides MCP read output);
or a storyline outline (.md/.txt), one slide per line as `Title | claim line`, checked
BEFORE anything is built.

    python3 deck_story_check.py deck.pptx
    python3 deck_story_check.py storyline.md          # pre-build headline check
    python3 deck_story_check.py slides.json --json
    python3 deck_story_check.py deck.pptx --internal  # internal deck: hidden/homework allowed
    python3 deck_story_check.py --selftest

Exit codes: 0 clean, 1 findings, 2 cannot run.
"""
import argparse
import json
import re
import sys
from collections import Counter

HIGH = ("REPEAT", "NARRATOR", "HIDDEN", "HOMEWORK", "TITLE-SLOP", "VOICE", "FLAT")
FLAT_COVER = 0.6   # a picture this share of the slide or larger
FLAT_TEXT = 20     # with fewer real text characters than this on the slide

NARRATOR = re.compile(
    r"\bthis (slide|deck|block|presentation)\b|\bhidden slide\b|"
    r"\bquestions to get answered\b|\bnot conclusions\b|\bstated as themes\b|"
    r"\bthemes to test\b|\bthe purpose of this\b|\bwe will (cover|discuss|walk through)\b|"
    r"\bin this (deck|presentation)\b|\bteam only\b|\binternal only\b", re.I)
HOMEWORK = re.compile(
    r"^\s*(bring|please bring|pre-?read|homework)\s*:|\bbring (a|your) laptop\b|"
    r"\blaptop logged in\b", re.I)
TITLE_SLOP = re.compile(
    r"\bnot yet\b|\bin [\w' ]{0,30}favou?r\b|\bfirst read\b|\bshaped\b|\bunlock|\bleverag|"
    r"\blandscape\b|\bkey (takeaways|themes|insights|learnings)\b|\bdeep[- ]dive\b|"
    r"\bat a glance\b|\bholistic\b|\brobust\b|\bsynerg|\bjourney to\b|\bnavigat", re.I)
LABEL_BULLET = re.compile(r"^[A-Z][\w'’&/ -]{1,40}:\s+\S")
ISO_DATE = re.compile(r"\b20\d\d-\d\d-\d\d\b")
FIGURE = re.compile(r"\$?\d[\d,.]*\s*(%|×|x\b|[KMB]\b)|\$\d[\d,.]*")
VERBISH = re.compile(r"\b(is|are|was|were|has|have|fell|rose|grew|drops?|falls?|rises?|"
                     r"takes?|wins?|loses?|needs?|costs?|runs?|holds?|owns?|waits?)\b", re.I)
STOP = set("a an the and or of to in on for with by at from is are be as it its this that".split())


def _norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^\w%$ ]", " ", s.lower())).strip()


def _words(s):
    return [w for w in _norm(s).split() if w not in STOP]


def _sentences(text):
    for part in re.split(r"(?<=[.!?])\s+|\n", text):
        part = part.strip()
        if len(part.split()) >= 6:
            yield _norm(part)


# ── loaders: every input becomes a list of slide dicts ──────────────────────────────────
def _slide(i, title, lines, hidden=False, visuals=0, tables=0, pic_cover=0.0):
    return {"n": i, "title": (title or "").strip(), "lines": [l for l in lines if l.strip()],
            "hidden": hidden, "visuals": visuals, "tables": tables, "pic_cover": pic_cover}


def load_outline(path):
    slides = []
    for raw in open(path, encoding="utf-8"):
        line = raw.strip().lstrip("-*0123456789.) ").strip()
        if not line or line.startswith("#"):
            continue
        title, _, claim = line.partition("|")
        slides.append(_slide(len(slides) + 1, title.strip(" *"), [claim.strip()] if claim else []))
    return slides


def _api_text(t):
    return "".join(e.get("textRun", {}).get("content", "") for e in (t or {}).get("textElements", []))


def load_slides_json(path):
    d = json.load(open(path, encoding="utf-8"))
    d = d.get("content", d)
    slides = []
    for i, s in enumerate(d.get("slides", []), 1):
        texts, visuals, tables = [], 0, 0

        def walk(pes):
            nonlocal visuals, tables
            for pe in pes:
                if "elementGroup" in pe:
                    walk(pe["elementGroup"].get("children", []))
                if "image" in pe or "sheetsChart" in pe or "video" in pe:
                    visuals += 1
                if "table" in pe:
                    tables += 1
                    for row in pe["table"].get("tableRows", []):
                        for c in row.get("tableCells", []):
                            texts.append(_api_text(c.get("text")))
                if "shape" in pe:
                    t = _api_text(pe["shape"].get("text")).strip()
                    if t:
                        texts.append(t)
        walk(s.get("pageElements", []))
        lines = [l.strip() for t in texts for l in t.split("\n") if l.strip()]
        hidden = bool(s.get("slideProperties", {}).get("isSkipped"))
        slides.append(_slide(i, lines[0] if lines else "", lines[1:], hidden, visuals, tables))
    return slides


def load_pptx(path):
    from pptx import Presentation
    from pptx.util import Emu  # noqa: F401  (import check only)
    prs = Presentation(path)
    area = float((prs.slide_width or 1) * (prs.slide_height or 1))
    slides = []
    for i, sl in enumerate(prs.slides, 1):
        title, lines, visuals, tables, cover = "", [], 0, 0, 0.0
        shapes = list(sl.shapes)

        def extent(sh):
            try:
                return min(1.0, (sh.width or 0) * (sh.height or 0) / area)
            except Exception:  # noqa: BLE001
                return 0.0

        def has_picture(shs):
            return any(s.shape_type == 13 or (s.shape_type == 6 and has_picture(s.shapes)) for s in shs)

        def walk(shs, top=True):
            nonlocal visuals, tables, cover
            for sh in shs:
                if sh.shape_type == 6:  # group: its own box stands in for the pictures inside
                    if top and has_picture(sh.shapes):
                        cover = max(cover, extent(sh))
                    walk(sh.shapes, top=False)
                    continue
                if getattr(sh, "has_chart", False) and sh.has_chart:
                    visuals += 1
                if sh.shape_type == 13:  # picture
                    visuals += 1
                    if top:
                        cover = max(cover, extent(sh))
                if getattr(sh, "has_table", False) and sh.has_table:
                    tables += 1
                    for row in sh.table.rows:
                        for c in row.cells:
                            lines.append(c.text)
                elif sh.has_text_frame and sh.text_frame.text.strip():
                    lines.extend(p.text for p in sh.text_frame.paragraphs)
        if sl.shapes.title is not None and sl.shapes.title.text.strip():
            title = sl.shapes.title.text.strip()
            shapes = [s for s in shapes if s.shape_id != sl.shapes.title.shape_id]
        walk(shapes)
        lines = [l.strip() for l in lines if l.strip()]
        if not title and lines:
            title, lines = lines[0], lines[1:]
        hidden = sl._element.get("show") == "0"
        slides.append(_slide(i, title, lines, hidden, visuals, tables, cover))
    return slides


def load(path):
    p = path.lower()
    if p.endswith(".pptx"):
        return load_pptx(path)
    if p.endswith(".json") or p.endswith(".txt") and open(path).read(1) == "{":
        return load_slides_json(path)
    return load_outline(path)


# ── checks ──────────────────────────────────────────────────────────────────────────────
def check(slides, internal=False, voice="counsel"):
    f = []  # (severity_kind, slide_n, text)
    shown = [s for s in slides if not s["hidden"]]

    if not internal:
        for s in slides:
            if s["hidden"]:
                f.append(("HIDDEN", s["n"], s["title"][:70]))

    seen = {}
    for s in shown:
        for sent in set(x for t in [s["title"]] + s["lines"]
                        if not re.match(r"\s*sources?\b", t, re.I) for x in _sentences(t)):
            seen.setdefault(sent, set()).add(s["n"])
    for sent, where in seen.items():
        if len(where) >= 3:
            f.append(("REPEAT", min(where), f"{len(where)} slides: {sent[:80]!r}"))

    for s in shown:
        for t in [s["title"]] + s["lines"]:
            m = NARRATOR.search(t)
            if m:
                f.append(("NARRATOR", s["n"], f"{m.group(0)!r} in {t[:70]!r}"))
            if not internal and HOMEWORK.search(t):
                f.append(("HOMEWORK", s["n"], t[:80]))
            if ISO_DATE.search(t):
                f.append(("ISO-DATE", s["n"], t[:80]))

    for s in shown:
        t = s["title"]
        if not t:
            continue
        m = TITLE_SLOP.search(t)
        if m:
            f.append(("TITLE-SLOP", s["n"], f"{m.group(0)!r} in {t!r}"))
        if len(t.split()) > 7 or len(t) > 50:
            f.append(("TITLE-LONG", s["n"], t))
        if ":" in t:
            head, _, tail = t.partition(":")
            if tail.strip() and not re.search(r"\d", tail) and not VERBISH.search(tail):
                f.append(("LABEL-TITLE", s["n"], t))
        if s["lines"]:
            tw, cw = set(_words(t)), set(_words(s["lines"][0]))
            if len(tw) >= 3 and cw and len(tw & cw) / len(tw) >= 0.75:
                f.append(("ECHO", s["n"], f"{t!r} / {s['lines'][0][:60]!r}"))
        figs = sum(len(FIGURE.findall(x)) for x in [t] + s["lines"])
        if figs >= 4 and not (s["visuals"] or s["tables"]):
            f.append(("NUMBERS", s["n"], f"{figs} figures, no chart/table: {t!r}"))

    content = [s for s in shown if len(s["lines"]) >= 2]
    if len(content) >= 10:
        def sig(s):
            lb = sum(bool(LABEL_BULLET.match(l)) for l in s["lines"])
            return (len(s["lines"]), lb >= 2, bool(s["visuals"] or s["tables"]))
        c = Counter(sig(s) for s in content)
        shape, k = c.most_common(1)[0]
        if k / len(content) >= 0.4:
            f.append(("TEMPLATE", 0, f"{k} of {len(content)} content slides share one shape "
                                     f"({shape[0]} text lines, label bullets={shape[1]}, visual={shape[2]})"))
        lab = sum(1 for s in content if sum(bool(LABEL_BULLET.match(l)) for l in s["lines"]) >= 3)
        if lab / len(content) >= 0.5:
            f.append(("LABEL-BULLETS", 0, f"{lab} of {len(content)} slides are 'Label: sentence' bullet lists"))
    # A slide that is one big picture with no real text cannot be edited, and the layout gate
    # passes it (it reads text off the render, and a picture has none). One such slide can be
    # a deliberate photo; two or more means the deck was flattened.
    flat = [s for s in shown if s.get("pic_cover", 0) >= FLAT_COVER
            and len(" ".join([s["title"]] + s["lines"]).strip()) < FLAT_TEXT]
    if len(flat) >= 2:
        for s in flat:
            f.append(("FLAT", s["n"], f"one picture covers {s['pic_cover']:.0%} of the slide and "
                                      "there is no real text: rebuild as text boxes over a "
                                      "text-free background"))
    elif flat:
        s = flat[0]
        f.append(("PHOTO-ONLY", s["n"], f"one picture covers {s['pic_cover']:.0%}, no text: "
                                        "fine for a photo, wrong if the words are in the picture"))
    if voice:
        f.extend(voice_findings(slides, voice))
    return f


def voice_findings(slides, channel="counsel"):
    """Your voice rules (voice_lint.py HIGH findings) over every word on the slides, as ONE
    text: per-box checks skip short text, and a deck is nothing but short boxes."""
    try:
        import voice_lint
    except ImportError:
        return []  # no voice_lint.py next to this file: the voice check is optional
    text = "\n".join(t for s in slides if not s["hidden"] for t in [s["title"]] + s["lines"])
    out = []
    for hit in voice_lint.lint(text, flavor=channel):
        if str(hit.get("severity", "")).upper() != "HIGH":
            continue
        out.append(("VOICE", 0, f"{hit.get('rule') or hit.get('label')}: {str(hit.get('match', ''))[:60]!r}"))
    return out


def report(findings, n, as_json=False):
    hi = [x for x in findings if x[0] in HIGH]
    if as_json:
        print(json.dumps({"slides": n, "high": len(hi), "findings":
                          [{"kind": k, "slide": s, "text": t} for k, s, t in findings]}, indent=1))
        return
    for k, s, t in sorted(findings, key=lambda x: (x[0] not in HIGH, x[1])):
        sev = "🔴" if k in HIGH else "🟡"
        where = f"slide {s}" if s else "deck"
        print(f"  {sev} {k:<13} {where:<9} {t}")
    print(f"\n{n} slides · {len(hi)} HIGH · {len(findings) - len(hi)} MED"
          + ("" if findings else " · clean"))
    if findings:
        print("Fix every 🔴. Then read the titles in order, as the client will, before calling it done.")


def selftest():
    bad = [_slide(i, "Drill-in: Welcome and Objectives",
                  ["Hidden slide, team only. The questions to get answered in this session.",
                   "Ownership: who is the executive sponsor for the work in Phase 1?",
                   "Fixed vs open: which spend lines can move in FY27 and which cannot?",
                   "Bring: what spend and headcount are open for discussion today."],
                  hidden=(i % 2 == 0)) for i in range(1, 25)]
    bad.append(_slide(13, "Renewal and share are working in the brand's favor",
                      ["Day 1: Wednesday 2026-11-11", "ROAS 13.4× to 9.2×, 45% more spend, $420K, 30%"]))
    good = [_slide(1, "The Cost of Doing Nothing",
                   ["The active customer file peaked in 2024 and has fallen 18% since."], visuals=1),
            _slide(2, "Retention Is One Person", ["One person owns email, SMS, CRM and direct mail."]),
            _slide(3, "Six Weeks for a Copy Change", ["Most site changes wait on engineering."])]
    kinds = {k for k, _, _ in check(bad, voice=None)}
    need = {"HIDDEN", "REPEAT", "NARRATOR", "HOMEWORK", "TITLE-SLOP", "LABEL-TITLE",
            "ISO-DATE", "NUMBERS", "TEMPLATE", "LABEL-BULLETS", "TITLE-LONG"}
    ok = need <= kinds and not check(good, voice=None)
    if not ok:
        print("missing:", need - kinds, "| good deck findings:", check(good, voice=None))
    internal_kinds = {k for k, _, _ in check(bad, internal=True, voice=None)}
    ok = ok and "HIDDEN" not in internal_kinds and "HOMEWORK" not in internal_kinds
    flat = [_slide(i, "", [], visuals=1, pic_cover=1.0) for i in (1, 2, 3)]
    overlay = [_slide(i, "Trusted Home for eCommerce", ["Readers who run the business."],
                      visuals=1, pic_cover=1.0) for i in (1, 2, 3)]
    one_photo = good + [_slide(4, "", [], visuals=1, pic_cover=1.0)]
    fk = lambda d: {k for k, _, _ in check(d, voice=None)}  # noqa: E731
    flat_ok = ("FLAT" in fk(flat) and not ({"FLAT", "PHOTO-ONLY"} & fk(overlay))
               and fk(one_photo) == {"PHOTO-ONLY"})
    if not flat_ok:
        print("flat check:", fk(flat), fk(overlay), fk(one_photo))
    ok = ok and flat_ok
    print("selftest:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path", nargs="?", help=".pptx, Slides JSON dump, or storyline outline")
    ap.add_argument("--internal", action="store_true", help="internal deck: hidden slides and asks allowed")
    ap.add_argument("--strict", action="store_true", help="MED findings fail too")
    ap.add_argument("--channel", default="counsel", help="register passed to your voice_lint.py, if you have one")
    ap.add_argument("--no-voice", action="store_true", help="skip the voice check")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.path:
        ap.error("a path is required")
    try:
        slides = load(a.path)
    except Exception as e:  # noqa: BLE001
        print(f"cannot read {a.path}: {e}", file=sys.stderr)
        return 2
    findings = check(slides, internal=a.internal, voice=None if a.no_voice else a.channel)
    report(findings, len(slides), a.json)
    fail = [x for x in findings if a.strict or x[0] in HIGH]
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
