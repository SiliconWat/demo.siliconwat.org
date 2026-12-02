#!/usr/bin/env python3
"""Generate the siliconwat.org landing's artboards (roadmap A775(b)) and write them into canvas.json as the page "landing".

    python3 build-boards.py && python3 build-landing.py      # then measure, both again, index, wall (see README)

The spec is private; these drawings follow it. The scene is DRAWN here in flat SVG as a stand-in for the 3D scene of
phase 3: one Silica Wat drawn as a glass sala (an open-sided rest house) with its kitchen, food garden and pond, BESIDE a
village wat that stays the center of the picture; the garden at work with B-Monk caretakers and visitors; many such
places across an imagined landscape, each with the same light and footpaths between them; the same village at first light.
A design: none of it is built. The landscape is imagined: no real map, no real place.

A Silicon Wat surface: no B-Emblem and no heart, and not an H3 surface, so no not-a-chartered-bank footer. No robed figure
is drawn anywhere, and the B-Monk is pale clay, never orange or ochre: it is a machine and must never read as a monk in robes.
No Buddha image is drawn. Every board's rendered text is checked against everything build-boards.py refuses, plus what this
page must never say (BARRED below), plus any patterns in barred.local.txt, a file kept on this machine only (gitignored),
for words that may not appear in a public file at all. The Khmer is OURS and UNREVIEWED; every Khmer board says so.
"""
import hashlib, importlib.util, io, json, math, os, re
from brand import fill

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("boards", os.path.join(HERE, "build-boards.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)  # definitions only: build-boards.py runs main() under __name__ == "__main__"

W, H, DW, DH = B.W, B.H, B.DW, B.DH
PAGE = "landing"
BARRED = B.BARRED + [r"food floor", r"\bhunger", r"\bhungry\b", r"homeless", r"\bpoor\b", r"\bpoverty\b", r"developing",
                     r"food insecur", r"drawn after angkor", r"mirror\w* (of )?angkor",
                     r"\bserver\b",
                     r"\bclients?\b", r"\brobed?s?\b", r"saffron", r"\bhub\b", r"\bfood bank\b",
                     r"\d[\d,]*\s+(silica wats|wats|salas)\b"]
_LOCAL = os.path.join(HERE, "barred.local.txt")
if os.path.exists(_LOCAL):
    BARRED += [l.strip() for l in io.open(_LOCAL, encoding="utf-8") if l.strip() and not l.startswith("#")]
else:
    print("build-landing: barred.local.txt is absent on this machine; only the public list is checked")


# ── a tiny seeded random, so the drawings are identical on every build ─────────────────────────────────────────────
def rng(seed):
    s = [seed]
    def r():
        s[0] = (s[0] * 1103515245 + 12345) % 2147483648
        return s[0] / 2147483648
    return r


def n(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def defs(top="@NIGHT@", low="@NIGHT_2@"):
    return ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/>'
            '<stop offset="1" stop-color="%s"/></linearGradient><filter id="glow" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="1.6" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            '<filter id="soft" x="-80%%" y="-80%%" width="260%%" height="260%%"><feGaussianBlur stdDeviation="9"/></filter></defs>' % (top, low))


def stars(r, w, ymax, k):
    return "".join('<circle cx="%s" cy="%s" r="%s" fill="@DUSK_INK@" opacity="%s"/>'
                   % (n(r() * w), n(r() * ymax), n(0.5 + r() * 0.8), n(0.25 + r() * 0.5)) for _ in range(k))


def palm(x, y, s, color="@PALM@"):
    """A sugar palm: a thin trunk and a round crown of fronds, as a silhouette."""
    top = y - 34 * s
    fr = "".join('<path d="M%s %sl%s %s"/>' % (n(x), n(top), n(math.cos(a) * 13 * s), n(math.sin(a) * 9 * s - 2 * s))
                 for a in [i * math.pi / 7 + math.pi for i in range(8)] + [i * math.pi / 7 for i in range(1, 7)])
    return ('<g stroke="%s" stroke-linecap="round" fill="none"><path d="M%s %sQ%s %s %s %s" stroke-width="%s"/>'
            '<g stroke-width="%s">%s</g></g>' % (color, n(x), n(y), n(x + 2 * s), n(y - 18 * s), n(x), n(top), n(1.6 * s), n(1.4 * s), fr))


def tree(x, y, s, color="@LEAF@", trunk="@PALM@"):
    """A shade tree: a short trunk under a broad round crown."""
    return ('<g><path d="M%s %sv%s" stroke="%s" stroke-width="%s" stroke-linecap="round"/>'
            '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"/><ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"/>'
            '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"/></g>'
            % (n(x), n(y), n(-20 * s), trunk, n(2.6 * s),
               n(x - 9 * s), n(y - 26 * s), n(14 * s), n(11 * s), color, n(x + 9 * s), n(y - 27 * s), n(14 * s), n(12 * s), color,
               n(x), n(y - 36 * s), n(15 * s), n(12 * s), color))


# ── the village wat, in its own materials (never glass): plinth, whitewashed walls, a two-tier roof, finials ─────────
def wat(cx, base, s=1.0, door_light=True, day=False):
    wall = "@WALL@" if day else "@WALL_DIM@"
    roof, roof2 = "@ROOF@", "@ROOF_2@"
    p = []
    p.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (n(cx - 84 * s), n(base - 12 * s), n(168 * s), n(12 * s), wall))
    p.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (n(cx - 64 * s), n(base - 64 * s), n(128 * s), n(52 * s), wall))
    for dx in (-44, -26, 26, 44):  # windows
        p.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>'
                 % (n(cx + (dx - 4) * s), n(base - 50 * s), n(8 * s), n(16 * s), n(1 * s), "@LIGHT@" if door_light and not day else "@NIGHT_2@"))
    p.append('<path d="M%s %sv%sq%s %s %s 0v%sz" fill="%s"/>'
             % (n(cx - 10 * s), n(base - 12 * s), n(-26 * s), n(10 * s), n(-12 * s), n(20 * s), n(26 * s), "@LIGHT@" if door_light and not day else "@NIGHT_2@"))
    p.append('<path d="M%s %sL%s %sL%s %sL%s %sz" fill="%s"/>'
             % (n(cx - 82 * s), n(base - 62 * s), n(cx + 82 * s), n(base - 62 * s), n(cx + 58 * s), n(base - 92 * s), n(cx - 58 * s), n(base - 92 * s), roof))
    p.append('<path d="M%s %sL%s %sL%s %sz" fill="%s"/>' % (n(cx - 54 * s), n(base - 90 * s), n(cx + 54 * s), n(base - 90 * s), n(cx), n(base - 146 * s), roof2))
    p.append('<path d="M%s %sL%s %sL%s %s" fill="none" stroke="@TRIM@" stroke-width="%s" stroke-linejoin="round"/>'
             % (n(cx - 40 * s), n(base - 92 * s), n(cx), n(base - 134 * s), n(cx + 40 * s), n(base - 92 * s), n(1.6 * s)))
    # the finials (chofa) at the ridge and the eave ends: small upturned hooks
    for fx, fy in ((cx, base - 146 * s), (cx - 54 * s, base - 90 * s), (cx + 54 * s, base - 90 * s), (cx - 82 * s, base - 62 * s), (cx + 82 * s, base - 62 * s)):
        d = -1 if fx < cx else 1
        p.append('<path d="M%s %sq%s %s %s %s" fill="none" stroke="@TRIM@" stroke-width="%s" stroke-linecap="round"/>'
                 % (n(fx), n(fy), n(d * 3 * s), n(-6 * s), n(d * 7 * s), n(-8 * s), n(1.8 * s)))
    return "<g>%s</g>" % "".join(p)


