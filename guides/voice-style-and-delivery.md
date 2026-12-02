---
title: "Voice, Style and Delivery: How I Get Claude to Write Like Me"
description: "A three-layer setup for getting Claude to write in your voice: voice, style and delivery kept in separate files, with a linter that checks every draft before you see it and a correction loop that turns each edit into a rule."
date: 2026-12-02
author: Rick Watson
agent_friendly: true
keywords: make Claude write like me, Claude writing voice, voice file for Claude, banned phrases list, AI writing tells linter, Claude style guide, write in my own voice with AI, voice lint script, Claude drafts email, correction loop, custom writing style Claude
---

# Voice, Style and Delivery: How I Get Claude to Write Like Me

**Three layers in separate files, each one checked by code before I see a draft.**

*By [Rick Watson](https://rmwcommerce.com) · 2026-12-02*

> © 2026 Rick Watson / RMW Commerce Consulting. All rights reserved on original commentary. The three-file approach this builds on comes from Nuno Roberto's article — see [Sources & Attribution](#sources--attribution). Republishing in whole or in substantial part requires written permission: rick@rmwcommerce.com.

## TL;DR: what's in it for you

- Most "write like me" setups put everything in one file. I split it into three layers that answer different questions: **voice** (how I sound), **style** (how the page is laid out) and **delivery** (what each document type is, where it lands and who presses send).
- I write in three voices. Published analysis, client counsel and email follow rules that contradict each other on purpose.
- My published voice file runs to about 8,500 words, and no model holds that per sentence, so the mechanical rules run as a linter (about 250 rules) that every draft passes before I see it. A file Claude reads is a suggestion; a script the draft has to pass is a rule.
- Every correction I make becomes a rule, with my words quoted in it and a test that proves it fires.
- Nuno Roberto's ["Claude Should Sound Like You. Here's How."](https://medium.com/@nuno.roberto/claude-should-sound-like-you-heres-how-5ec79e6ac3dc) gets the core idea right: banned patterns beat aspirations. This is what I added once that stopped being enough.

### Where to spend your time

| If you have… | Do this first |
|---|---|
| Nothing yet | Write one voice file from 10 of your own real pieces, plus a banned list |
| A voice file Claude keeps ignoring | Turn the banned list into a script that checks every draft |
| One voice that sounds wrong to clients | Split it by who reads it: public, client, email |
| Formatting fights in every document | Move layout into a separate style file, with one file per document type under it |
| Good drafts that still go out wrong | Write down, per document type, where the draft lands and who sends it |

## Layer 1: voice, or how I sound

Voice is word choice, sentence shape, what I lead with and what I refuse to say. It is the parent layer. Everything else inherits from it.

**I have three registers, and they disagree.**

| Register | Who reads it | The core move |
|---|---|---|
| Published analysis | Newsletter, LinkedIn, podcast audience | Verdict first. Name the company and the number. Say who is accountable. |
| Client counsel | A client or prospect | Teach what good looks like first, then where they stand, then the priority. Never put the client on trial. |
| Email | One person I know | Short, and written to the person I know. My greeting, my close, my scheduler link. |

The first version of my setup had one voice file, and it was the published one. It made client documents sound like a teardown of the client. "Name who is accountable" is right for an earnings reaction and wrong for a Statement of Understanding read by the people it names. So the client file states which published rules it breaks, and why.

**Each register file is built from evidence.** Real paragraphs I wrote, real edits I made to Claude's drafts, and the exact words I used when I rejected something. "Who writes like that" and "firms? this is a close relationship" are both in my files verbatim, next to the rule they produced. A rule with the original complaint attached is harder for the model to misread and easier for me to audit later.

**One test I trust more than my own description:** a blind eval. I take finished pieces I wrote, extract the facts and the take with none of the phrasing, have several models draft each one with identical instructions, and rank the drafts without knowing which is which. My own original rides along unlabelled as a control. The phrases I reject on sight in that ranking go straight onto the banned list.

## Layer 2: style, or how the page is laid out

Style is structure: bullets or prose, bold lead-in labels, heading case, table layout, US spelling. It never decides vocabulary. Voice never decides layout.

It is a hierarchy, and precedence runs downward:

```
voice files             what I sound like (the parent)
  house style           how any deliverable is laid out
    document style      formal documents (Word / Google Docs)
    deck style          slides
    proposal playbook   proposals, SOWs, statements of understanding
    design system       palette, fonts, templates
```

A child file can add what is particular to its medium, such as page margins or slide geometry. It can never contradict its parent. When two files disagreed about heading case, the house style won and the design system was corrected to defer to it. Without that rule, every conflict gets settled again, differently, in every session.

## Layer 3: delivery, or how each document type goes out

This is the layer most setups skip, and it is where good drafts go wrong. Each document type gets a fixed answer to four questions: which voice, which style file, where the draft lands and who sends it.

| Document | Voice | Style | Where the draft lands | Who sends |
|---|---|---|---|---|
| LinkedIn post | Published, casual tone | None beyond voice | In the chat | I post it myself |
| Newsletter | Published | Newsletter QA checks, plus a simulated reader panel | The newsletter platform, as a draft | My editor schedules it |
| Client email | Email + client counsel | House style | A Gmail draft with my real signature | Me. Even an approved send asks me again and shows the email as built |
| Proposal or SOW | Client counsel | Document style + proposal playbook | A Google Doc in the deal's folder, built from the closest signed precedent | Me, after review |
| Statement of Understanding | Client counsel | Copied from a fixed template | A Google Doc in the deal's folder | Me |
| Client deck | Client counsel | Deck style | Google Slides copied from the template | Me |
| Podcast script | Published, written for the ear | Show brand | A branded Google Doc | I read it on air |
| Message in a shared client Slack channel | Email | House style | A draft | Me |

Two rules hold across every row. **Everything is a draft.** Nothing goes out under my name without me pressing send. And **a document is checked by looking at it.** A Google Doc is rendered to images and read, because a text read-back cannot see an inherited highlight or a 687-point image stuck in a footer. Both of those happened.

## Enforcement: gates instead of reminders

A long voice file loaded into context is a reference manual. The model reads it, agrees with it, and then writes "That's not a dashboard. It's a guess" anyway. So the rules that a pattern can catch run as code:

- **Voice lint.** A script with about 250 rules in three severities. HIGH should never ship (em-dash overuse, "not just X", stock phrases I have rejected). MED is usually wrong, and I confirm it. LOW is advisory. It runs per register, because "not just the technology" is a crutch in analysis and does real work in a warm email.
- **Fact check.** Names are checked against a master list of confirmed spellings, never against a transcript, which mishears them. Every weekday is checked against the calendar date it sits next to. A guest's misspelled name on LinkedIn is the one error the guest is certain to see.
- **Send gate.** A hook makes every outgoing email ask me first and show me the from-account, recipients, subject and attachments, even when I have already said "send".

The lint catches the mechanical share, which I'd estimate at about 80 percent. It cannot tell whether a word is true. "Guess" can be punchy and still wrong for that sentence. That remaining share is judgment, so every draft is written precision-first: the true sentence before the sharp one.

## The correction loop

Every time I flag a phrase, it becomes a rule that day. The rule quotes me, names the fix, and has a test case. The latest one landed this week. I sent a colleague an email about our anti-AI writing rules, and it opened with "As a thank-you, here is…". I would never write that. It is now a HIGH finding in every register, with the fix "Thank them directly."

That is the whole loop: write, review, quote the complaint into a rule, test that it fires. The files get better each time I'm annoyed, and I never have to remember to be annoyed about the same thing twice.

## Where I agree and differ with the three-file approach

Nuno's article makes a case I agree with: about 80 percent of the useful instruction is what not to do, and your real voice shows up in evidence far more than in self-description. Where my setup differs:

- **Three registers instead of one voice.** One identity file assumes you sound the same to everyone. Most professionals don't.
- **Style split from voice.** Layout rules mixed into a voice file get applied as tone, and the reverse.
- **Delivery written down.** Knowing how I sound does not tell Claude that a proposal is a Google Doc built from a precedent, or that an email is a draft I send.
- **Code over context.** A file the model reads is a suggestion. A script the draft must pass is a rule.
- **Corrections over interviews.** An interview captures what you can describe. Corrections on real drafts capture what you only notice when you see it.

## Start yours

1. Collect 10 pieces you wrote yourself without AI, across the types you actually send.
2. Write one voice file per audience that reads you differently. Quote your real sentences in it.
3. Start a banned list. Seed it from an existing anti-AI guide and add every phrase you strike out from then on.
4. Turn the banned list into a script that reads a draft and lists what it found. Have Claude write it.
5. Write the delivery table for your five most common document types.
6. Each time you correct a draft, add the rule and your words the same day.

## Sources & Attribution

- Nuno Roberto, ["Claude Should Sound Like You. Here's How."](https://medium.com/@nuno.roberto/claude-should-sound-like-you-heres-how-5ec79e6ac3dc), Medium, 2026-06-05. The three-file strategy (identity, taste, boundaries) and the 80 percent rule for negative constraints.
- Everything else here describes the author's own working system: the voice files, the house style hierarchy, the voice-lint script, the blind writing eval and the send gate.

**Original commentary © 2026 Rick Watson, RMW Commerce Consulting.** Linked sources are the property of their respective owners.
