"""add_font.py - embed a Google Font into assets/ so Talk(font=...) can use it offline.

    python3 add_font.py "Sarabun"                    # -> assets/fonts-sarabun.css, Talk(font="sarabun")
    python3 add_font.py "Noto Sans Thai" --weights 400,600,700

Keeps the Thai, Latin, Latin-ext and symbol subsets only. Needs internet once; the deck stays offline.
Check the font's licence on fonts.google.com and add it to THIRD_PARTY_NOTICES.md.
"""
import argparse
import base64
import os
import re
import urllib.error
import urllib.parse
import urllib.request

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"
KEEP = {"thai", "latin", "latin-ext", "symbols"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA})).read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("family")
    ap.add_argument("--weights", default="400,500,600,700")
    a = ap.parse_args()
    q = urllib.parse.quote_plus(a.family) + ":wght@" + ";".join(a.weights.split(","))
    try:
        css = get(f"https://fonts.googleapis.com/css2?family={q}&display=swap").decode()
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Google Fonts refused '{a.family}' with weights {a.weights} ({e.code}): "
                         "check the name on fonts.google.com and which weights it has")
    faces = []
    for sub, face in re.findall(r"/\* ([a-z0-9-]+) \*/\s*(@font-face \{.*?\})", css, re.S):
        if sub not in KEEP:
            continue
        url = re.search(r"url\((https://[^)]+)\)", face).group(1)
        face = face.replace(url, "data:font/woff2;base64," + base64.b64encode(get(url)).decode())
        faces.append(re.sub(r"\s*\n\s*", "", face).replace("'", '"'))
    if not any("U+0E01" in f for f in faces):
        print(f"! '{a.family}' has no Thai subset: Thai text will fall back to a system font")
    if not faces:
        raise SystemExit("no usable subsets found")
    key = re.sub(r"[^a-z0-9]+", "-", a.family.lower()).strip("-")
    out = os.path.join(ASSETS, f"fonts-{key}.css")
    with open(out, "w", encoding="utf-8") as f:
        f.write("".join(faces) + "\n")
    print(f"{len(faces)} faces · {os.path.getsize(out) // 1024} KB -> {out}\nuse Talk(..., font=\"{key}\")")


if __name__ == "__main__":
    main()
