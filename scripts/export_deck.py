"""export_deck.py - turn a built deck into the files organisers and speakers ask for.

    python3 export_deck.py deck.html --pdf deck.pdf          # every slide in its final state, 16:9 pages
    python3 export_deck.py deck.html --png slides/           # slides/01.png ... (for LINE, Facebook, a poster)
    python3 export_deck.py deck.html --pptx deck.pptx        # one picture per slide + speaker notes
    python3 export_deck.py deck.html --script script.md --minutes 50
                                                             # speaker-script draft with [คลิก] marks and a time plan

Several flags can be given at once. --pdf/--png/--pptx need Playwright + Chromium (requirements.txt);
--pptx also needs python-pptx. --script needs only Python 3.
PDF and PPTX are made from screenshots of each slide after its last click and animation, so they show
exactly what the audience sees; their text cannot be selected. (Printing ?all from the browser keeps
text but can catch a talk's own animations half-way.)
The PPTX is pictures: animation and 3D do not move, text cannot be edited. Send it only when the
organiser's machine cannot open the HTML; otherwise send the HTML plus the PDF.
"""
import argparse
import html
import os
import re

SEC = re.compile(r'<section class="(s[^"]*)"[^>]*>(.*?)<aside class="notes">(.*?)</aside></section>', re.S)


def slides(raw):
    out = []
    for cls, body, notes in SEC.findall(raw):
        h = re.search(r"<h[12][^>]*>(.*?)</h[12]>", body, re.S)
        head = re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", " ", h.group(1))) if h else ""
        steps = max([int(x) for x in re.findall(r'data-s="(\d+)"', body)] or [0])
        kind = ("divider" if " part" in cls else "statement" if "static" in cls
                else "cover" if "cover-bg" in body else "content")
        out.append({"head": html.unescape(head).strip(), "notes": html.unescape(notes).strip(),
                    "steps": steps, "kind": kind})
    return out


def script(raw, path, minutes):
    S = slides(raw)
    title = html.unescape(re.search(r"<title>(.*?)</title>", raw, re.S).group(1))
    w = [{"divider": .5, "statement": .4, "cover": .5}.get(s["kind"], 1) + .3 * s["steps"] for s in S]
    tot, done = sum(w), 0.0
    L = [f"# สคริปต์ผู้พูด · {title}", "",
         f"เวลาพูด {minutes:g} นาที · {len(S)} หน้า · ร่างจากโน้ตในสไลด์ เวลาต่อหน้าเป็นแผนเฉลี่ย "
         "(หน้าที่มีคลิกได้เวลามากขึ้น) ไม่ใช่การจับเวลาจริง: เขียนโน้ตให้เป็นคำพูดของตัวเอง และซ้อมจับเวลาก่อนใช้", ""]
    for i, (s, k) in enumerate(zip(S, w), 1):
        sec = minutes * 60 * k / tot
        done += sec
        L.append(f"**[หน้า {i} · {s['head'] or s['kind']}]** · ราว {int(sec // 60)}:{int(sec % 60):02d} · "
                 f"จบภายในนาทีที่ {done / 60:.0f}")
        L.append("")
        if s["notes"]:
            L += [s["notes"], ""]
        L += [f"**[คลิก {n}]** " for n in range(1, s["steps"] + 1)]
        if s["steps"]:
            L.append("")
    L += ["## ก่อนวันบรรยาย", "",
          "- [ ] ชื่องาน วันที่ และสถานที่จริงบนหน้าปก แล้ว build ใหม่",
          "- [ ] เปิด handout เป็นสาธารณะ และสแกน QR ด้วยมือถือที่ไม่ได้ล็อกอิน",
          "- [ ] เปิดไฟล์บนเครื่องที่ใช้บรรยาย ปิดอินเทอร์เน็ต ใช้ Chrome หรือ Edge",
          "- [ ] กดผ่านหน้าที่มีคลิกทุกหน้าหนึ่งรอบ",
          "- [ ] เตรียมไฟล์ PDF สำรองไว้ในแฟลชไดรฟ์", "",
          "ปุ่ม: → หรือ Space ถัดไป · ← ย้อน · F เต็มจอ · P หน้าจอผู้บรรยาย (โน้ต เวลา หน้าถัดไป) · "
          "N โน้ตบนจอ · B จอดำ · `?all` ทุกหน้าในสภาพสุดท้าย · `?auto=8` เลื่อนเองทุก 8 วินาที", ""]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"script: {len(S)} slides, {minutes:g} min -> {path}")


def render(deck, pdf, png, pptx, notes):
    from playwright.sync_api import sync_playwright
    url = "file://" + os.path.abspath(deck)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = b.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=2)
        pg.goto(url + "?still")
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(1200)
        d = png or os.path.splitext(pdf or pptx)[0] + "_png"
        os.makedirs(d, exist_ok=True)
        files = []
        for i in range(pg.evaluate("deck.count")):
            pg.evaluate("i => deck.go(i, true)", i)
            pg.wait_for_timeout(1300)     # fade-in and one-shot animations finish
            f = os.path.join(d, f"{i + 1:02d}.png")
            pg.screenshot(path=f)
            files.append(f)
        print(f"png: {len(files)} slides -> {d}")
        b.close()
    if pdf:
        from PIL import Image
        im = [Image.open(f).convert("RGB") for f in files]
        im[0].save(pdf, save_all=True, append_images=im[1:], resolution=200, quality=88)
        print(f"pdf: {len(files)} pages -> {pdf}")
    if pptx:
        from pptx import Presentation
        from pptx.util import Emu
        pr = Presentation()
        pr.slide_width, pr.slide_height = Emu(12192000), Emu(6858000)
        for f, n in zip(files, notes):
            sl = pr.slides.add_slide(pr.slide_layouts[6])
            sl.shapes.add_picture(f, 0, 0, pr.slide_width, pr.slide_height)
            sl.notes_slide.notes_text_frame.text = n
        pr.save(pptx)
        print(f"pptx: {len(files)} slides -> {pptx}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deck")
    ap.add_argument("--pdf")
    ap.add_argument("--png")
    ap.add_argument("--pptx")
    ap.add_argument("--script")
    ap.add_argument("--minutes", type=float, default=50)
    a = ap.parse_args()
    if not (a.pdf or a.png or a.pptx or a.script):
        ap.error("give at least one of --pdf --png --pptx --script")
    raw = open(a.deck, encoding="utf-8").read()
    S = slides(raw)
    assert S, "no slides found: is this a deck built by talkkit?"
    if a.script:
        script(raw, a.script, a.minutes)
    if a.pptx:
        try:
            import pptx  # noqa: F401  (check before the slow screenshots)
        except ImportError:
            raise SystemExit("--pptx needs python-pptx: pip install python-pptx")
    if a.pdf or a.png or a.pptx:
        render(a.deck, a.pdf, a.png, a.pptx, [s["notes"] for s in S])


if __name__ == "__main__":
    main()