def chedi(cx, base, s=1.0, day=False):
    """A small whitewashed stupa, as most village wats have one."""
    c = "@WALL@" if day else "@WALL_DIM@"
    return ('<g fill="%s"><rect x="%s" y="%s" width="%s" height="%s"/><path d="M%s %sQ%s %s %s %sQ%s %s %s %sz"/>'
            '<path d="M%s %sL%s %sL%s %sz"/></g>'
            % (c, n(cx - 12 * s), n(base - 8 * s), n(24 * s), n(8 * s),
               n(cx - 10 * s), n(base - 8 * s), n(cx - 11 * s), n(base - 26 * s), n(cx), n(base - 30 * s), n(cx + 11 * s), n(base - 26 * s), n(cx + 10 * s), n(base - 8 * s),
               n(cx - 3 * s), n(base - 29 * s), n(cx), n(base - 58 * s), n(cx + 3 * s), n(base - 29 * s)))


# ── the glass sala: an OPEN-SIDED rest house under deep eaves (climate: never a sealed glass box), lit from inside ─────
def sala(cx, base, s=1.0, lit=1.0, kitchen=True, day=False):
    p = []
    if lit > 0:
        p.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="@LIGHT@" opacity="%s" filter="url(#soft)"/>'
                 % (n(cx), n(base - 26 * s), n(52 * s), n(24 * s), n(0.55 * lit)))
    post = "@WALL_DIM@" if not day else "@CLAY_EDGE@"
    p.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (n(cx - 48 * s), n(base - 8 * s), n(96 * s), n(8 * s), post))
    for i in range(6):
        x = cx - 42 * s + i * 16.8 * s
        p.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (n(x - 1.1 * s), n(base - 50 * s), n(2.2 * s), n(42 * s), post))
    if lit > 0:  # the lamps under the eaves: the same light at every sala
        for i in (1, 3, 5):
            x = cx - 42 * s + (i - 0.5) * 16.8 * s
            p.append('<circle cx="%s" cy="%s" r="%s" fill="@LIGHT@" opacity="%s" filter="url(#glow)"/>' % (n(x), n(base - 40 * s), n(2.2 * s), n(lit)))
        p.append('<path d="M%s %sh%s" stroke="@LIGHT@" stroke-width="%s" opacity="%s"/>' % (n(cx - 40 * s), n(base - 9 * s), n(80 * s), n(1.2 * s), n(0.5 * lit)))
    # the deep hip roof: glass panes over a frame, its eaves well past the posts
    p.append('<path d="M%s %sL%s %sL%s %sL%s %sz" fill="@GLASS@" fill-opacity=".5" stroke="@GLASS_EDGE@" stroke-width="%s" stroke-linejoin="round"/>'
             % (n(cx - 68 * s), n(base - 50 * s), n(cx + 68 * s), n(base - 50 * s), n(cx + 36 * s), n(base - 80 * s), n(cx - 36 * s), n(base - 80 * s), n(1.1 * s)))
    for i in range(1, 8):
        t = i / 8.0
        x0 = cx - 68 * s + t * 136 * s
        x1 = cx - 36 * s + t * 72 * s
        p.append('<path d="M%s %sL%s %s" stroke="@GLASS_EDGE@" stroke-width="%s" opacity=".55"/>' % (n(x0), n(base - 50 * s), n(x1), n(base - 80 * s), n(0.6 * s)))
    p.append('<path d="M%s %sh%s" stroke="@GLASS_EDGE@" stroke-width="%s"/>' % (n(cx - 36 * s), n(base - 80 * s), n(72 * s), n(1.4 * s)))
    if kitchen:  # the kitchen: a small open shed behind, its hearth glowing
        kx = cx + 62 * s
        p.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (n(kx - 16 * s), n(base - 30 * s), n(32 * s), n(30 * s), "@NIGHT_2@" if not day else "@WALL@"))
        p.append('<path d="M%s %sL%s %sL%s %sz" fill="@ROOF@"/>' % (n(kx - 22 * s), n(base - 30 * s), n(kx + 22 * s), n(base - 30 * s), n(kx), n(base - 46 * s)))
        if lit > 0:
            p.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="@LIGHT@" opacity="%s" filter="url(#glow)"/>' % (n(kx), n(base - 7 * s), n(6 * s), n(3.5 * s), n(0.9 * lit)))
    return "<g>%s</g>" % "".join(p)


def beds(x, y, cols, rows, s, r, day=False):
    """Garden beds in rows, each a low strip of soil with plants along it."""
    p = []
    for j in range(rows):
        yy = y + j * 12 * s
        p.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="@SOIL@"/>' % (n(x), n(yy), n(cols * 9 * s), n(5 * s), n(2 * s)))
        for i in range(cols):
            c = "@LEAF_2@" if (i + j) % 2 else "@LEAF@"
            p.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (n(x + 4.5 * s + i * 9 * s), n(yy - 0.5 * s), n((2.4 + r() * 1.4) * s), c))
    return "<g>%s</g>" % "".join(p)


def pond(cx, cy, rx, ry, s=1.0, day=False):
    pads = "".join('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="@LEAF@"/>' % (n(cx + dx * rx), n(cy + dy * ry), n(5 * s), n(1.8 * s))
                   for dx, dy in ((-0.5, -0.1), (-0.1, 0.3), (0.35, -0.2), (0.55, 0.25)))
    lotus = "".join('<path d="M%s %sq%s %s 0 %sq%s %s 0 %sz" fill="@LOTUS@"/>' % (n(cx + dx * rx), n(cy + dy * ry - 1 * s), n(-3 * s), n(-3 * s), n(-7 * s), n(3 * s), n(3 * s), n(7 * s))
                    for dx, dy in ((-0.15, 0.25), (0.4, -0.15)))
    return ('<g><ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"/>%s%s</g>'
            % (n(cx), n(cy), n(rx), n(ry), "@POND@" if not day else "@GLASS@", pads, lotus))


