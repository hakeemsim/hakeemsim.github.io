"""Keeps the numbers that crawlers read in index.html current (owner, 2026-12-30: WhatsApp showed "Over 300 cases").
Link previews (WhatsApp, Telegram, Facebook) read the HTML as it is and run no script, so the numbers in the meta
description, og:description, the JSON-LD and the fallback numbers on the page are rewritten here from the server's
counts file, and the share picture assets/og-share.jpg is drawn again with the case count.

  python3 .github/scripts/site_counts.py counts.json [--image]
"""
import json, re, sys

def fmt(n):
    return f"{int(n):,}"

def rewrite(html, c):
    n, a, s = fmt(c["cases"]), fmt(c["articles"]), int(c["specialties"])
    v = str(int(c["cases"]))
    rules = [
        (r"(?:Over )?[\d,]+\+? interactive clinical cases across \d+ specialties", f"{n} interactive clinical cases across {s} specialties"),
        (r"(?:Over )?[\d,]+\+? cases across \d+ specialties", f"{n} cases across {s} specialties"),
        (r"[\d,]+ interactive clinical cases in \d+ specialties", f"{n} interactive clinical cases in {s} specialties"),
        (r"[\d,]+ حالة سريرية تفاعلية في \d+ تخصصًا", f"{n} حالة سريرية تفاعلية في {s} تخصصًا"),
        (r'(data-count="cases">)[\d,]+(<)', rf"\g<1>{n}\g<2>"),
        (r'(data-count="articles">)[\d,]+(<)', rf"\g<1>{a}\g<2>"),
        (r'(data-count="specialties">)\d+(<)', rf"\g<1>{s}\g<2>"),
        (r'(assets/og-share\.jpg\?v=)\d+', rf"\g<1>{v}"),
    ]
    for k, val in (c.get("per") or {}).items():
        if re.fullmatch(r"[a-z]+", k):
            rules.append((rf'(data-spec="{k}">)\d+(<)', rf"\g<1>{int(val)}\g<2>"))
    for pat, rep in rules:
        html = re.sub(pat, rep, html)
    return html

def draw(c, out="assets/og-share.jpg", base="assets/og-image.jpg", font="ReadexPro.ttf"):
    from PIL import Image, ImageDraw, ImageFont
    src = Image.open(base).convert("RGB")
    W, H = 1200, 630
    img = Image.new("RGB", (W, H))
    # left: the soft background of the original picture, column by column; right: its heart and Dr. Hakeem
    col = src.crop((8, 0, 9, H)).resize((1, H))
    for x in range(0, 600):
        img.paste(col, (x, 0))
    img.paste(src.crop((560, 0, W, H)), (560, 0))
    g = ImageDraw.Draw(img)
    def f(size, weight):
        ft = ImageFont.truetype(font, size)
        try:
            axes = ft.get_variation_axes()
            ft.set_variation_by_axes([weight if b"eight" in (a.get("name") or b"") or a.get("name") == "Weight" else a.get("default", 0) for a in axes])
        except Exception:
            pass
        return ft
    def put(xy, text, size, weight, fill, maxw):
        while size > 14:
            ft = f(size, weight)
            if g.textlength(text, font=ft) <= maxw: break
            size -= 2
        g.text(xy, text, font=ft, fill=fill)
    red, ink, sub = (183, 54, 39), (28, 25, 23), (87, 83, 78)
    put((70, 92), "HAKEEM", 92, 700, red, 520)
    put((72, 214), "Clinical case simulator", 40, 600, ink, 520)
    put((72, 262), "for medical students", 40, 600, ink, 520)
    # the count card
    g.rounded_rectangle((70, 340, 560, 500), radius=26, fill=(176, 52, 37))
    put((100, 352), fmt(c["cases"]), 78, 700, (255, 255, 255), 430)
    put((102, 446), f"cases in {int(c['specialties'])} specialties", 30, 600, (255, 236, 228), 430)
    put((72, 540), "Android  ·  works offline  ·  hakeemsim.github.io", 24, 500, sub, 520)
    img.save(out, "JPEG", quality=84, optimize=True, progressive=True)

if __name__ == "__main__":
    c = json.load(open(sys.argv[1]))
    assert int(c["cases"]) > 0 and int(c["specialties"]) > 0, c
    changed = []
    # the home page and the feature pages that carry the numbers (owner, 2026-12-31); the Arabic copies under ar/ are
    # made from them afterwards by make_ar.py
    for p in ("index.html", "cases.html", "exams.html", "learning.html"):
        try: h = open(p, encoding="utf-8").read()
        except FileNotFoundError: continue
        h2 = rewrite(h, c)
        if h2 != h: open(p, "w", encoding="utf-8").write(h2); changed.append(p)
    if "--image" in sys.argv: draw(c)
    print("cases", c["cases"], "specialties", c["specialties"], "changed: " + (", ".join(changed) or "none"))
