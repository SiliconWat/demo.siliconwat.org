#!/usr/bin/env python3
"""Render the Open Graph link-preview cards to PNG.

    python3 build-og.py     ->  og.png

It is 1200x630, the size every platform crops from. They are rendered by
headless Chrome from the same tokens, fonts and emblem path the site uses, so a
preview card cannot drift from the pages it advertises — the alternative is a
hand-made image that silently goes stale.

Chrome needs the network on the first run (Google Fonts). If it is offline the
cards still render, in the fallback stack, and look wrong: check before shipping.
"""
import io, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

import re
from brand import fill  # the vendored brand layer and this surface's one override block, never typed here

def brand_fill(css):
    return fill(css)


SHELL = """<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&family=IBM+Plex+Sans:wght@400;500&family=IBM+Plex+Mono:wght@400;500&family=Noto+Sans+Khmer:wght@400;600&family=Noto+Serif+Khmer:wght@400;500&display=swap">
<style>
  *{box-sizing:border-box;margin:0}
  html,body{width:1200px;height:630px;overflow:hidden}
  body{background:@NIGHT@;color:@D_INK@;
       font-family:"IBM Plex Sans",system-ui,sans-serif;
       display:flex;flex-direction:column;justify-content:center;
       padding:0 92px;position:relative;-webkit-font-smoothing:antialiased}
  /* one soft accent bloom, bottom-left, so the card is not a flat rectangle */
  body::before{content:"";position:absolute;left:-160px;bottom:-260px;width:760px;height:760px;
       border-radius:50%;background:radial-gradient(circle,color-mix(in oklab,@ACCENT_DARK@ 22%,transparent),transparent 62%)}
  .inner{position:relative}
  h1{font-family:"Newsreader",Georgia,serif;font-weight:600;letter-spacing:-.022em;
     line-height:1.03;margin-bottom:26px}
  .pali{font-family:"Noto Serif Khmer",serif;font-size:40px;line-height:1.6;color:@ACCENT_DARK@;margin-bottom:18px}
  p{font-size:30px;line-height:1.5;color:@D_INK_DIM@;max-width:23ch}
  .km{font-family:"Noto Sans Khmer","IBM Plex Sans",sans-serif}
  .foot{position:absolute;left:92px;bottom:56px;display:flex;align-items:center;gap:14px;
        font-family:"IBM Plex Mono",ui-monospace,monospace;font-size:22px;color:@ACCENT_DARK@}
  .rule{width:52px;height:2px;background:@ACCENT_DARK@;opacity:.5}
</style></head><body>{BODY}
<div class="foot"><span class="rule"></span>demo.siliconwat.org</div>
</body></html>"""


import importlib.util as _ilu
_sp = _ilu.spec_from_file_location("landing", os.path.join(HERE, "build-landing.py")); _L = _ilu.module_from_spec(_sp); _sp.loader.exec_module(_L)
_SCENE = _L.fill(_L.restarea_svg(label="A rest area at dusk on a walking path: a small open sala of glass, lit from inside, with a food garden")).replace(
    'class="scene"', 'style="position:absolute;right:0;top:0;height:630px;width:auto"')

_DAWN = _L.fill(_L.dawn_svg(label="A rest area at first light, a walker setting out")).replace(
    'class="scene"', 'style="position:absolute;right:0;top:0;height:630px;width:auto"')

CARDS = {
    "og-landing.png": '<div class="inner" style="max-width:600px"><h1 style="font-size:68px">siliconwat.org</h1>'
                      '<p style="max-width:20ch">Rest areas for those who walk. Scroll through it in 3D: a prototype, and none is built yet.</p></div>' + _DAWN,
    "og.png": '<div class="inner" style="max-width:640px"><h1 style="font-size:72px">siliconwat.org</h1>'
              '<p style="max-width:21ch">Silica Wats <span style="font-size:.55em;vertical-align:.7em">&#8480;</span> are rest areas for those who walk, with a kitchen and a food garden. '
              'A design: none is built yet.</p></div>' + _SCENE,
}


def main():
    if not os.path.exists(CHROME):
        sys.exit("Chrome not found at %s — render the cards elsewhere." % CHROME)
    only = set(sys.argv[1:])
    for name, body in CARDS.items():
        if only and name not in only:
            continue
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "card.html")
            io.open(src, "w", encoding="utf-8").write(brand_fill(SHELL).replace("{BODY}", body))
            out = os.path.join(HERE, name)
            subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
                            "--force-device-scale-factor=1", "--window-size=1200,630",
                            "--virtual-time-budget=4000",
                            "--screenshot=" + out, "file://" + src],
                           check=True, capture_output=True)
            print("%-22s %6d bytes" % (name, os.path.getsize(out)))


if __name__ == "__main__":
    main()