# ── B-Monk: the canon's earthen lamp (earth holding fire). Pale clay, a small light within; ⛔ no robe, no face, no halo ──
def bmonk(x, y, s=1.0, pose="walk", lit=True):
    c, e = "@CLAY@", "@CLAY_EDGE@"
    leg = 'fill="%s"' % e
    p = ['<rect x="%s" y="%s" width="%s" height="%s" rx="%s" %s/><rect x="%s" y="%s" width="%s" height="%s" rx="%s" %s/>'
         % (n(x - 6 * s), n(y - 9 * s), n(4 * s), n(9 * s), n(1.5 * s), leg, n(x + 2 * s), n(y - 9 * s), n(4 * s), n(9 * s), n(1.5 * s), leg),
         # the jar: widest at the belly, drawn IN at the foot, so the outline is a pot and never a hem
         '<path d="M%s %sQ%s %s %s %sQ%s %s %s %sL%s %sQ%s %s %s %sQ%s %s %s %sz" fill="%s" stroke="%s" stroke-width="%s"/>'
         % (n(x - 6 * s), n(y - 8 * s), n(x - 14 * s), n(y - 12 * s), n(x - 12 * s), n(y - 21 * s), n(x - 11 * s), n(y - 29 * s), n(x - 6 * s), n(y - 31 * s),
            n(x + 6 * s), n(y - 31 * s), n(x + 11 * s), n(y - 29 * s), n(x + 12 * s), n(y - 21 * s), n(x + 14 * s), n(y - 12 * s), n(x + 6 * s), n(y - 8 * s),
            c, e, n(0.9 * s)),
         '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"/>' % (n(x), n(y - 31 * s), n(6.5 * s), n(1.8 * s), e),   # the jar's mouth
         # a pot's LID with a knob, ⛔ never a round bare head (in Cambodia that is the ordained's mark)
         '<path d="M%s %sQ%s %s %s %sQ%s %s %s %sz" fill="%s" stroke="%s" stroke-width="%s"/>'
         % (n(x - 7.5 * s), n(y - 32 * s), n(x - 7 * s), n(y - 38 * s), n(x), n(y - 38.5 * s), n(x + 7 * s), n(y - 38 * s), n(x + 7.5 * s), n(y - 32 * s), c, e, n(0.9 * s)),
         '<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>' % (n(x - 1.6 * s), n(y - 42 * s), n(3.2 * s), n(4 * s), n(1.2 * s), e)]
    p.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (n(x), n(y - 19 * s), n(3.4 * s), e))                  # the lamp's window
    if lit:
        p.append('<circle cx="%s" cy="%s" r="%s" fill="@LIGHT@" filter="url(#glow)"/>' % (n(x), n(y - 19 * s), n(2.4 * s)))
    arm = 'stroke="%s" stroke-width="%s" stroke-linecap="round" fill="none"' % (e, n(2.2 * s))
    if pose == "carry":  # a basket of greens held in front
        p.append('<path d="M%s %sq%s %s %s %s" %s/><path d="M%s %sq%s %s %s %s" %s/>'
                 % (n(x - 7 * s), n(y - 25 * s), n(-2 * s), n(8 * s), n(5 * s), n(11 * s), arm, n(x + 7 * s), n(y - 25 * s), n(2 * s), n(8 * s), n(-1 * s), n(11 * s), arm))
        p.append('<path d="M%s %sh%sl%s %sh%sz" fill="@SOIL@"/>' % (n(x - 6 * s), n(y - 14 * s), n(14 * s), n(-2 * s), n(7 * s), n(-10 * s)))
        p.append("".join('<circle cx="%s" cy="%s" r="%s" fill="@LEAF_2@"/>' % (n(x + dx * s), n(y - 15 * s), n(2.4 * s)) for dx in (-3, 1, 5)))
    elif pose == "tend":  # a watering can held low over a bed
        p.append('<path d="M%s %sq%s %s %s %s" %s/>' % (n(x + 6 * s), n(y - 25 * s), n(6 * s), n(4 * s), n(10 * s), n(10 * s), arm))
        p.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="@WALL_DIM@"/>' % (n(x + 13 * s), n(y - 16 * s), n(8 * s), n(7 * s), n(1.2 * s)))
        p.append('<path d="M%s %sl%s %s" stroke="@WALL_DIM@" stroke-width="%s" stroke-linecap="round"/>' % (n(x + 21 * s), n(y - 13 * s), n(6 * s), n(3 * s), n(1.4 * s)))
        p.append('<path d="M%s %sq%s %s %s %s" %s/>' % (n(x - 6 * s), n(y - 25 * s), n(-4 * s), n(7 * s), n(-2 * s), n(13 * s), arm))
    else:  # walking, arms at its sides
        p.append('<path d="M%s %sq%s %s %s %s" %s/><path d="M%s %sq%s %s %s %s" %s/>'
                 % (n(x - 7 * s), n(y - 25 * s), n(-3 * s), n(6 * s), n(-2 * s), n(12 * s), arm, n(x + 7 * s), n(y - 25 * s), n(3 * s), n(6 * s), n(2 * s), n(12 * s), arm))
    return '<g class="bmonk">%s</g>' % "".join(p)


