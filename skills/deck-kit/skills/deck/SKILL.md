---
name: deck
description: >
  Build a presentation deck from your own template, storyline first. Use when asked to make,
  build or draft a deck, presentation, pitch, readout or slides for a customer, a board or a
  team. Writes the storyline for approval before any slide exists, clones the template instead
  of drawing slides, charts every trend, and runs the story and layout checks before handing
  the deck back.
---

# Deck

Read every section before writing a line of slide copy or code.

## Settings (fill these in once)

- Template: `~/decks/template.pptx` (your company template; never edit it in place)
- Scripts: `~/.claude/skills/deck/scripts/`
- Prompts: `~/.claude/skills/deck/prompts/`
- Output folder: `~/decks/out/`

## Tools by job

Use these. Do not improvise another route for a job listed here.

| Job | Use | Not this |
|---|---|---|
| Read an existing deck (layouts, placeholders, what a slide holds) | python-pptx, or Anthropic's `pptx` skill if installed | Guessing from a screenshot |
| Build the deck | python-pptx: clone the template's slides, replace text runs | Drawing slides from scratch, or HTML exported as slide pictures |
| Charts | matplotlib in the template palette, placed as an image; a native python-pptx chart when someone must edit the numbers | Bullets for a trend |
| Render to check | LibreOffice headless (`soffice --headless --convert-to pdf`), then `pdftoppm -png` for images | Reading the .pptx XML and assuming the layout |
| Layout check | `scripts/deck_layout_check.py` on the PDF (PyMuPDF) | Looking at one slide |
| Put the deck in Google Slides | Drive API `files.create`, multipart upload, metadata `mimeType: application/vnd.google-apps.presentation` (Drive converts on import) | Uploading the .pptx unconverted |
| Replace a deck already shared | Drive API `files.update` with new media on the same file ID, so links keep working | A new file with a new link |
| Edit text in a live Google Slides deck | Slides API `presentations.batchUpdate` with `replaceAllText` requests | Downloading, editing the .pptx and re-uploading |
| Check what Slides actually drew | Drive API `files.export` with `mimeType=application/pdf`, then the layout check on that PDF | Trusting the LibreOffice render for a Slides deck |
| Deck lives in PowerPoint and a person is editing | Anthropic's Claude for PowerPoint add-in, which reads the slide master | Rebuilding the file outside PowerPoint |

A Google connector that cannot do one of these (most have only a few Slides tools) is not a
reason to skip the step: call the REST API with the same login.

## Step 1: Material

Read what the deck has to stand on: transcripts, data, documents. Do not start without it. A
deck built from general knowledge is the average deck.

## Step 2: Storyline, approved before any slide

Write a plain file, `storyline.md`:

```
Argument: <one sentence the whole deck makes>

Short Title | one-sentence claim, with the number | visual and its source
...
```

Rules:
- Titles are 2 to 6 plain words in Title Case. No "Label: Label" titles ("Key Findings: Retention").
- The claim is one sentence under the title, with the number where there is one.
- Every trend or comparison is a chart, tiles or a table. Three or more numbers means a visual.
- Each section ends on a slide that says what the section means.
- The last slides ask for the decisions, out loud.
- No slide talks about the deck, the session or itself.

Run the story check on the outline, fix every red finding, then show it and wait for approval:

```bash
python3 scripts/deck_story_check.py storyline.md
```

## Step 3: Build from the template

Clone the template's layouts with python-pptx and replace placeholder text at the run level,
so each run keeps its font, size and color. Never build a slide from scratch and never place a
slide as one picture: the template's shapes, logos and backgrounds are the only design source.
Charts are drawn with matplotlib in the template's palette and placed as images; any marker
someone may need to move goes on top as a native shape.

## Step 4: Check

```bash
python3 scripts/token_scan.py out/deck.pptx           # no {{TOKEN}} left behind
python3 scripts/deck_story_check.py out/deck.pptx     # the deck read as one piece
python3 scripts/deck_layout_check.py out/deck.pptx    # text off slide, overlaps, rules through text
```

Fix every red finding. The usual layout fix is shorter text, never a smaller font. If the deck
will live in Google Slides, upload it, download Google's PDF (File > Download > PDF) and run the
layout check on that PDF too, because Slides wraps text differently.

## Step 5: Look

Render every slide to an image and read them in order, titles first, as the audience will.
Every problem you find that the checks missed goes into Traps below, the same day.

## Step 6: High-stakes review

For a board deck, or any deck where a wrong number costs credibility, run two reviewers in
fresh subagents with no memory of the build, then sort the rehearsal feedback:

- `prompts/fact-check.md`, with the source files attached
- `prompts/red-team.md`, with the readers named and what they have said in writing attached
- `prompts/rehearsal.md`, with the run-through transcript

Show every finding to the person who asked. They decide what changes.

## Traps in this template

(Empty to start. Add each one as you find it: the title that wraps into a rule, the layout
with a hidden chart slot, the decorative shape that reads as content.)
