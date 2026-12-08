# Deck kit

A starting point for building presentation decks with Claude Code: a skill that writes the
storyline first and builds from your own template, plus three checks every deck must pass.
It goes with the article [How I Make Decks with Claude That Don't Read Like Slop](../../guides/decks-with-claude.md).

## What is in it

| File | What it does |
|---|---|
| `skills/deck/SKILL.md` | The workflow: material, storyline for approval, build from the template, check, look |
| `prompts/` | Five prompts: storyline, review, fact-check, judgment-risk red team, rehearsal sort. They work in the Claude app too |
| `scripts/token_scan.py` | Fails if any `{{PLACEHOLDER}}` is left on a slide or in the notes |
| `scripts/deck_story_check.py` | Reads the storyline or the whole deck as one piece: self-narration, repeated sentences, hidden slides, padded and label titles, one layout carrying the deck, numbers with no visual, slides that are one picture with no real text |
| `scripts/deck_layout_check.py` | Reads the rendered PDF: text off the slide, lines that overlap, rules or box edges through text |
| `example/build_example.py` | Builds the before and after slides from the article, so you can see both checks work |

## Install

```bash
pip install python-pptx pymupdf matplotlib
brew install --cask libreoffice      # or your platform's LibreOffice; renders .pptx to PDF
mkdir -p ~/.claude/skills/deck
cp -r skills/deck/* ~/.claude/skills/deck/
cp -r scripts prompts ~/.claude/skills/deck/
```

Then open `~/.claude/skills/deck/SKILL.md` and set the path to your template.

## Try it

```bash
python3 example/build_example.py example/
python3 scripts/deck_story_check.py example/before.pptx    # fails: narration, label title, "landscape"
python3 scripts/deck_story_check.py example/after.pptx     # clean
python3 scripts/deck_layout_check.py example/after.pptx    # clean
python3 scripts/deck_story_check.py --selftest
python3 scripts/deck_layout_check.py --selftest
```

## Make it yours

- Fill the skill's Traps section as you find them. That list is most of what makes the next deck better than the last one.
- Add your own banned words to `TITLE_SLOP` and `NARRATOR` in the story check.
- If you keep a voice linter, put `voice_lint.py` next to the story check with a `lint(text, flavor=...)` function returning findings with a `severity`. The check runs it over all the deck's words at once. Without it, the check skips that step.

© 2026 Rick Watson / RMW Commerce Consulting.