def person(x, y, s=1.0, cloth="@CLOTH_1@", skin="@SKIN_1@", hair="@HAIR@", bun=False, seated=False):
    """A visitor, drawn: never a real or identifiable person. No robe: lay clothes only."""
    if seated:
        body = ('<path d="M%s %sq0 %s %s %sh%sq%s 0 %s %sz" fill="%s"/>' % (n(x - 8 * s), n(y), n(-18 * s), n(8 * s), n(-20 * s), n(0),
                                                                        n(8 * s), n(8 * s), n(20 * s), cloth)
                + '<path d="M%s %sh%s" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % (n(x - 6 * s), n(y), n(16 * s), cloth, n(4 * s)))
        hy = y - 26 * s
    else:
        body = ('<path d="M%s %sl%s %sh%sl%s %sz" fill="%s"/>' % (n(x - 7 * s), n(y - 16 * s), n(1 * s), n(-16 * s), n(12 * s), n(1 * s), n(16 * s), cloth)
                + '<path d="M%s %sv%sM%s %sv%s" stroke="%s" stroke-width="%s" stroke-linecap="round"/>'
                % (n(x - 3 * s), n(y - 16 * s), n(16 * s), n(x + 3 * s), n(y - 16 * s), n(16 * s), "@NIGHT_2@", n(3 * s)))
        hy = y - 38 * s
    head = '<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (n(x), n(hy), n(5.5 * s), skin)
    top = '<path d="M%s %sa%s %s 0 0 1 %s 0z" fill="%s"/>' % (n(x - 5.6 * s), n(hy - 0.5 * s), n(5.6 * s), n(5.6 * s), n(11.2 * s), hair)
    if bun:
        top += '<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (n(x + 4 * s), n(hy - 5 * s), n(2.6 * s), hair)
    return "<g>%s%s%s</g>" % (body, head, top)


def ground_band(w, y, h, c):
    return '<rect x="0" y="%s" width="%s" height="%s" fill="%s"/>' % (n(y), n(w), n(h), c)


# ── step 1: dusk in a village, the wat at the center, the glass sala beside it ─────────────────────────────────────
def village_svg(w=390, h=560, label=""):
    r = rng(11)
    hz = h * 0.66
    p = [defs(), '<rect width="%s" height="%s" fill="url(#sky)"/>' % (w, n(hz)), stars(r, w, hz * 0.5, 26),
         '<path d="M0 %s Q%s %s %s %s T%s %s V%s H0z" fill="@GROUND_2@"/>' % (n(hz - 14), n(w * 0.25), n(hz - 34), n(w * 0.5), n(hz - 18), n(w), n(hz - 22), n(h)),
         ground_band(w, hz, h - hz, "@GROUND@")]
    p += [palm(18, hz + 4, 1.25), palm(372, hz + 2, 1.1), tree(48, hz + 2, 1.1), tree(344, hz + 4, 0.9)]
    p.append(chedi(78, hz + 2, 0.9))
    p.append(wat(w * 0.5, hz + 4, 0.92))                  # the CENTER of the frame: the village wat as it stands
    p.append(tree(w * 0.92, hz + 14, 0.75, "@LEAF@"))
    p.append(sala(w * 0.79, hz + 22, 0.52))               # beside it, smaller and to one side
    p.append(beds(w * 0.62, hz + 40, 9, 3, 0.95, r))
    # the walk from the wat's door toward the viewer, and a branch to the sala: one ground, shared
    p.append('<path d="M%s %sL%s %sL%s %sL%s %sz" fill="@PATH@" opacity=".22"/>' % (n(w * 0.47), n(hz + 4), n(w * 0.53), n(hz + 4), n(w * 0.66), n(h), n(w * 0.34), n(h)))
    p.append('<path d="M%s %sQ%s %s %s %s" fill="none" stroke="@PATH@" stroke-width="3" opacity=".22"/>' % (n(w * 0.53), n(hz + 26), n(w * 0.64), n(hz + 30), n(w * 0.76), n(hz + 24)))
    p.append(pond(w * 0.26, hz + 70, 54, 13, 1.1))
    for x0, y0, k in ((24, h - 40, 1.3), (70, h - 22, 1.0), (330, h - 30, 1.2), (372, h - 56, 0.9)):  # low shrubs in front
        p.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="@GROUND_2@"/>' % (n(x0), n(y0), n(22 * k), n(10 * k)))
    p.append(palm(8, h - 10, 2.4))
    p.append('<path d="M%s %sQ%s %s %s %s" fill="none" stroke="@PATH@" stroke-width="2" stroke-dasharray="3 4" opacity=".55"/>'
             % (n(w * 0.79), n(hz + 30), n(w * 0.9), n(hz + 90), n(w + 4), n(hz + 120)))
    p.append(bmonk(w * 0.70, hz + 70, 0.5, "carry"))
    return '<svg class="scene" viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>' % (w, h, label, "".join(p))


# ── step 2: under the sala's eaves: the kitchen, the beds, B-Monk caretakers, visitors at the open gate ─────────────
def garden_svg(w=390, h=520, label=""):
    r = rng(23)
    p = [defs(), '<rect width="%s" height="%s" fill="@NIGHT@"/>' % (w, h), stars(r, w, 90, 10),
         ground_band(w, 300, h - 300, "@GROUND@")]
    # the eave overhead, deep, glass over a frame, with the lamps hanging under it
    p.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="@LIGHT@" opacity=".42" filter="url(#soft)"/>' % (n(w * 0.62), 230, 190, 80))
    p.append('<path d="M-10 118L%s 118L%s 64L-10 64z" fill="@GLASS@" fill-opacity=".45" stroke="@GLASS_EDGE@" stroke-width="1.2"/>' % (n(w + 10), n(w + 10)))
    p.append("".join('<path d="M%s 118L%s 64" stroke="@GLASS_EDGE@" stroke-width=".7" opacity=".5"/>' % (n(x), n(x + 14)) for x in range(10, w, 34)))
    for x in (90, 200, 310):
        p.append('<path d="M%s 118v14" stroke="@WALL_DIM@" stroke-width="1"/><circle cx="%s" cy="136" r="4" fill="@LIGHT@" filter="url(#glow)"/>' % (x, x))
    for x in (24, 160, 296):
        p.append('<rect x="%s" y="118" width="5" height="182" fill="@WALL_DIM@"/>' % x)
    # the kitchen at the back: a long bench, pots, the hearth glowing
    p.append('<rect x="180" y="238" width="190" height="10" fill="@WALL_DIM@"/><rect x="186" y="248" width="6" height="52" fill="@WALL_DIM@"/>'
             '<rect x="358" y="248" width="6" height="52" fill="@WALL_DIM@"/>')
    p.append('<ellipse cx="320" cy="236" rx="22" ry="7" fill="@LIGHT@" opacity=".8" filter="url(#glow)"/>')
    for cx, rr in ((220, 11), (252, 9), (320, 12)):
        p.append('<path d="M%s 238a%s %s 0 0 1 %s 0z" fill="@NIGHT_2@" stroke="@WALL_DIM@" stroke-width="1"/>' % (n(cx - rr), rr, rr, n(2 * rr)))
    p.append(bmonk(286, 300, 1.15, "walk"))               # at the kitchen
    p.append('<path d="M196 300h-2" stroke="none"/>')
    # an elder seated on the sala's edge with a bowl, and a bench
    p.append('<rect x="70" y="278" width="80" height="6" fill="@WALL_DIM@"/>')
    p.append(person(104, 278, 1.05, "@CLOTH_1@", "@SKIN_2@", "#9a958d", seated=True))
    p.append('<path d="M112 258a7 4 0 0 0 14 0z" fill="@WALL@"/>')
    # the beds in front, in perspective, and the caretakers at work
    p.append('<path d="M0 330H%s V%s H0z" fill="@GROUND_2@"/>' % (w, h))
    for j, (y0, sc) in enumerate(((344, 1.0), (382, 1.25), (432, 1.55))):
        p.append(beds(16 - j * 10, y0, int(14 - j * 3), 1, sc * 2.0, r))
    p.append(bmonk(250, 420, 1.55, "tend"))
    p.append(bmonk(112, 470, 1.75, "carry"))
    # the open gate on the left edge, a family coming in
    p.append('<rect x="4" y="306" width="5" height="40" fill="@WALL_DIM@"/><rect x="40" y="306" width="5" height="40" fill="@WALL_DIM@"/>'
             '<path d="M0 306h50" stroke="@WALL_DIM@" stroke-width="3"/>')
    p.append(person(24, 346, 0.95, "@CLOTH_1@", "@SKIN_1@"))
    p.append(person(36, 346, 0.62, "@CLOTH_2@", "@SKIN_3@", bun=True))
    p.append(person(364, 360, 1.05, "@CLOTH_3@", "@SKIN_3@", bun=True))
    return '<svg class="scene" viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>' % (w, h, label, "".join(p))


# ── step 3: many places across an imagined landscape, each sala beside its own wat, the SAME light, footpaths ───────
SITES = [(52, 236, 0.30), (150, 214, 0.28), (262, 228, 0.30), (346, 210, 0.26), (96, 300, 0.36), (214, 290, 0.38),
         (322, 306, 0.36), (40, 382, 0.44), (160, 372, 0.46), (282, 392, 0.46), (98, 462, 0.54), (240, 470, 0.56), (360, 452, 0.5)]
PATHS = [(0, 1), (1, 2), (2, 3), (0, 4), (1, 4), (1, 5), (2, 5), (2, 6), (3, 6), (4, 5), (5, 6), (4, 7), (4, 8), (5, 8), (5, 9),
         (6, 9), (7, 8), (8, 9), (7, 10), (8, 10), (8, 11), (9, 11), (9, 12), (10, 11), (11, 12)]  # a mesh: no center, no spokes


def many_svg(w=390, h=520, label=""):
    r = rng(37)
    p = [defs(), '<rect width="%s" height="200" fill="url(#sky)"/>' % w, stars(r, w, 150, 40),
         '<path d="M0 196 Q60 160 120 186 T240 170 T390 182 V%s H0z" fill="@GROUND_2@"/>' % h,          # far hills
         '<path d="M0 268 Q90 244 170 262 T390 252 V%s H0z" fill="@GROUND@" opacity=".7"/>' % h,
         '<path d="M0 350 Q110 330 220 352 T390 340 V%s H0z" fill="@GROUND@"/>' % h]
    for i in range(7):  # fields in strips on the middle ground
        p.append('<path d="M%s %sl%s %s" stroke="@GROUND_2@" stroke-width="1.2" opacity=".8"/>' % (n(10 + i * 56), n(360 + (i % 3) * 8), n(46), n(-6)))
    for a, b in PATHS:
        (x1, y1, _), (x2, y2, _) = SITES[a], SITES[b]
        p.append('<path d="M%s %sQ%s %s %s %s" fill="none" stroke="@PATH@" stroke-width="1.2" stroke-dasharray="2 3.5" opacity=".5"/>'
                 % (n(x1), n(y1), n((x1 + x2) / 2 + (r() - 0.5) * 20), n((y1 + y2) / 2 + 6), n(x2), n(y2)))
    for k in (2, 6, 7, 11):  # some places are towns: a cluster of houses, their own windows lit
        x, y, sc = SITES[k]
        for j in range(4):
            hx, hy, hs = x - 40 * sc + j * 20 * sc, y + 16 * sc + (j % 2) * 10 * sc, sc * (0.8 + r() * 0.3)
            p.append('<rect x="%s" y="%s" width="%s" height="%s" fill="@NIGHT_2@"/><path d="M%s %sl%s %sl%s %sz" fill="@ROOF@"/>'
                     '<rect x="%s" y="%s" width="%s" height="%s" fill="@LIGHT@" opacity=".7"/>'
                     % (n(hx), n(hy - 14 * hs), n(16 * hs), n(14 * hs), n(hx - 2 * hs), n(hy - 14 * hs), n(10 * hs), n(-8 * hs), n(10 * hs), n(8 * hs),
                        n(hx + 6 * hs), n(hy - 9 * hs), n(4 * hs), n(4 * hs)))
    for x, y, s in SITES:  # every place the same: a small wat, its sala, the same light
        p.append(wat(x - 10 * s * 2.2, y, s * 0.55, door_light=True))
        p.append(sala(x + 26 * s, y + 4 * s, s * 0.6, lit=1.0, kitchen=False))
        p.append(tree(x - 52 * s, y + 2, s * 0.8))
    for x, y in ((14, 330), (378, 318), (200, 336)):
        p.append(palm(x, y, 0.7))
    return '<svg class="scene" viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>' % (w, h, label, "".join(p))


# ── step 4: the same village at first light, the sala's lamps fading as the sun comes up over the gardens ──────────
def dawn_svg(w=390, h=360, label=""):
    r = rng(5)
    hz = h * 0.6
    p = [defs("@DAWN@", "@DAWN_2@"), '<rect width="%s" height="%s" fill="url(#sky)"/>' % (w, n(hz)),
         '<circle cx="%s" cy="%s" r="54" fill="@SUN@" opacity=".55" filter="url(#soft)"/>' % (n(w * 0.66), n(hz - 26)),
         '<circle cx="%s" cy="%s" r="24" fill="@SUN@"/>' % (n(w * 0.66), n(hz - 22)),
         '<path d="M0 %s Q%s %s %s %s T%s %s V%s H0z" fill="@LEAF@" opacity=".55"/>' % (n(hz - 8), n(w * 0.3), n(hz - 26), n(w * 0.55), n(hz - 10), n(w), n(hz - 16), n(h)),
         ground_band(w, hz, h - hz, "@LEAF@")]
    p += [palm(20, hz + 2, 1.1, "@LEAF@"), tree(356, hz + 4, 0.9, "@LEAF_2@", "@LEAF@")]
    p.append(wat(w * 0.42, hz + 4, 0.7, door_light=False, day=True))
    p.append(sala(w * 0.76, hz + 16, 0.42, lit=0.18, day=True))
    p.append(beds(w * 0.52, hz + 34, 11, 3, 0.9, r, day=True))
    p.append(pond(w * 0.18, hz + 54, 44, 10, 1.0, day=True))
    p.append('<path d="M%s %sQ%s %s %s %s" fill="none" stroke="@PATH@" stroke-width="2.4" stroke-dasharray="3 4"/>'
             % (n(w * 0.76), n(hz + 24), n(w * 0.7), n(hz + 80), n(w * 0.5), n(h + 4)))
    p.append(bmonk(w * 0.66, hz + 92, 0.8, "carry", lit=False))
    for bx, by in ((120, 52), (138, 46), (156, 56)):  # birds
        p.append('<path d="M%s %sq4 -4 8 0q4 -4 8 0" fill="none" stroke="#6b5a55" stroke-width="1.3" stroke-linecap="round"/>' % (bx, by))
    return '<svg class="scene" viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>' % (w, h, label, "".join(p))


# ── small spot drawings for the four cards (Default 5), stroke-only so they follow the theme ──────────────────────────
def spot(kind):
    a = 'stroke="currentColor" fill="none" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "sala":
        body = ('<path d="M4 20L44 20L35 10L13 10z" %s/><path d="M9 20v18M19 20v18M29 20v18M39 20v18M6 38h36" %s/>'
                '<circle cx="24" cy="27" r="2.2" fill="var(--accent)" stroke="none"/>' % (a, a))
    elif kind == "garden":
        body = ('<path d="M6 40h36M10 34h28" %s/><path d="M16 34v-8M16 30q-5-1-6-6q5 0 6 6M16 28q4-5 9-4q-2 5-9 4" %s/>'
                '<path d="M32 34v-6M32 30q4-4 8-3q-2 4-8 3" %s/><circle cx="36" cy="10" r="3.2" fill="var(--accent)" stroke="none"/>' % (a, a, a))
    elif kind == "bmonk":
        body = ('<path d="M19 38Q12 34 13 27Q13 21 19 20L29 20Q35 21 35 27Q36 34 29 38z" %s/><path d="M18 20h12" %s/>'
                '<path d="M16 19Q16 12 24 12Q32 12 32 19" %s/><path d="M24 12v-4M22 8h4M20 38v5M28 38v5" %s/>'
                '<circle cx="24" cy="29" r="2.6" fill="var(--accent)" stroke="none"/>' % (a, a, a, a))
    else:
        body = ('<rect x="10" y="5" width="28" height="38" rx="3" %s/><path d="M15 13h18M15 19h18M15 25h13" %s/>'
                '<path d="M15 33h8" stroke="var(--accent)" stroke-width="2.2" stroke-linecap="round"/>' % (a, a))
    return '<svg class="spot" width="48" height="48" viewBox="0 0 48 48" aria-hidden="true">%s</svg>' % body


SHARE = B.SHARE


def header(t, km):
    langs = "".join('<span%s><b>%s</b></span>' % (' class="on"' if (i == 0) == (not km) else "", x) for i, x in enumerate(("EN", "ខ្មែរ")))
    return ('<header><span class="hl"><span class="wm">Silicon Wat ℠</span></span><span class="hr"><span class="seg">%s</span>'
            '<span class="sharebtn" aria-label="%s">%s</span></span></header>' % (langs, t("Share", "ចែករំលែក"), SHARE))


# ── the words, ONE copy: the boards (and later the prototype) read them, so they cannot drift ──────────────────────────
COPY = {
    "drawn": ("[ a drawing of the 3D scene ]", "[ គំនូរនៃទិដ្ឋភាព 3D ]"),
    "scroll": ("Scroll", "រំកិលចុះក្រោម"),
    "lab1": ("Dusk in a village: the wat at the center, and beside it a small open sala of glass with a kitchen, a food garden and a pond",
             "ពេលល្ងាចក្នុងភូមិមួយ៖ វត្តនៅកណ្តាល ហើយនៅក្បែរវា មានសាលាកញ្ចក់តូចមួយ បើកចំហ មានផ្ទះបាយ សួនដំណាំ និងស្រះមួយ"),
    "cap1a": ("Silica Wats ℠: a glass rest house, a kitchen and a food garden, beside a village wat.",
              "Silica Wats ℠៖ សាលាសម្រាកកញ្ចក់ ផ្ទះបាយ និងសួនដំណាំ នៅក្បែរវត្តក្នុងភូមិ។"),
    "cap1b": ("A design: none is built yet.", "នេះជាការរចនាប៉ុណ្ណោះ៖ មិនទាន់មានមួយណាត្រូវបានសាងសង់នៅឡើយទេ។"),
    "lab2": ("Under the sala's deep eaves: the kitchen, the garden beds, B-Monk caretakers at work, and visitors at the open gate",
             "នៅក្រោមចំណាំងដ៏វែងរបស់សាលា៖ ផ្ទះបាយ រងដំណាំ អ្នកថែទាំ B-Monk កំពុងធ្វើការ និងភ្ញៀវនៅមាត់ទ្វារដែលបើកចំហ"),
    "cap2a": ("Food grown here would be cooked here and given to anyone who comes, on the same terms for everyone.",
              "អាហារដែលដាំនៅទីនេះ នឹងត្រូវចម្អិននៅទីនេះ ហើយចែកជូនអ្នកណាក៏ដោយដែលមកដល់ ដោយលក្ខខណ្ឌដូចគ្នាសម្រាប់មនុស្សគ្រប់គ្នា។"),
    "cap2b": ("B-Monk™ caretakers would tend the garden and the kitchen: machines, never ordained, never monks of the Sangha.",
              "អ្នកថែទាំ B-Monk™ នឹងថែសួន និងផ្ទះបាយ៖ ពួកវាជាម៉ាស៊ីន មិនដែលបួស ហើយមិនមែនជាព្រះសង្ឃឡើយ។"),
    "lab3": ("An imagined landscape at night: villages, towns and a hillside, each wat with its sala and the same light, footpaths between them",
             "ទេសភាពស្រមៃនៅពេលយប់៖ ភូមិ ទីប្រជុំជន និងជម្រាលភ្នំ វត្តនីមួយៗមានសាលារបស់ខ្លួន និងពន្លឺដូចគ្នា មានផ្លូវដើរតភ្ជាប់គ្នា"),
    "cap3a": ("Each would stand beside a wat, govern itself, and keep the same light.",
              "នីមួយៗ នឹងនៅក្បែរវត្តមួយ គ្រប់គ្រងខ្លួនឯង ហើយរក្សាពន្លឺដូចគ្នា។"),
    "cap3b": ("The walks between them would make a path.", "ការដើរពីកន្លែងមួយទៅកន្លែងមួយ នឹងក្លាយជាផ្លូវមួយ។"),
    "work": ("What a Silica Wat would be", "អ្វីដែល Silica Wat មួយនឹងក្លាយជា"),
    "lab4": ("The same village at first light: the sala's lamps fade as the sun comes up over the gardens",
             "ភូមិដដែលនៅពេលព្រឹកព្រលឹម៖ ចង្កៀងនៃសាលាស្រអាប់ទៅវិញ នៅពេលព្រះអាទិត្យរះលើសួនដំណាំ"),
    "cap4a": ("Come and see.", "សូមមកមើលចុះ។"),
    # ⛔ never "this one is the Sangha's": no Sangha has blessed or owns any of this; the Three Jewels row says where you are
    "cap4b": ("Silicon Wat ℠ keeps one site for each of the Buddha, the Dharma and the Sangha.",
              "Silicon Wat ℠ មានគេហទំព័រមួយ សម្រាប់ព្រះពុទ្ធ ព្រះធម៌ និងព្រះសង្ឃ នីមួយៗ។"),
    "jewels": ("The Three Jewels", "ត្រៃរតនៈ"),
    "about": ("About Silica Wats ℠", "អំពី Silica Wats ℠"),
    "operated": ("Operated by Thon Ly until Silicon Wat ℠ is a nonprofit · support@siliconwat.org",
                 "ដំណើរការដោយ Thon Ly រហូតដល់ Silicon Wat ℠ ក្លាយជាអង្គការមិនរកប្រាក់ចំណេញ · support@siliconwat.org"),
    "visits": ("Visits are counted without cookies.", "ការចូលមើលត្រូវបានរាប់ដោយគ្មានខូគី។"),
    # the founder line (founder 2026-12-01, "let's go with Reciter"): never the CEO clause on a Silicon Wat page
    "founder": ('<a href="https://thonly.org">Thon Ly</a> is the Founder · <a href="https://missaquarius.com">Miss Aquarius℠ Titleholder</a> is the Reciter',
                '<a href="https://thonly.org">Thon Ly</a> ជាស្ថាបនិក · <a href="https://missaquarius.com">Miss Aquarius℠ Titleholder</a> ជាអ្នកសូត្រ'),
    "themes": (("System", "Light", "Dark"), ("ប្រព័ន្ធ", "ភ្លឺ", "ងងឹត")),
}
JEWELS = [(("Buddha", "ព្រះពុទ្ធ"), ("siliconwat.com", "siliconwat.com"), "https://siliconwat.com", False),
          (("Dharma", "ព្រះធម៌"), ("siliconwat.dev", "siliconwat.dev"), "https://siliconwat.dev", False),
          (("Sangha", "ព្រះសង្ឃ"), ("siliconwat.org · you are here", "siliconwat.org · អ្នកនៅទីនេះ"), None, True)]
DRAWN = COPY["drawn"]

CARDS = [
    ("sala", ("The sala", "សាលា"),
     ("A rest house in the old sense: shelter, food and a welcome for the stranger, as the rest houses on Angkor's old roads "
      "once gave. Offered beside a living wat, never in its place.",
      "សាលាសម្រាកតាមន័យចាស់៖ ជម្រក អាហារ និងការស្វាគមន៍អ្នកដំណើរ ដូចសាលាសម្រាក នៅតាមផ្លូវបុរាណនៃសម័យអង្គរ ធ្លាប់ផ្តល់ជូន។ "
      "ផ្តល់ជូននៅក្បែរវត្តដែលកំពុងរស់រវើក មិនដែលនៅជំនួសវត្តឡើយ។"),
     ("A design", "ការរចនា")),
    ("garden", ("The food garden", "សួនដំណាំ"),
     ("Grown on the spot, cooked in the kitchen, given to anyone at the gate, thanked after. What a garden cannot yet grow would be bought in; "
      "a meal is never sold. Anyone who wants to grow food at home could learn here.",
      "ដាំនៅនឹងកន្លែង ចម្អិននៅផ្ទះបាយ ចែកជូនអ្នកណាក៏ដោយនៅមាត់ទ្វារ ហើយអរគុណនៅពេលក្រោយ។ អ្វីដែលសួនមិនទាន់អាចដាំបាន នឹងត្រូវទិញចូល "
      "តែអាហារមិនដែលលក់ឡើយ។ អ្នកណាដែលចង់ដាំអាហារនៅផ្ទះ អាចរៀននៅទីនេះ។"),
     ("A design", "ការរចនា")),
    ("bmonk", ("B-Monk™ caretakers", "អ្នកថែទាំ B-Monk™"),
     ("Machines that would tend the garden, the kitchen and the rooms. They are not ordained and take no part in any rite; the "
      "living Sangha keeps every rite. A Silica Wat would house, feed and support human monks.",
      "ម៉ាស៊ីនដែលនឹងថែសួន ផ្ទះបាយ និងបន្ទប់។ ពួកវាមិនបានបួស ហើយមិនចូលរួមក្នុងពិធីណាមួយឡើយ៖ ពិធីទាំងអស់ នៅជាកិច្ចរបស់ព្រះសង្ឃ។ "
      "Silica Wat មួយនឹងផ្តល់ទីស្នាក់នៅ ចង្ហាន់ និងការគាំទ្រដល់ព្រះសង្ឃជាមនុស្ស។"),
     ("A design · none built", "ការរចនា · មិនទាន់សាងសង់")),
    ("today", ("What exists today", "អ្វីដែលមានថ្ងៃនេះ"),
     ("None is built. What exists is the design, written down and free for anyone to read. Anyone may come, and no one is asked "
      "to convert.",
      "មិនទាន់មានមួយណាត្រូវបានសាងសង់ទេ។ អ្វីដែលមាន គឺការរចនាដែលបានសរសេរទុក ហើយអ្នកណាក៏អាចអានបានដោយឥតគិតថ្លៃ។ "
      "អ្នកណាក៏អាចមកបាន ហើយគ្មាននរណាម្នាក់ត្រូវបានស្នើឲ្យប្តូរសាសនាឡើយ។"),
     ("Written down · CC0", "បានសរសេរទុក · CC0"),
     ("Read the design ↗", "អានការរចនា ↗"), "thonly.org/research/silica-wat-food-network"),
]


def cards(t):
    out = []
    for c in CARDS:
        kind, title, body, chip = c[:4]
        go = '<span class="go">%s</span><span class="url">%s</span>' % (t(*c[4]), c[5]) if len(c) > 4 else ""
        out.append('<div class="card">%s<h2>%s</h2><p>%s</p><span class="chip">%s</span>%s</div>' % (spot(kind), t(*title), t(*body), t(*chip), go))
    return "".join(out)


def lab(t, key):
    """A scene's label is an ATTRIBUTE: plain text only, never the markup keep() adds to a Khmer line."""
    return re.sub(r"<[^>]+>", "", t(*COPY[key]))


def L1(t, km):
    return ('<div class="hero">%s%s<p class="cap1">%s</p><p class="cap2">%s</p><span class="drawn">%s</span><span class="cue">%s ↓</span></div>'
            % (header(t, km), village_svg(label=lab(t, "lab1")), t(*COPY["cap1a"]), t(*COPY["cap1b"]), t(*DRAWN), t(*COPY["scroll"])))


def L2(t, km):
    return ('<div class="hero">%s%s<p class="cap1">%s</p><p class="cap2">%s</p><span class="drawn">%s</span></div>'
            % (header(t, km), garden_svg(label=lab(t, "lab2")), t(*COPY["cap2a"]), t(*COPY["cap2b"]), t(*DRAWN)))


def L3(t, km):
    return ('<div class="hero">%s%s<p class="cap1">%s</p><p class="cap2">%s</p><span class="drawn">%s</span></div>'
            '<h2 class="wh">%s</h2>%s'
            % (header(t, km), many_svg(label=lab(t, "lab3")), t(*COPY["cap3a"]), t(*COPY["cap3b"]), t(*DRAWN), t(*COPY["work"]), cards(t)))


def L4(t, km, dark=False):
    themes = "".join('<span%s>%s</span>' % (' class="on"' if i == (2 if dark else 0) else "", x) for i, x in enumerate(t(*COPY["themes"])))
    jewels = "".join('<div class="jewel%s"><b>%s</b><span>%s</span></div>' % (" here" if here else "", t(*name), t(*where))
                     for name, where, _href, here in JEWELS)
    founder = re.sub(r' href="[^"]*"', "", t(*COPY["founder"]))  # a drawing links nowhere
    return ('<div class="hero dawn">%s%s<p class="cap1">%s</p><p class="cap2">%s</p><span class="drawn">%s</span></div>'
            '<h2 class="wh">%s</h2>%s<a class="about">%s →</a>'
            '<div class="lfoot"><p>%s</p><p>%s</p><div class="row2"><span class="who">%s</span><span class="seg">%s</span></div></div>'
            % (header(t, km), dawn_svg(label=lab(t, "lab4")), t(*COPY["cap4a"]), t(*COPY["cap4b"]), t(*DRAWN),
               t(*COPY["jewels"]), jewels, t(*COPY["about"]), t(*COPY["operated"]), t(*COPY["visits"]), founder, themes))


def D1(t, km):
    return ('<div class="hero">%s<div class="split"><div><p class="cap1">%s</p><p class="cap2">%s</p><span class="drawn">%s</span></div>%s</div></div>'
            % (header(t, km), t(*COPY["cap1a"]), t(*COPY["cap1b"]), t(*DRAWN), village_svg(label=lab(t, "lab1"))))


SCREENS = [("1", "One sala beside a village wat", L1), ("2", "The garden and the kitchen", L2),
           ("3", "Many lights, and what a Silica Wat would be", L3), ("4", "First light, the Three Jewels, the footer", L4)]


def keep(km):
    """Safari (iOS 17.0 and 26.5) breaks a Khmer line BEFORE the repetition sign ៗ (/safari's record): keep such a word whole."""
    return re.sub(r"([ក-៿]+ៗ)", r'<span style="white-space:nowrap">\1</span>', km)


def page(sid, render, lang, dark=False, desk=False):
    km = lang == "km"
    t = (lambda e, k: keep(k) if isinstance(k, str) else k) if km else (lambda e, k: e)
    body = render(t, km, dark) if render is L4 else render(t, km)
    body = body.replace("℠", '<span class="sm">℠</span>')
    plain = re.sub(r"<[^>]+>", " ", re.sub(r"<svg.*?</svg>", " ", body, flags=re.S))
    labels = " ".join(re.findall(r'aria-label="([^"]*)"', body))
    for pat in BARRED + ([r"ធនាគារ"] if km else []):
        for where, text in (("text", plain), ("label", labels)):
            assert not re.search(pat, text, re.I), "L%s/%s: barred %r in the %s" % (sid, lang, pat, where)
    assert not re.search(r"\d\s*%|[០-៩]\s*%", plain), "L%s/%s: a percentage" % (sid, lang)
    assert B.EMBLEM_SIG not in body, "L%s: the B-Emblem path is in a Silicon Wat board" % sid
    if not km:
        assert not re.search(r"[ក-៿]", re.sub(r"<svg.*?</svg>", "", body, flags=re.S).replace("ខ្មែរ", "")), "L%s/en: Khmer outside the toggle" % sid
    band = "Khmer: our draft, not yet reviewed · ភាសាខ្មែរ៖ សេចក្តីព្រាងរបស់យើង មិនទាន់បានពិនិត្យ" if km else ""
    cls = " ".join(c for c in (lang, "dark" if dark else "", "desk" if desk else "") if c)
    return """<!doctype html>
<html lang="%s" class="%s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=%d">
<meta name="googlebot" content="noindex,nofollow"><meta name="bingbot" content="noindex,nofollow">
<meta name="slurp" content="noindex,nofollow"><meta name="yandex" content="noindex,nofollow">
<title>siliconwat.org landing drawings · %s</title>
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<style>[hidden]{display:none!important}</style>
%s
<link rel="stylesheet" href="board.css?v=@CSSV@">
<link rel="stylesheet" href="landing.css?v=@LCSSV@">
</head>
<body>
%s<div class="app">
%s
</div>
</body>
</html>
""" % (lang, cls, DW if desk else W, sid, B.FONTS, '<div class="band">%s</div>' % band if band else "", fill(body))


def main():
    lcss = fill(io.open(os.path.join(HERE, "landing.base.css"), encoding="utf-8").read())
    io.open(os.path.join(HERE, "landing.css"), "w", encoding="utf-8").write(lcss)
    lv = hashlib.sha256(lcss.encode()).hexdigest()[:8]
    cv = hashlib.sha256(io.open(os.path.join(HERE, "board.css"), "rb").read()).hexdigest()[:8]
    hpath = os.path.join(HERE, "heights.json")
    hts = json.load(io.open(hpath)) if os.path.exists(hpath) else {}
    hh = lambda f, base=H: max(base, int(hts.get(f, base)))
    stamp = lambda s: s.replace("@CSSV@", cv).replace("@LCSSV@", lv)
    boards = []
    files = {}
    for i, (sid, title, render) in enumerate(SCREENS):
        for lang in ("en", "km"):
            f = "L%s%s.html" % (sid, "" if lang == "en" else "Km")
            files[f] = (stamp(page(sid, render, lang)), "%s · %s, %s, phone" % (sid, title, "English" if lang == "en" else "Khmer"), W, i, lang)
    y_km = max([H] + [hh(f) for f, v in files.items() if v[4] == "en"]) + 160
    for f, (doc, title, w, i, lang) in files.items():
        io.open(os.path.join(HERE, f), "w", encoding="utf-8").write(doc)
        boards.append({"file": f, "page": PAGE, "title": title, "w": w, "h": hh(f), "x": i * (W + 80), "y": 0 if lang == "en" else y_km})
    y3 = y_km + max([H] + [hh(f) for f, v in files.items() if v[4] == "km"]) + 160
    x = 0
    for f, sid, render, title, dark, desk in (("LD1.html", "1", D1, "1 · One sala beside a village wat, English, desktop", False, True),
                                               ("L3Dark.html", "3", L3, "3 · Many lights and the cards, dark pass, English, phone", True, False),
                                               ("L4Dark.html", "4", L4, "4 · The Three Jewels and the footer, dark pass, English, phone", True, False)):
        io.open(os.path.join(HERE, f), "w", encoding="utf-8").write(stamp(page(sid, render, "en", dark=dark, desk=desk)))
        w = DW if desk else W
        boards.append({"file": f, "page": PAGE, "title": title, "w": w, "h": hh(f, DH if desk else H), "x": x, "y": y3})
        x += w + 80
    canvas = {"pages": [{"id": PAGE, "name": "siliconwat.org (the landing)"}], "artboards": boards, "annotations": [],
              "launch": {"page": PAGE, "view": "canvas"}}
    io.open(os.path.join(HERE, "canvas.json"), "w", encoding="utf-8").write(json.dumps(canvas, ensure_ascii=False, indent=1))
    print("%d landing artboards written · landing.css v=%s" % (len(boards), lv))


if __name__ == "__main__":
    main()
