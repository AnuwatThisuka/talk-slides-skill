# Talk Slides: a Claude skill for external talks

Builds one offline HTML slide deck for an invited talk, keynote, seminar or training session
for business owners, government agencies, industry or the public. Thai-first, keynote style:
dark covers and white pages, a real story to open, one running example through the whole talk,
every number with its source, click-by-click explainer animations, and a "start tomorrow" page
with a QR code to a handout.

## Install

1. Copy this folder (named `talk-slides`) into your skills folder (for Claude Code: `~/.claude/skills/` or a project's
   `.claude/skills/`).
2. Optional: fill in `speaker.md` (accent, forbidden words). Claude asks for the speaker name and the font (IBM Plex Sans Thai or Google Sans) for every deck.
3. Optional, for the checkers: `pip install -r requirements.txt && python -m playwright install chromium`.

Then ask, for example: "ทำสไลด์บรรยายเรื่อง AI สำหรับ SME 60 นาที".

## What happens

1. Claude asks once about the event, audience, length and what the audience should do afterwards.
2. It searches for real, recent cases and keeps every number with its source in `work/facts.md`.
3. It shows an outline table (headline, source, which slides animate) and waits for your OK.
4. It builds the deck from `work/talk.py` and checks every slide with `scripts/check_talk.py`.

The deck is a single HTML file that runs offline: → / Space next, ← back, F full screen,
P presenter window (notes, timer, next slide), N notes, B black screen, `?all` every slide in its
final state, `?auto=8` loops by itself for a booth screen.

Other files: `scripts/export_deck.py` makes a PDF, PNGs, a picture-PPTX with notes, or a speaker-script
draft; `assets/handout-template.html` is the handout page; fonts: IBM Plex Sans Thai, Google Sans,
Sarabun, Noto Sans Thai, Prompt, or any Google Font via `scripts/add_font.py`; organiser logos via
`Talk(logos=[...])`.

## Files

See the table in `SKILL.md`. The rules for content (`references/content-rules.md`) and the layout
catalogue (`references/layouts.md`) come from a real SME talk given in November 2026.

## Licenses

MIT, see `LICENSE`. Bundled third-party files keep their own licenses, listed in `THIRD_PARTY_NOTICES.md`.
