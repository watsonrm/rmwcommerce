#!/usr/bin/env python3
"""Fail if any {{PLACEHOLDER}} survived in a deck: on a slide or in the speaker notes.

    python3 token_scan.py deck.pptx     # exit 1 and list each leak; exit 0 when clean
"""
import re
import sys

from pptx import Presentation

TOKEN = re.compile(r"\{\{[A-Z0-9_]+\}\}")
leaks = []
for i, slide in enumerate(Presentation(sys.argv[1]).slides, 1):
    texts = [t.text or "" for t in slide._element.iter() if t.tag.endswith("}t")]
    if slide.has_notes_slide:
        texts.append(slide.notes_slide.notes_text_frame.text)
    leaks += [(i, m) for t in texts for m in TOKEN.findall(t)]
for i, m in leaks:
    print(f"slide {i}: {m}")
print("clean" if not leaks else f"{len(leaks)} placeholder(s) left")
sys.exit(1 if leaks else 0)
