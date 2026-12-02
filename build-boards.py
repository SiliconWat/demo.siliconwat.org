#!/usr/bin/env python3
"""The shared board frame for demo.siliconwat.org: writes board.css from board.base.css and the brand layer, and carries the
constants every generator here reads (sizes, fonts, the refused words, the share icon).

    python3 build-boards.py && python3 build-landing.py      # then measure, both again, index, wall (README)

The spec is private; these drawings follow it. The neutrals are READ from the vendored brand layer (brand.py, guarded by
scripts/check-brand.mjs); this surface's own colors are the one marked block in brand.py, filled into board.base.css.

A Silicon Wat surface: no B-Emblem and no heart anywhere (the emblem stands for the B in HeartBank), and the icon is a
PLACEHOLDER until Silicon Wat's own mark is settled. Not an H3 surface, so no not-a-chartered-bank footer.

Every board's rendered text is refused if it carries: "sign in", the regulated words, a progress figure, a countdown,
any AI model or vendor named as an author, and the heart. The Khmer is OURS and UNREVIEWED; every Khmer board says so.
"""
import hashlib, io, json, os, re
from brand import fill

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, DW, DH = 390, 844, 1280, 800
CSS = io.open(os.path.join(HERE, "board.base.css"), encoding="utf-8").read()
FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500'
         '&family=Noto+Sans+Khmer:wght@400;500;600&family=Noto+Serif+Khmer:wght@400;500&family=Moul&display=swap">')

BARRED = [r"\bsign[\s-]?in\b", r"\bdeposit", r"\bsavings\b", r"\binterest\b", r"\byield\b", r"\bbank\b", r"chartered",
          r"\bremaining\b", r"\bseconds? left\b", r"\bminutes? left\b", r"\bstreak", r"\brank", r"\bclaude\b", r"\bgpt", r"chatgpt",
          r"\bgemini\b", r"\bopenai\b", r"\banthropic\b", r"\bllama\b", r"\btesseract", r"\bheart\b", r"♥", r"❤"]
EMBLEM_SIG = "M3.9743 20.0257"  # the first move of the B-Emblem path: it must appear in no board

# ── small stroke icons (currentColor) ──
def ic(d, size=16):
    return ('<svg width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true">%s</svg>' % (size, size, d))


SHARE = ic('<path d="M12 15V3m0 0L7 8m5-5 5 5"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/>')


def main():
    css = fill(CSS)
    io.open(os.path.join(HERE, "board.css"), "w", encoding="utf-8").write(css)
    print("board.css v=%s" % hashlib.sha256(css.encode()).hexdigest()[:8])


if __name__ == "__main__":
    main()
