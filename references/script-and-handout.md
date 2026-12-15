# Speaker script and handout

Offer both once the deck is approved. Make them only when the speaker wants them.

## Speaker script (a document the speaker reads and edits)

Start from the draft `python3 scripts/export_deck.py <deck>.html --script work/script.md --minutes 50`:
it has one **[หน้า N · headline]** line per slide with its notes, the right number of **[คลิก n]**
marks, a time plan (minutes per slide and "finish by minute") and the pre-talk checklist. Rewrite the
notes into spoken sentences, then make it a doc (the docs connector / Claude Docs when available;
otherwise a .docx or the Markdown file itself). Structure:

1. Title, event, date, slot (e.g. 10.00–11.00), venue.
2. "วิธีใช้สคริปต์": [คลิก] = press → once; pages without [คลิก] need no click; scenes that loop by
   themselves are named.
3. Timing table: section · slides · finish by minute. Aim to finish speaking at ~50 of 60 minutes.
4. One heading-like bold line per slide: **[หน้า N · หัวข้อสไลด์]**, then 1–3 short paragraphs.

Writing:
- Formal lecture Thai (ภาษาบรรยาย สุภาพ), first person "ผม" for this speaker. Sentences the speaker can
  say aloud without reading numbers twice.
- No questions to the audience (see content-rules §1).
- Say each source naturally once ("ข้อมูลจาก ธปท. ปี 2567") only where it adds trust; do not read out
  dates of publication, who estimated what, or that a name is withheld (content-rules §3–4).
- Put **[คลิก]** exactly where a `data-s` step is on that slide, so the words and the picture match.
- End each slide with the bridge sentence to the next slide (the same one as in the notes).
- Check after writing: slide count and order match the deck; [คลิก] count per slide equals its step
  count; search the script for removed topics.

Docs connector note: one update call accepts about 32 KB. Write a long script in 3–4 calls (by Part).

## Handout + QR

A small public web page the audience opens from the QR on the "start tomorrow" slide. Copy
`assets/handout-template.html` and edit only its `D = {...}` block: speaker and affiliation as the
user typed them, steps, checklist, prompts ([ช่องเติม] is highlighted), the time calculator, rules,
tools; set a section to `null` to hide it. Usual content:
- the checklist for choosing the first task, 3–5 ready-to-copy prompts in Thai with blanks to fill,
  a short list of free tools, and the speaker's name. No client names, no internal links.
- Publish as an Artifact (or the speaker's own site). It starts private: tell the speaker to share it
  publicly and to test the QR with a phone that is NOT logged in, before the talk.
- Put the link into the slide with `{{qr:URL}}` (inside `<div class="qrb">`), rebuild, and scan the
  rendered QR from the screenshot to confirm it opens the right page.

## Before the talk (tell the speaker)

- Open the HTML on the presentation machine, offline, in Chrome or Edge, full screen (F). Check the 3D
  slides render (WebGL) and the click slides step correctly.
- Keys: → / Space / PageDown (clickers) next · ← back · F full screen · P presenter window (current
  and next slide, notes, elapsed time, time left when `Talk(minutes=...)` is set; R restarts the clock)
  · N notes on the slide screen · B or . black screen · Home / End. Clicking the left fifth of the
  screen goes back. `?all` shows every slide in its final state; `?auto=8` advances every 8 s and loops
  (booth or open-house screen). With two screens: open P, drag it to the laptop screen, put the deck
  full screen on the projector.
- Keep the PDF from `export_deck.py` on a USB stick in case the venue machine fails.
