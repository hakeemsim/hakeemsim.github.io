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
        try: ft.set_variation_by_axes([100, weight])
        except Exception:
            try: ft.set_variation_by_axes([weight])
            except Exception: pass
        return ft
    red, ink, sub = (183, 54, 39), (28, 25, 23), (87, 83, 78)
    g.text((70, 92), "HAKEEM", font=f(92, 700), fill=red)
    g.text((72, 214), "Clinical case simulator", font=f(40, 600), fill=ink)
    g.text((72, 262), "for medical students", font=f(40, 600), fill=ink)
    # the count card
    g.rounded_rectangle((70, 340, 560, 500), radius=26, fill=(176, 52, 37))
    g.text((100, 352), fmt(c["cases"]), font=f(78, 700), fill=(255, 255, 255))
    g.text((102, 446), f"cases in {int(c['specialties'])} specialties", font=f(30, 600), fill=(255, 236, 228))
    g.text((72, 540), "Android  ·  works offline  ·  hakeemsim.github.io", font=f(26, 500), fill=sub)
    img.save(out, "JPEG", quality=84, optimize=True, progressive=True)

if __name__ == "__main__":
    c = json.load(open(sys.argv[1]))
    assert int(c["cases"]) > 0 and int(c["specialties"]) > 0, c
    p = "index.html"; h = open(p, encoding="utf-8").read(); h2 = rewrite(h, c)
    if h2 != h: open(p, "w", encoding="utf-8").write(h2)
    if "--image" in sys.argv: draw(c)
    print("cases", c["cases"], "specialties", c["specialties"], "page changed" if h2 != h else "page unchanged")
