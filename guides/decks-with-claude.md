---
title: "How I Make Decks with Claude That Don't Read Like Slop"
description: "My end-to-end setup for building presentation decks with Claude: evidence first, a storyline of claims approved before any slide exists, a brand template Claude clones instead of drawing, charts written as code, three gates that read the deck the way the audience will, a verification pass (fact-check, red team, rehearsal), and delivery to Google Slides."
date: 2026-12-08
author: Rick Watson
agent_friendly: true
keywords: verify a presentation, deck verification, deck QA, deck fact-check, red team a presentation, presentation rehearsal feedback, Claude slides, make a deck with Claude, Claude PowerPoint, Claude Google Slides, AI presentation slop, python-pptx template, slide storyline, deck quality checks, Claude Code presentations
---

# How I Make Decks with Claude That Don't Read Like Slop

**Claude makes bad slides when you ask it for slides. Ask it for the argument first.**

*By [Rick Watson](https://rmwcommerce.com) · Published 2026-12-08 · Updated 2026-12-08*

> © 2026 Rick Watson / RMW Commerce Consulting. All rights reserved on original commentary. See [Sources & Attribution](#sources--attribution). Quoting brief excerpts with attribution is fine. Republishing in whole or in substantial part requires written permission: rick@rmwcommerce.com.

## TL;DR: what's in it for you

- It applies to any deck: an update for your own team, work for a client, or a talk.
- A deck is an argument with pictures. "Make me a deck about X" asks Claude to invent the argument, the evidence and the design at once, so it returns the average deck: topic titles, bullet lists, one layout repeated forty times.
- It works at three levels: the Claude desktop app with two prompts you can paste, Claude Code with a skill and checking scripts, and my full setup.
- My setup splits the job into eight steps, and slides do not appear until step four. Most of the quality comes from the first two: real material, and a storyline of claims I approve before anything is built.
- Claude never draws the brand. It clones a template and replaces text, because custom shapes and logos do not survive being regenerated.
- Numbers are drawn in code: charts in the brand palette, and diagrams rendered from HTML, usually in several versions so I can pick one.
- Three gates check every deck: copy (voice and names), story (the whole deck read as one piece) and layout (the rendered pages). The story gate exists because a 52-slide deck passed the other two and was, in my words at the time, "truly awful… reads like slop."
- Then someone reads every page as the audience will, because no script can tell you a deck is boring.
- Verification has two tiers. Every deck gets automated checks and a read-through. A deck where a wrong number costs credibility also gets a fact-check and a separate red team before the rehearsal, with prompts you can copy.
- [How I built it](#how-i-built-it) gives the timeline, in the order things broke. [Under the hood](#under-the-hood) covers the skill, the scripts, the cloning code, the layout gate's measurements and the HTML-to-editable converter.

### Where to spend your time

| If you… | Do this first |
|---|---|
| Ask Claude for slides and get bullet lists | Stop. Have it write the storyline as `Title \| one-sentence claim` per slide, and edit that |
| Get decks that look generic | Give Claude your real template to clone. Never let it rebuild your design from scratch |
| Have good content that still reads flat | Chart every trend. Three or more numbers on a slide means a visual |
| Ship decks with text running off the page | Check the rendered output, and check it in the app the reader will open |
| Get one good deck, then a bad one | Turn each thing you hated into a check that runs on every deck |
| Present to a board or anyone who will check your numbers | Verify it: a fact-check and a separate red team before you rehearse |

## What the difference looks like

Two versions of one slide, with invented data. The first is what "make me a slide about retention" usually returns. The second carries the same facts, built the way this article describes.

![Before: a label title, six bullets, and a first line that describes the slide.](images/client-decks/before.png)

![After: a short title, the claim in one sentence, the trend as a chart, and one number pulled out.](images/client-decks/after.png)

Both went through my checks. My story check flags the first slide five times: "This slide summarizes," the label title, and banned words in the title and the bullets. The kit's version flags three, because it runs without my voice linter. The layout check passes it, because nothing overlaps or runs off the page. A slide can be laid out perfectly and still say nothing. The second slide passes both.

## Pick your level

Most of this works at three levels. Start where you are and take what fits.

| Level | You use | What you get from this article |
|---|---|---|
| 1 | The Claude desktop app | The storyline-first method, your own template, and a review pass, all by prompt |
| 2 | Claude Code | The same method as a skill, plus scripts that check every deck the same way |
| 3 | My full setup | Everything from [the pipeline](#level-3-my-full-setup) down |

## Level 1: the Claude desktop app

You can get most of the way without writing code.

1. Make a Project for the deck and upload the material: call transcripts, the data, the documents the other side sent. Claude can only write from what it has read.
2. Turn on file creation (Settings › Capabilities › "Create and edit files"). Claude can then [create and edit PowerPoint files](https://anthropic.com/news/create-files) and save them to Google Drive.
3. Ask for the storyline before any slides, with the prompt below. Edit it until the titles read well out loud, then approve it.
4. Upload your company template and tell Claude to build from it: keep its layouts, shapes and fonts, replace the text, and add slides only by copying its own layouts. If your decks live in PowerPoint, the [Claude for PowerPoint](https://claude.com/docs/office-agents/powerpoint) add-in from Anthropic reads the slide master (the layouts and styles built into the file) and makes charts you can edit.
5. Verify it: run the review prompt on the finished deck, fix what it finds, then read every slide yourself. There is no layout check at this level, so open the file in the app your audience will use and look at every page.

The storyline prompt:

```
I'm building a deck for [audience] to decide [decision]. Use the files in this project.
Don't make slides yet. Write the storyline:
1. One sentence: the argument the whole deck makes.
2. One line per slide: Short Title (2 to 6 words) | one-sentence claim, with the number |
   the visual (chart, tiles, table, diagram or quote) and the file it comes from.
Rules: no label titles like "Key Findings". No slide about the deck itself.
Every trend is a chart. Each section ends on what it means.
The last slides ask for the decisions.
```

The review prompt:

```
Review this deck the way [audience] will read it. List every failure by slide number:
- The title is 2 to 6 plain words, with the claim in one sentence under it.
- No slide talks about the deck ("this slide", "today we will", "key takeaways").
- Three or more numbers on a slide are shown as a chart, tiles or a table.
- No sentence appears on three or more slides.
- One layout does not carry most of the deck.
- Each section ends on what it means, and the deck asks for decisions.
- Every word is editable text, never part of a picture.
Then read the titles in order and tell me whether they make one argument.
```

Both prompts can become a skill. The app accepts [custom skills uploaded as a ZIP](https://support.claude.com/en/articles/12512180), so you write the rules once and stop pasting them.

## Level 2: Claude Code

At this level the prompts become a skill, and the review becomes scripts that check every deck the same way.

1. Write a deck skill. A `SKILL.md` in `~/.claude/skills/deck/` with the storyline prompt, the path to your template, the rule to clone and never draw, and an empty section for traps. The description line decides when it loads, so name the phrases you actually use ("build a deck for…").
2. Build from the template with python-pptx. Clone layouts and replace placeholder text, as shown in [Cloning a slide](#cloning-a-slide). Then scan for any `{{TOKEN}}` left behind.
3. Find your traps. Render the deck to PDF, turn the pages into images, and look. Every problem goes into the skill's traps section the same day: the title that wraps into a rule, the layout with a hidden chart slot, the decorative shape that reads as content.
4. Turn the review into a script. Start with the rules a pattern can catch. Three of mine:

```python
NARRATOR = re.compile(r"\bthis (slide|deck|presentation)\b|\bwe will (cover|discuss)\b"
                      r"|\bin this (deck|presentation)\b|\bkey (takeaways|themes)\b", re.I)
# a title over 7 words or 50 characters: the claim belongs on the line under it
too_long = len(title.split()) > 7 or len(title) > 50
# one slide shape carrying 40% or more of a 10+ slide deck: a form, not an argument
template = len(content) >= 10 and most_common_shape / len(content) >= 0.4
```

5. Check the render. Read every text line's position from the PDF with PyMuPDF, and flag text off the slide, lines that overlap and rules that cross text. [How the layout gate measures](#how-the-layout-gate-measures) has the numbers that work.
6. Ship to Slides. Upload the .pptx to Drive with conversion, then run the layout check again on Google's own PDF export, because Slides wraps text differently.

Tell the agent which tool does which job. Left to choose, it improvises, and the improvised route is where decks go wrong. The kit's skill carries this table:

| Job | Use |
|---|---|
| Read an existing deck | python-pptx, or the [pptx skill](https://github.com/anthropics/skills) from Anthropic |
| Build the deck | python-pptx, cloning the template's slides |
| Charts | matplotlib in the template palette; a native chart when someone must edit the numbers |
| Render to check | LibreOffice headless to PDF, then `pdftoppm` for images |
| Put the deck in Google Slides | Drive API `files.create` with the Slides MIME type, so Drive converts on import |
| Replace a shared deck | Drive API `files.update` on the same file ID, so links keep working |
| Edit text in a live Slides deck | Slides API `batchUpdate` with `replaceAllText` |
| Check what Slides drew | Drive API `files.export` to PDF, then the layout check |
| Deck being edited in PowerPoint | The Claude for PowerPoint add-in from Anthropic |

Most Google connectors expose only a few Slides operations. That is a reason to call the REST API with the same login, never a reason to skip the step.

A starter kit ships with this article in [`skills/deck-kit/`](../skills/deck-kit/): this skill, the prompts, the two example slides and three checks (the leftover-placeholder scan, the story check and the layout check). The copy gate needs a voice linter of your own, so it is not in the kit. Add the checks in that order. The leftover-token scan costs ten lines and catches the worst failure, a placeholder left in a finished deck. The story check catches the deck that reads like a form. The layout check catches what only shows up once the text is drawn.

## Why Claude decks look the way they do

Ask a model for a deck on a topic and it fills the shape of every deck it has seen: a title, an agenda, "Key Findings," five bullets per slide, "Next Steps." Each slide is plausible. Together they make no argument, because nobody decided what the argument was.

My best decks share eight traits, and none of them is about fonts:

1. One argument runs through the deck, and every section comes back to it ("one number, four moves").
2. Each slide has a short plain title of two to six words, with one sentence under it that says what is true, with the number.
3. Numbers are drawn as big-number tiles, a projection chart or a diagram. A trend is never a bullet.
4. The audience hears its own voice: their leaders' quotes, and their analyst credited by name.
5. Each section closes on a slide that says what the section means.
6. The stakes are visible. A "Cost of Doing Nothing" projection makes inaction a choice with a price.
7. Every option names what you give up, in a tension box.
8. The deck asks for decisions out loud, on a slide titled "Four Decisions" where most decks would say "Next Steps."

Claude can produce all eight, but it cannot invent the argument, and it cannot get the other seven right without material. The setup gives it both.

## Level 3: my full setup

This is what runs behind my decks, in eight steps.

```
1. Material        transcripts, data, documents   → a searchable notes folder
2. Storyline       Title | claim, per slide        → story gate → I approve
3. Style files     voice → house style → deck style
4. Build           clone the brand template, replace text
5. Draw            charts and diagrams as code, several options
6. Gates           copy · story · layout
7. Verify          render and read every page; for high stakes, fact-check and red team
8. Deliver         Google Slides for decks people edit; HTML → PDF for designed pieces
```

### 1. Material: the deck is only as good as what Claude has read

My calls are recorded, transcribed and filed into a markdown notes folder per project, along with the documents and data the other side sends. A search index sits over that folder, so Claude can find "what did the CFO say about returns" in seconds.

That is why my decks quote people accurately and carry real numbers. Claude writes from the interviews and the data room, the same sources I would use. If you skip this step, no prompt will save the deck. Paste in the transcripts, the spreadsheet and the notes before you ask for anything.

### 2. Storyline: claims first, approved before any slide exists

Most people skip this step, and it matters more than any other. Before building, Claude writes a plain text file with one slide per line:

```
Argument: Repeat buyers are leaving, and the loyalty program is paying them to.

Repeat Buyers Are Leaving | Repeat customers fell from 41% to 29% of orders in six quarters.   [line chart]
Discounts Buy One Order   | Members who joined for a coupon bought once and stopped.            [cohort chart]
The Cost of Doing Nothing | At this rate, repeat revenue halves by 2028.                          [projection]
Three Decisions           | Retire the coupon tier, fund replenishment, name one owner.          [table]
```

*(Illustrative example with invented numbers.)*

Above the list sits the one-line argument, and next to each slide the visual and its source. For a workshop, each learning slide also carries the question for the room. Then I read the titles in order, out loud, the way the audience will. If they read like an outline, they get rewritten before I approve anything.

For a major assessment, this step can run longer than the build. One framing note opened with a single principle: *"We are not delivering bad news. We are giving names to things they already feel."* That line decided the opening slides (leadership's own words on the size of the opportunity) before a single slide existed.

Claude gets titles wrong more than anything else, and in two directions. Label titles ("What We Heard: First Interview Themes") say nothing. Full-sentence titles are too wordy: in a blind test of several models, I rejected every one that used a 20-word sentence as the headline. The rule I kept is a plain title of two to six words, with the claim in one sentence under it.

### 3. Style files: voice, house style, deck style

Claude reads three files before writing a word of slide copy. The voice file covers how I sound to the people reading, which for client work differs from my public voice; my [voice, style and delivery guide](voice-style-and-delivery.md) explains that layer. The house style covers bullets, tables and heading case. The deck style covers what only slides need: the title in Montserrat 18pt, a navy rule under it, the claim in a bordered box below, an all-blue palette, and emphasis shown by the darkest navy. Those measurements come from the slides I liked best, down to the inch.

Claude reads all three in full every time. My worst deck was built from short memory notes that only pointed at these files, and it passed every check anyway.

### 4. Build: clone the template, never draw it

My brand template has custom polygon shapes, diamond motifs and embedded logos. Claude cannot regenerate those, and its attempts come out close but wrong, so the deck skill forbids building slides from scratch. Claude:

1. Opens the template (nine slides: cover, contents, section divider, quote grid, assessment table, two-column, one-column, simple section, close).
2. Clones the layouts the storyline needs.
3. Replaces `{{PLACEHOLDER}}` tokens at the text-run level with [python-pptx](https://python-pptx.readthedocs.io/).
4. Deletes the unused originals and cleans up the file.

The skill also lists every template trap found so far. Each one renders wrong without raising an error:

- A title over about 40 characters wraps to two lines, and the template's rule runs through it.
- The two-column layout has a large chart slot. With no chart in it, it renders as an empty navy box.
- The one-column layout carries a decorative funnel that reads as content on any slide that is not about a funnel.
- On one layout, the steps display in the order 1, 3, 2, 4.

Write yours down, or the next deck will hit every one of them again.

A .pptx file is a zipped bundle of XML, and each title, text box and shape is an element in it with a position, a size, a font and a color. Claude edits those elements directly. Nothing on a finished slide is a picture of text, so every word can be clicked and changed. When a slide needs something the template lacks, Claude adds native text boxes and shapes at measured positions instead of drawing it.

### 5. Draw: numbers become pictures, in code

A trend or a comparison becomes a chart or tiles, and three or more figures on a slide means a visual. Claude writes the charts in matplotlib, in the brand palette, and places each as an image.

Diagrams are HTML, rendered to PNG with headless Chrome. For a maturity framework I asked for options and got five: a grid, a stepped house, a buyer-step line, a classic house and a curve. The first draft, a detailed grid, was too complex, and I chose the curve. Each business's position on it is calculated from a scoring spreadsheet, with the formula on its own tab, so when a rating changes the picture changes with it. Choosing among five versions is faster than fixing one.

Charts and HTML diagrams are the one place a picture lands on a slide, so a label inside them cannot be edited. Where someone needs to move a marker, it goes on top as a native shape.

### 6. Gates: three checks, because each one sees something different

| Gate | What it reads | What it catches |
|---|---|---|
| **Copy** | Every word on the slides and in the speaker notes | Voice rules for the audience; misspelled names, checked against each person's own site; a weekday that does not match its date |
| **Story** | The whole deck as one piece | Slides that are one picture with no real text; the same sentence on three or more slides; the deck describing itself ("this slide", "themes to test"); hidden slides; attendee homework on a room slide; padded titles; one layout carrying 40% or more of the deck; four or more numbers with no visual; ISO dates in client text |
| **Layout** | The rendered pages, as a PDF | Text off the slide, two lines overlapping, a rule or box edge through text |

The story gate also runs on the storyline file from step 2, so the outline I review already passes.

The layout gate checks the rendered pages, because wrapping only exists once something has laid the text out, and it checks the version the reader will open. Google Slides wraps text differently from LibreOffice, so for a Slides deck the gate runs on Google's own PDF export. The upload script runs it automatically.

### 7. Verify: read it, fact-check it, red-team it

Every slide is rendered to an image, and a vision-capable subagent checks each one against the plan, in parallel. Then a person reads the deck end to end, every title in order and then every slide, against the best decks we have made. The gates cannot judge whether a deck is any good. A reader can.

For a board meeting, or any deck where a wrong number costs credibility, verification goes three steps further. Each reviewer starts in a fresh chat or subagent with no memory of the build, so none of them grades work it already agreed with. Their reports are model output too, and they can miss problems or invent them, so I read every finding before acting on it.

1. A fact-check. One reviewer checks every claim on every slide against the primary source and gives it a status: verified, wrong, misleading, unverifiable or stale. Give it the source files; a reviewer without them checks against its own memory. The report opens with the priority fixes, then a table of claim, status, correct value with its source, and the fix.
2. A judgment-risk red team. A second reviewer is told not to recheck numbers. It reads the deck as each person in the room will: the general counsel, the CFO, the CEO, an independent director. Each finding gets a severity, the exact slide text, the reader it lands on, the risk and a rewrite. It also checks the deck against what the audience has already said in writing.
3. A rehearsal. The run-through is recorded, the full transcript is read, and every piece of feedback is sorted into addressed or not yet addressed, with the deck change each one implies.

The reviews propose changes, and I decide which ones go in.

The three prompts, also in the kit's `prompts/` folder:

```
Fact-check this deck. Do not edit it. Use only the source files I attached; if a claim
has no source among them, mark it unverifiable instead of checking it from memory.
Give every claim on every slide a status:
verified | wrong | misleading (true, but a skeptical reader could turn it around) |
unverifiable (only a named person can confirm it) | stale (newer data exists).
Open with the priority fixes, most serious first. Then a table:
slide | claim | status | correct value and its source | suggested fix.
```

```
Red-team this deck for judgment risk. Do not recheck the numbers; someone else does that.
Read it as each person in the room: [general counsel, CFO, CEO, an independent director].
Also check it against what they have already said in writing: [attach their memo or notes].
For each finding give the severity (high: could embarrass someone in the room or create
legal exposure; medium: a fair challenge; low: polish), the exact slide text, which reader
it lands on, the risk, and a rewrite.
```

```
Here is the transcript of our run-through. List every piece of feedback on the deck, with
who gave it if the transcript shows that, and whether the current deck already addresses it.
For each one it does not address, give the slide and the change it implies.
```

### 8. Deliver: put the deck where people will work on it

Decks that people will edit go to Google Slides. Claude builds the `.pptx`, and an upload script sends it to Drive with conversion to Slides ([Drive API import](https://developers.google.com/workspace/drive/api/guides/manage-uploads)). The navy covers, the diamonds and Montserrat all survive the import. Two things did not. One layout imported with a visible placeholder token, so that slide is dropped. And hidden slides become skipped slides that still travel with the file. Speaker notes travel too, which helps when people read the deck without you and hurts if they hold anything internal.

Designed pieces take a different path. My Watson Weekly media kit is designed in HTML and CSS at 1920×1080, with the brand's colors and type in one token file. HTML gives more design control than a template. The hard part is getting it into Slides without turning every slide into a picture, which is what Claude did the first time: the deck looked right, and nobody could change a word. A converter now does it in four steps:

1. Chrome lays out each slide, using fonts Google Slides has, so text measures the same once it lands there.
2. A script records every text block: position, size, font, color, spacing and the words.
3. Chrome prints each slide again with all text invisible. That leaves one background picture per slide: photos, shapes, rules, charts.
4. python-pptx puts each background in full-bleed and lays a real text box on top at the exact spot Chrome drew it. The 2027 kit came out at 323 text boxes across 18 slides.

The design matches the HTML, and every word can be edited in Slides. Shapes and photos stay part of the background, and so do labels drawn inside a chart. The upload replaces the existing Slides file, so the link never changes, and the layout gate then runs on Google's export.

The story gate now catches that failure. The layout gate reads text off the render, and a slide that is one big picture has no text to read, so it passes. The story gate fails any deck with two or more slides that are a single picture with no real text.

The choice depends on who touches the deck next. Anyone who will edit it gets the cloned template. A designed piece that people mostly read gets HTML, converted with the text kept live.

## The deck that built the story gate

The worst deck this setup produced was a 52-slide workshop deck. It passed the copy gate and the layout gate, and I called it "truly awful… reads like slop." Five things were wrong with it:

- It was generated from a content list, one entry per session, which produced 22 identical agenda-and-question pairs.
- The titles were labels.
- It kept commenting on its own claims, and 22 of its slides were hidden notes for my team.
- It had no charts, though the trend data was sitting in the notes.
- It mixed attendee homework ("Bring:…") into slides shown in the room.

The copy gate reads sentences and the layout gate reads pixels, so nothing had read the deck as a whole. The story gate was written that week. The deck skill also gained three rules: a workshop is three pieces (the room deck, a pre-read email with every ask for attendees, and a guide for my team only), nothing hidden goes in a file the audience receives, and the storyline is approved before the build.

## How I built it

I did not design this system up front. Most pieces landed right after something went wrong, and Claude Code wrote nearly all of the code. My job was to say exactly what was wrong, in my own words, and to approve the fix. Those words go into the rule, so the next session reads why it exists.

| When (2026) | What went in | What prompted it |
|---|---|---|
| By early June | The deck skill, built on cloning the template; a Google Slides text-swap helper and a writer agent around it; two design systems as HTML and CSS | The template's custom shapes and logos cannot be regenerated, and the Slides connector has no find-and-replace |
| June 14 | The deck style file, measured off one slide | Claude rebuilt one slide well ("you did a fantastic job"), so its measurements became the standard |
| June 17 | The voice lint | First version; it now carries about 250 rules |
| July 16 | The upload helper | Uploads with conversion to Google formats; the deck gates were wired into it later |
| October 1 | Proof that a cloned .pptx converts to Google Slides with the design intact | A client deck: covers, motifs and fonts all survived the import |
| October 20 | The copy gate on every word, speaker notes included, plus the name and date check | Speaker notes travel with the file, and a misspelled name is the error people always notice |
| November 8 | The layout gate and the story gate | The 52-slide workshop deck, the day before |
| November 10 | The title rule: short title, claim underneath | A blind test where I rejected every model's full-sentence headlines |
| December 7 | The HTML-to-editable converter | The media kit arrived as pictures of slides |
| December 8 | The flat-slide check | Writing this article showed that a deck of pictures passes every other gate |

Most rows on that list started as a sentence in a file and became a script, because Claude follows a script every time and a sentence only most of the time.

## Under the hood

### The parts

| Part | Kind | Job | In the kit |
|---|---|---|---|
| Deck skill | A skill file Claude loads when I ask for a deck | The workflow, the template map, every known trap, the build boilerplate and the QA list | A generic version |
| Voice, house style and deck style | Reference files | How the words sound, how the page is laid out, and slide geometry down to the inch | No |
| Brand template | A nine-slide .pptx | The only source of shapes, logos and backgrounds | No; use your own |
| `token_scan.py` | Script | Fails if a placeholder is left on a slide or in the notes | Yes |
| `deck_story_check.py` | Script | Reads the storyline or the whole deck as one piece | Yes |
| `deck_layout_check.py` | Script | Reads text and lines off the rendered PDF | Yes |
| `voice_lint.py`, `draft_check.py` | Scripts | Voice rules; names and weekday-date pairs | No |
| `drive_upload.py` | Script | Uploads with conversion to Slides, replaces a file in place, runs both deck gates | No |
| `slides_edit.py` and a Slides writer agent | Script and subagent | Find-and-replace inside a live Google Slides deck; refuse to edit the master templates | No |
| `to_slides.py` | Script | Turns an HTML deck into editable slides | No |
| Two design systems | HTML and CSS token kits | Palette, type and slide templates for consulting and for Watson Weekly | No |

The skill holds the judgment, such as which layout fits which content or when to stop and ask. The scripts hold anything that must come out the same every time.

### Cloning a slide

python-pptx has no "duplicate slide" call, so the skill carries one. It adds a slide on the same layout, deep-copies the source slide's shape tree and background into it, and copies only the image relationships the XML references. Text is swapped at the run level, so the run keeps its font, size and color:

```python
def st(slide, old, new):
    """Replace one exact text run, keeping its formatting."""
    for t in slide._element.findall(f'.//{{{NS_A}}}t'):
        if t.text == old:
            t.text = new
            return True
    return False

s = clone_slide(prs, 6)                    # one-column layout
st(s, '{{FINDING_TITLE}}', 'Repeat Buyers Are Leaving')
```

After saving, a cleanup pass rewrites the zip without the duplicate entries python-pptx leaves behind when it clones slides. A scan then fails the build if any `{{TOKEN}}` survived.

### How the layout gate measures

- It renders the deck to PDF (LibreOffice for a .pptx, Google's own export for a Slides deck) and reads every text line with PyMuPDF.
- Each line is measured by the space its ink takes up. The box runs from 0.72 of the font size above the baseline to 0.18 below it. LibreOffice pads line boxes with line spacing, so measuring the boxes would report overlaps that nobody can see.
- Two lines overlap when they share at least 15% of the smaller line's area.
- A line counts as struck when a drawn rule, a thin rectangle or the edge of a visible box crosses the middle half of a line's height, under at least 6 points of its width. Strokes shorter than 12 points count as glyph or icon detail.
- Invisible boxes are skipped. Google exports every text box as a transparent frame, and its edges would otherwise strike every line inside it.

### How the upload works

The upload helper sends the .pptx to the Drive API as a multipart upload, with the target type set to `application/vnd.google-apps.presentation`. Drive converts it on import into a native Slides deck that people can edit and comment on. A replace sends new bytes to an existing file ID, so the link never changes. Both gates then run. A gate that cannot run prints that it did not run, so a missing tool never looks like a pass.

### How the HTML converter works

1. The brand body font is not in Google Slides, so the HTML is re-rendered with the brand's listed fallback, which is. The text then wraps the same in both places.
2. A script injected into the page runs in headless Chrome after layout. For each text block it records position, width, alignment, line count, line height and rotation, and for each run inside it the font, weight, size, letter spacing and color. It blends semi-transparent text into the color behind it. Chrome writes the result into the page, and `--dump-dom` hands it back.
3. Chrome prints the same page to PDF with all text set to transparent. Each page becomes a 1920×1080 JPEG.
4. python-pptx sets the slide to 1920×1080 CSS pixels (6,350 EMU per pixel), lays each background full-bleed, and adds a text box per block with margins at zero and autofit off.
5. Google Slides reads line spacing as a multiple of 1.2 times the font size, so spacing is written as the target divided by 1.2. Slides and Chrome also place the baseline differently. A per-font offset fixes that, fitted word by word against Google's own PDF export across 1,181 words.

Without the last step, every line of text sits a few pixels high or low against its background. It took a word-by-word comparison to find.

## Where my setup agrees with the slide-design canon

Most of these rules are old advice. The new part is code that enforces them.

- Barbara Minto's [Pyramid Principle](https://www.pearson.com/en-au/subject-catalog/p/the-pyramid-principle/P200000015259/9781292763255) puts the answer at the top and the support underneath. The one-line argument above the storyline is that idea, for slides.
- Michael Alley and Joanna Garner's research at Penn State found that [assertion-evidence slides](https://writing.engr.psu.edu/research.html), a claim headline over visual evidence, beat topic-and-bullet slides on comprehension of complex material ([2011 study](https://peer.asee.org/17510)). I agree with the claim and the visual. I differ on placement: Alley puts the full sentence in the headline, and my clients and I find that too wordy, so the claim sits in its own line under a short title.
- Nancy Duarte's [Slidedocs](https://www.duarte.com/resources/books/slidedocs/) names the deck built to be read without a presenter. Most decks are read that way afterward, which is why mine carry real sentences and speaker notes. A workshop deck is built for the room, so its asks move to the pre-read.
- Edward Tufte's [The Cognitive Style of PowerPoint](https://www.edwardtufte.com/notebook/new-edition-of-the-cognitive-style-of-powerpoint/) argues that the default bullet outline breaks up analysis. The story gate warns when most slides are "Label: sentence" bullet lists, for that reason.

None of these authors worked with a writer that produces a plausible deck in minutes. A plausible deck passes a quick look, which is why the checks read the whole thing.

## Start yours

1. Collect your three best decks and write down what they share. That list is your standard; the template only supplies the look.
2. Put the transcripts, data and documents in a folder Claude can search, before anything else.
3. Ask for the storyline before any slides: `Title | claim | visual` per slide, plus the one-line argument. Edit it until the titles read well out loud.
4. Give Claude your real template to clone, and have it write down the traps as it finds them. On Claude Code, start from the [deck kit](../skills/deck-kit/).
5. Chart every trend, and ask for three versions of any diagram.
6. Check the render in the app your reader opens, click a word on each slide to confirm it is real text, and read every slide yourself.
7. For a deck that matters, run the fact-check and red-team prompts in fresh chats, with the sources attached, before you rehearse.
8. Each time a deck disappoints, add a check that quotes what you hated. Claude can write the script.

Anthropic publishes a general [pptx skill](https://github.com/anthropics/skills) for reading and editing PowerPoint files. It is a good base for steps 4 and 6. Steps 1, 2, 7 and 8 are yours.

## Sources & Attribution

**Slide design research and practice**
- Garner, J. and Alley, M., et al. Assertion-evidence research, Penn State College of Engineering: [writing.engr.psu.edu/research.html](https://writing.engr.psu.edu/research.html); ["Assertion-Evidence Slides Appear to Lead to Better Comprehension and Recall of More Complex Concepts"](https://peer.asee.org/17510), ASEE Annual Conference, 2011.
- Minto, B. *The Pyramid Principle*, 3rd edition, FT Publishing International, 2026: [Pearson listing](https://www.pearson.com/en-au/subject-catalog/p/the-pyramid-principle/P200000015259/9781292763255).
- Duarte, N. *Slidedocs*, 2014, a free ebook from her firm: [duarte.com](https://www.duarte.com/resources/books/slidedocs/).
- Tufte, E. *The Cognitive Style of PowerPoint*, Graphics Press, 2003; second edition 2006: [edwardtufte.com](https://www.edwardtufte.com/notebook/new-edition-of-the-cognitive-style-of-powerpoint/).

**Tools**
- [python-pptx](https://python-pptx.readthedocs.io/) documentation.
- Google, [Drive API: upload and import files](https://developers.google.com/workspace/drive/api/guides/manage-uploads).
- Anthropic, [anthropics/skills](https://github.com/anthropics/skills) (pptx skill).
- Anthropic, [Claude can now create and edit files](https://anthropic.com/news/create-files).
- Anthropic, [Claude for PowerPoint](https://claude.com/docs/office-agents/powerpoint).
- Anthropic Help Center, [Use skills in Claude](https://support.claude.com/en/articles/12512180).

Everything else describes the author's own working system: the deck skill, the template, the copy, story and layout gates, the upload script and the media kit build.

**Original commentary © 2026 Rick Watson, RMW Commerce Consulting.** Linked sources are the property of their respective owners.
