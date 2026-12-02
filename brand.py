"""Reads the vendored brand layer (brand/, guarded by scripts/check-brand.mjs). Shared by every generator here.

This is a Silicon Wat surface, so it vendors the neutrals (tokens.css) and NOT the B-Emblem: the emblem stands for the
B in HeartBank and does not belong on a Silicon Wat page. The icon here is a placeholder until Silicon Wat's own mark
is settled (ICON below), marked [ PLACEHOLDER ICON ] wherever it is shown large.
"""
import io, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
_TOK = io.open(os.path.join(HERE, "brand", "tokens.css"), encoding="utf-8").read()

# ── this surface's own, in ONE place: every generator imports these, none types its own ─────────────────────────────
# Silicon Wat's accent, shared with demo.siliconwat.dev (the body palette has no pinned hex yet, A383): #c2410c (Tailwind
# orange-700) and its dark twin #fdba74. Used on links and chips only, ⛔ never on a figure. Provisional.
ACCENT, ACCENT_DARK = "#c2410c", "#fdba74"
# The landing's scene (siliconwat.org, A775(b)): illustration colors for a dusk and a dawn sky, a village wat in its own
# materials, a glass sala, gardens, a pond, the B-Monk's unglazed stone-gray clay (never white, orange or ochre: it must not
# read as a robe or a renunciant's white) and
# lamplight, the SAME light at every sala. Like a picture, they stay fixed in dark mode. Provisional, drawn for phase 2.
SCENE = {"NIGHT": "#0e1a26", "NIGHT_2": "#1b2d3f", "GROUND": "#0a1410", "GROUND_2": "#13241a", "PALM": "#050b08",
         "LIGHT": "#ffd38a", "GLASS": "#a9dcec", "GLASS_EDGE": "#e4f6ff", "DAWN": "#f3c9a6", "DAWN_2": "#fbe3c9", "SUN": "#ffe2a3",
         "DUSK_INK": "#f6f1e4", "WALL": "#e6dcc8", "WALL_DIM": "#8f8676", "ROOF": "#6e3a30", "ROOF_2": "#8c4a3a", "TRIM": "#c9a24a",
         "LEAF": "#2e5a3a", "LEAF_2": "#4d8a55", "SOIL": "#4a3526", "POND": "#1a3247", "LOTUS": "#f0b6c6", "PATH": "#c8b48c",
         "CLAY": "#b9b0a1", "CLAY_EDGE": "#857c6e", "CLOTH_1": "#4f6d8a", "CLOTH_2": "#6f8f5e", "CLOTH_3": "#7d6b8f",
         "SKIN_1": "#c68a62", "SKIN_2": "#8d5a3b", "SKIN_3": "#e2b48e", "HAIR": "#1c1612",
         # the B-Monk's work apron (founder 12/01: its own uniform, never a robe): the farmer's indigo, no body's seal color
         "APRON": "#3a3d6e", "APRON_EDGE": "#262849", "PACK": "#6b5b45", "SEA": "#16304a"}
PAPER, PRINT = "#f3ecdc", "#2a2420"   # board.base.css still names them (the shared frame); no board here draws a scan

# The placeholder icon: a page with three printed lines, drawn in a 24-unit box. NOT a mark; Silicon Wat's own is unsettled.
ICON_GLYPH = ('<rect x="5" y="3" width="14" height="18" rx="2.2" fill="none" stroke="{c}" stroke-width="1.8"/>'
              '<path d="M8.5 8h7M8.5 12h7M8.5 16h4.5" stroke="{c}" stroke-width="1.8" stroke-linecap="round"/>')


def icon_svg(color, size=22, cls="ico"):
    return ('<svg class="%s" width="%d" height="%d" viewBox="0 0 24 24" aria-label="[ PLACEHOLDER ICON ]">%s</svg>'
            % (cls, size, size, ICON_GLYPH.format(c=color)))


def tok(name):
    m = re.search(r"^\s*--%s:\s*([^;]+);" % re.escape(name), _TOK, re.M)
    if not m:
        raise SystemExit("brand: brand/tokens.css has no --%s; sync the brand layer" % name)
    return re.sub(r"\s+", "", m.group(1))


def fill(text, keys=("bg", "surface", "surface-2", "line", "line-strong", "ink", "ink-dim", "ink-faint", "scrim")):
    """Replace @L_BG@-style placeholders with the vendored neutrals, then refuse any left unfilled."""
    for k in keys:
        for p in ("l", "d"):
            text = text.replace("@%s_%s@" % (p.upper(), k.upper().replace("-", "_")), tok("%s-%s" % (p, k)))
    for _k, _v in SCENE.items():
        text = text.replace("@%s@" % _k, _v)
    text = text.replace("@ACCENT@", ACCENT).replace("@ACCENT_DARK@", ACCENT_DARK).replace("@PAPER@", PAPER).replace("@PRINT@", PRINT)
    left = re.findall(r"@[A-Z_0-9]+@", text)
    assert not left, "unfilled brand placeholder(s): %s" % sorted(set(left))
    return text
