"""Makes the Arabic copy of the site under ar/ from the English pages (owner, 2026-12-31: Google reads one language per
address, so the Arabic text needs addresses of its own, hakeemsim.com/ar/...).

Every page already holds both languages (t-en and t-ar). The copy differs only in what Google and link previews read
before any script runs: lang="ar" dir="rtl", the Arabic title and description (the data-ar attribute beside each
English value), the Arabic canonical address, and the Arabic structured data (script type text/x-ld-ar). Links to the
other pages stay relative, so they open the Arabic copies; links to files (assets, c.html, apk) go one folder up.

Edit the English page, never ar/: this script overwrites ar/ on every run (site-counts.yml and make-ar.yml run it).
Usage: python3 .github/scripts/make_ar.py [--check]   (--check: exit 1 if ar/ is not up to date)
"""
import re, sys, os

PAGES = ["index.html", "help.html", "about.html", "privacy.html", "terms.html", "install.html", "exams.html", "cases.html", "learning.html"]
KEEP = ("http:", "https:", "//", "/", "#", "mailto:", "tel:", "intent:", "data:", "javascript:", "sms:", "whatsapp:")
NOTE = "<!-- Arabic copy made from ../{0} by .github/scripts/make_ar.py. Edit ../{0}, not this file. -->\n"

def fix_url(v, pages):
    if not v or v.startswith(KEEP) or v.startswith("{"):
        return v
    base = re.split(r"[?#]", v, maxsplit=1)[0]
    if base in ("", "./") or base in pages or (base + ".html") in pages:
        return v
    return "../" + v

def arabic(src, name, pages):
    h = src
    h = re.sub(r'<html lang="en"', '<html lang="ar" dir="rtl"', h, count=1)
    # <title data-ar="X">Y</title> -> <title>X</title>
    h = re.sub(r'<title data-ar="([^"]*)">[^<]*</title>', r"<title>\1</title>", h, count=1)
    # link (canonical) and meta tags: the data-ar value replaces href or content
    def tag(m):
        t = m.group(0); ar = re.search(r'\sdata-ar="([^"]*)"', t).group(1)
        t = re.sub(r'\sdata-ar="[^"]*"', "", t)
        attr = "href" if t.startswith("<link") else "content"
        return re.sub(r'(\s%s=")[^"]*(")' % attr, lambda x: x.group(1) + ar + x.group(2), t, count=1)
    h = re.sub(r'<(?:link|meta)\b[^>]*\sdata-ar="[^"]*"[^>]*>', tag, h)
    # structured data: the Arabic block replaces the English one when the page has both
    if 'type="text/x-ld-ar"' in h:
        h = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", h, flags=re.S)
        h = h.replace('<script type="text/x-ld-ar">', '<script type="application/ld+json">')
    # file links one folder up; page links stay
    h = re.sub(r'(\s(?:href|src|data-src|poster)=")([^"]*)(")', lambda m: m.group(1) + fix_url(m.group(2), pages) + m.group(3), h)
    h = re.sub(r"^<!doctype html>\n", lambda m: m.group(0) + NOTE.format(name), h, count=1, flags=re.I)
    return h

def main():
    check = "--check" in sys.argv
    pages = [p for p in PAGES if os.path.exists(p)]
    os.makedirs("ar", exist_ok=True)
    stale = []
    for p in pages:
        out = arabic(open(p, encoding="utf-8").read(), p, pages)
        dst = os.path.join("ar", p)
        old = open(dst, encoding="utf-8").read() if os.path.exists(dst) else None
        if old != out:
            stale.append(dst)
            if not check:
                open(dst, "w", encoding="utf-8").write(out)
    print(("stale: " if check else "written: ") + (", ".join(stale) or "none"))
    if check and stale:
        sys.exit(1)

if __name__ == "__main__":
    main()
