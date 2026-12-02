#!/usr/bin/env python3
"""Generate the siliconwat.org landing's artboards (roadmap A775(b)) and write them into canvas.json as the page "landing".

    python3 build-boards.py && python3 build-landing.py      # then measure, both again, index, wall (see README)

The spec is private; these drawings follow it. The scene is DRAWN here in flat SVG as a stand-in for the 3D scene of
phase 3: one Silica Wat drawn as a REST AREA standing on its own by a walking path (founder 2026-12-01 ~21:00): a glass
sala (open-sided, deep eaves) with its kitchen, food garden and pond; the garden at work with B-Monk caretakers and walkers;
many rest areas along the paths of an imagined world, each with the same light; the same rest area at first light.
A design: none of it is built. The landscape is imagined: no real map, no real place.

A Silicon Wat surface: no B-Emblem and no heart, and not an H3 surface, so no not-a-chartered-bank footer. No robed figure
is drawn anywhere. The B-Monk is a stone-gray clay jar in its OWN indigo work apron (founder 2026-12-01: never a robe, never a
cloth over one shoulder, never saffron, orange, ochre, maroon or white): a machine that must never read as a monk.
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
                     r"\bclients?\b", r"\brobed\b", r"\b(in|wears?|wearing|dressed in|clothed in) (an? |the |their |its )?(\w+ )?robes?\b", r"saffron", r"\bhub\b", r"\bfood bank\b",
                     r"\d[\d,]*\s+(silica wats|wats|salas)\b",
                     r"village wat", r"beside (a|the|its own) (living )?wat"]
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


# ── the glass sala: an OPEN-SIDED rest house under deep eaves (climate: never a sealed glass box), lit from inside ─────
def sala(cx, base, s=1.0, lit=1.0, kitchen=True, day=False, hammocks=False):
    p = []
    if lit > 0:
        p.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="@LIGHT@" opacity="%s" filter="url(#soft)"/>'
                 % (n(cx), n(base - 26 * s), n(52 * s), n(24 * s), n(0.55 * lit)))
    post = "@WALL_DIM@" if not day else "@CLAY_EDGE@"
    p.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (n(cx - 48 * s), n(base - 8 * s), n(96 * s), n(8 * s), post))
    for i in range(6):
        x = cx - 42 * s + i * 16.8 * s
        p.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (n(x - 1.1 * s), n(base - 50 * s), n(2.2 * s), n(42 * s), post))
    if hammocks:  # what says REST at a glance: hammocks slung between the posts, as at a roadside rest stop
        for i, cloth in ((0, "@CLOTH_1@"), (3, "@CLOTH_2@")):
            x0, x1 = cx - 42 * s + i * 16.8 * s, cx - 42 * s + (i + 1) * 16.8 * s
            p.append('<path d="M%s %sQ%s %s %s %s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"/>'
                     % (n(x0), n(base - 34 * s), n((x0 + x1) / 2), n(base - 18 * s), n(x1), n(base - 34 * s), cloth, n(3.2 * s)))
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
    p.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (n(x), n(y - 25 * s), n(3.2 * s), e))                  # the lamp's window
    if lit:
        p.append('<circle cx="%s" cy="%s" r="%s" fill="@LIGHT@" filter="url(#glow)"/>' % (n(x), n(y - 25 * s), n(2.2 * s)))
    # its own uniform (founder 2026-12-01): a work apron at the WAIST in indigo, tied at the sides; ⛔ never over a shoulder
    p.append('<path d="M%s %sL%s %sL%s %sQ%s %s %s %sz" fill="@APRON@" stroke="@APRON_EDGE@" stroke-width="%s"/>'
             % (n(x - 9.5 * s), n(y - 20 * s), n(x + 9.5 * s), n(y - 20 * s), n(x + 8 * s), n(y - 10 * s), n(x), n(y - 8.6 * s), n(x - 8 * s), n(y - 10 * s), n(0.7 * s)))
    p.append('<path d="M%s %sh%s" stroke="@APRON_EDGE@" stroke-width="%s" stroke-linecap="round"/>' % (n(x - 12 * s), n(y - 20 * s), n(24 * s), n(1.3 * s)))
    p.append('<path d="M%s %sh%s" stroke="@APRON_EDGE@" stroke-width="%s" opacity=".7"/>' % (n(x - 4 * s), n(y - 15 * s), n(8 * s), n(0.6 * s)))  # a pocket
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


def walker(x, y, s=1.0, cloth="@CLOTH_2@", skin="@SKIN_1@", hair="@HAIR@", bun=False, face=1):
    """Someone who walks from place to place: a pack on the back and a stick. A drawn figure, never a real person."""
    p = ['<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="@PACK@"/>' % (n(x - face * 9 * s - 3 * s), n(y - 33 * s), n(7 * s), n(13 * s), n(2 * s))]
    p.append(person(x, y, s, cloth, skin, hair, bun))
    p.append('<path d="M%s %sL%s %s" stroke="@PATH@" stroke-width="%s" stroke-linecap="round"/>' % (n(x + face * 9 * s), n(y - 30 * s), n(x + face * 11 * s), n(y + 1 * s), n(1.4 * s)))
    return "<g>%s</g>" % "".join(p)


def ground_band(w, y, h, c):
    return '<rect x="0" y="%s" width="%s" height="%s" fill="%s"/>' % (n(y), n(w), n(h), c)


# ── step 1: dusk on a walking path: ONE rest area standing on its own (founder 2026-12-01 ~21:00: never beside a wat) ──
def restarea_svg(w=390, h=560, label=""):
    r = rng(11)
    hz = h * 0.6
    p = [defs(), '<rect width="%s" height="%s" fill="url(#sky)"/>' % (w, n(hz)), stars(r, w, hz * 0.5, 26),
         '<path d="M0 %s Q%s %s %s %s T%s %s V%s H0z" fill="@GROUND_2@"/>' % (n(hz - 30), n(w * 0.3), n(hz - 70), n(w * 0.55), n(hz - 34), n(w), n(hz - 46), n(h)),
         '<path d="M0 %s Q%s %s %s %s T%s %s V%s H0z" fill="@GROUND@" opacity=".8"/>' % (n(hz - 6), n(w * 0.35), n(hz - 22), n(w * 0.6), n(hz - 8), n(w), n(hz - 12), n(h)),
         ground_band(w, hz, h - hz, "@GROUND@")]
    # the walking path: from the viewer, past the rest area, on over the hill
    p.append('<path d="M%s %sQ%s %s %s %sQ%s %s %s %s" fill="none" stroke="@PATH@" stroke-width="26" stroke-linecap="round" opacity=".2"/>'
             % (n(w * 0.32), n(h + 10), n(w * 0.36), n(hz + 90), n(w * 0.46), n(hz + 40), n(w * 0.56), n(hz + 6), n(w * 0.2), n(hz - 24)))
    p.append('<path d="M%s %sQ%s %s %s %s" fill="none" stroke="@PATH@" stroke-width="1.6" stroke-dasharray="3 4" opacity=".5"/>'
             % (n(w * 0.2), n(hz - 24), n(w * 0.1), n(hz - 34), n(-4), n(hz - 30)))
    p += [palm(26, hz - 8, 1.0), tree(w * 0.86, hz + 6, 1.15), tree(w * 0.26, hz + 4, 1.0, "@LEAF_2@"), palm(w - 14, hz + 4, 1.2)]
    p.append(sala(w * 0.6, hz + 34, 0.95, hammocks=True))                 # the rest area: open-sided, deep eaves, lit from inside
    p.append(beds(w * 0.6, hz + 70, 11, 3, 1.0, r))
    p.append(pond(w * 0.2, hz + 66, 50, 12, 1.1))
    p.append(bmonk(w * 0.82, hz + 104, 0.62, "carry"))
    p.append(walker(w * 0.38, hz + 128, 0.9, "@CLOTH_1@", "@SKIN_2@", face=1))
    for x0, y0, k in ((24, h - 34, 1.3), (90, h - 18, 1.0), (330, h - 26, 1.2)):  # low shrubs in front
        p.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="@GROUND_2@"/>' % (n(x0), n(y0), n(22 * k), n(10 * k)))
    p.append(palm(8, h - 10, 2.4))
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
    p.append(walker(26, 346, 0.95, "@CLOTH_2@", "@SKIN_1@", face=1))
    p.append(walker(362, 360, 1.05, "@CLOTH_3@", "@SKIN_3@", bun=True, face=-1))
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
         '<path d="M0 350 Q110 330 220 352 T390 340 V%s H0z" fill="@GROUND@"/>' % h,
         '<path d="M250 %s Q300 %s 330 %s T390 %s V%s H250z" fill="@SEA@" opacity=".9"/>' % (h, h - 40, h - 46, h - 70, h),   # a coast
         '<path d="M262 %s Q300 %s 330 %s T390 %s" fill="none" stroke="@GLASS_EDGE@" stroke-width=".8" opacity=".35"/>' % (h - 6, h - 40, h - 48, h - 72)]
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
    for x, y, s in SITES:  # every place the same: a rest area, its garden, the same light (⛔ no wat beside any)
        p.append(tree(x - 34 * s, y + 2, s * 0.8))
        p.append(sala(x, y, s * 0.75, lit=1.0, kitchen=False))
        p.append(beds(x - 18 * s, y + 10 * s, 5, 1, s * 0.9, r))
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
    p.append(sala(w * 0.5, hz + 26, 0.8, lit=0.18, day=True, hammocks=True))
    p.append(beds(w * 0.56, hz + 46, 11, 3, 0.9, r, day=True))
    p.append(pond(w * 0.18, hz + 54, 44, 10, 1.0, day=True))
    p.append('<path d="M%s %sQ%s %s %s %s" fill="none" stroke="@PATH@" stroke-width="2.4" stroke-dasharray="3 4"/>'
             % (n(w * 0.76), n(hz + 24), n(w * 0.7), n(hz + 80), n(w * 0.5), n(h + 4)))
    p.append(bmonk(w * 0.72, hz + 96, 0.8, "carry", lit=False))
    p.append(walker(w * 0.56, hz + 124, 0.85, "@CLOTH_1@", "@SKIN_1@", face=-1))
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
                '<path d="M15 30h18M17 30l1 7h12l1-7" %s/><circle cx="24" cy="25" r="2.4" fill="var(--accent)" stroke="none"/>' % (a, a, a, a, a))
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
    "lab1": ("Dusk on a walking path: a small open sala of glass, lit from inside, with a kitchen, a food garden, a pond and shade trees, and a walker arriving",
             "ពេលល្ងាចលើផ្លូវដើរមួយ៖ សាលាកញ្ចក់តូចមួយ បើកចំហ មានពន្លឺនៅខាងក្នុង មានផ្ទះបាយ សួនដំណាំ ស្រះ និងដើមឈើម្លប់ ហើយមានអ្នកដើរម្នាក់កំពុងមកដល់"),
    "cap1a": ("Silica Wats ℠ are rest areas for those who walk, with a kitchen and a food garden.",
              "Silica Wats ℠ គឺជាកន្លែងសម្រាកសម្រាប់អ្នកដើរ មានផ្ទះបាយ និងសួនដំណាំ។"),
    "cap1b": ("A design: none is built yet.", "នេះជាការរចនាប៉ុណ្ណោះ៖ មិនទាន់មានមួយណាត្រូវបានសាងសង់នៅឡើយទេ។"),
    "lab2": ("Under the sala's deep eaves: the kitchen, the garden beds, B-Monk caretakers at work in their aprons, and walkers with packs at the open gate",
             "នៅក្រោមចំណាំងដ៏វែងរបស់សាលា៖ ផ្ទះបាយ រងដំណាំ អ្នកថែទាំ B-Monk ក្នុងសំលៀកបំពាក់ធ្វើការ និងអ្នកដើរដែលស្ពាយកាបូប នៅមាត់ទ្វារដែលបើកចំហ"),
    "cap2a": ("Food grown here would be cooked here and given to anyone who comes, on the same terms for everyone.",
              "អាហារដែលដាំនៅទីនេះ នឹងត្រូវចម្អិននៅទីនេះ ហើយចែកជូនអ្នកណាក៏ដោយដែលមកដល់ ដោយលក្ខខណ្ឌដូចគ្នាសម្រាប់មនុស្សគ្រប់គ្នា។"),
    "cap2b": ("B-Monk™ caretakers would tend the garden and the kitchen: machines, never ordained, never monks of the Sangha.",
              "អ្នកថែទាំ B-Monk™ នឹងថែសួន និងផ្ទះបាយ៖ ពួកវាជាម៉ាស៊ីន មិនដែលបួស ហើយមិនមែនជាព្រះសង្ឃឡើយ។"),
    "lab3": ("An imagined world at night: plains, hills, towns and a coast, rest areas along the footpaths, each with the same light",
             "ពិភពស្រមៃនៅពេលយប់៖ វាលទំនាប ភ្នំ ទីប្រជុំជន និងឆ្នេរសមុទ្រ មានកន្លែងសម្រាកនៅតាមផ្លូវដើរ ហើយនីមួយៗមានពន្លឺដូចគ្នា"),
    "cap3a": ("Each would govern itself and keep the same light.",
              "នីមួយៗ នឹងគ្រប់គ្រងខ្លួនឯង ហើយរក្សាពន្លឺដូចគ្នា។"),
    "cap3b": ("The walks between them would make a path.", "ការដើរពីកន្លែងមួយទៅកន្លែងមួយ នឹងក្លាយជាផ្លូវមួយ។"),
    "work": ("What a Silica Wat would be", "អ្វីដែល Silica Wat មួយនឹងក្លាយជា"),
    "lab4": ("The same rest area at first light: its lamps fade as the sun comes up over the garden, and a walker sets out",
             "កន្លែងសម្រាកដដែលនៅពេលព្រឹកព្រលឹម៖ ចង្កៀងស្រអាប់ទៅវិញ នៅពេលព្រះអាទិត្យរះលើសួនដំណាំ ហើយអ្នកដើរម្នាក់ចេញដំណើរ"),
    "cap4a": ("Come and see.", "សូមមកមើលចុះ។"),
    # ⛔ never "this one is the Sangha's": no Sangha has blessed or owns any of this; the Three Jewels row says where you are
    "cap4b": ("Silicon Wat keeps one site for each of the Buddha, the Dharma and the Sangha.",
              "Silicon Wat មានគេហទំព័រមួយ សម្រាប់ព្រះពុទ្ធ ព្រះធម៌ និងព្រះសង្ឃ នីមួយៗ។"),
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
     ("A rest house in the old sense: shelter, food and a welcome for whoever walks, as the rest houses on Angkor's old roads "
      "once gave. Rest areas on the walking paths of the world, for monks who walk from place to place and for lay pilgrims.",
      "សាលាសម្រាកតាមន័យចាស់៖ ជម្រក អាហារ និងការស្វាគមន៍អ្នកណាក៏ដោយដែលដើរកាត់ ដូចសាលាសម្រាក នៅតាមផ្លូវបុរាណនៃសម័យអង្គរ ធ្លាប់ផ្តល់ជូន។ "
      "កន្លែងសម្រាកនៅតាមផ្លូវដើរទូទាំងពិភពលោក សម្រាប់ព្រះសង្ឃដែលនិមន្តពីកន្លែងមួយទៅកន្លែងមួយ និងសម្រាប់អ្នកធម្មយាត្រា។"),
     ("A design", "ការរចនា")),
    ("garden", ("The food garden", "សួនដំណាំ"),
     ("Grown on the spot, cooked in the kitchen, given to anyone at the gate, thanked after. What a garden cannot yet grow would be bought in; "
      "a meal is never sold. Anyone who wants to grow food at home could learn here.",
      "ដាំនៅនឹងកន្លែង ចម្អិននៅផ្ទះបាយ ចែកជូនអ្នកណាក៏ដោយនៅមាត់ទ្វារ ហើយអរគុណនៅពេលក្រោយ។ អ្វីដែលសួនមិនទាន់អាចដាំបាន នឹងត្រូវទិញចូល "
      "តែអាហារមិនដែលលក់ឡើយ។ អ្នកណាដែលចង់ដាំអាហារនៅផ្ទះ អាចរៀននៅទីនេះ។"),
     ("A design", "ការរចនា")),
    ("bmonk", ("B-Monk™ caretakers", "អ្នកថែទាំ B-Monk™"),
     ("Machines that would tend the garden, the kitchen and the rooms, in their own work aprons, never a robe. They are not "
      "ordained and take no part in any rite; the living Sangha keeps every rite. A Silica Wat would welcome and feed the monks "
      "who walk, and give them a place to rest.",
      "ម៉ាស៊ីនដែលនឹងថែសួន ផ្ទះបាយ និងបន្ទប់ ក្នុងសំលៀកបំពាក់ធ្វើការរបស់ខ្លួន មិនដែលស្លៀកស្បង់ចីវរឡើយ។ ពួកវាមិនបានបួស ហើយមិនចូលរួមក្នុងពិធីណាមួយឡើយ៖ ពិធីទាំងអស់ នៅជាកិច្ចរបស់ព្រះសង្ឃ។ "
      "Silica Wat មួយ នឹងស្វាគមន៍ ប្រគេនចង្ហាន់ និងផ្តល់កន្លែងសម្រាកដល់ព្រះសង្ឃដែលនិមន្តតាមផ្លូវ។"),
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
            % (header(t, km), restarea_svg(label=lab(t, "lab1")), t(*COPY["cap1a"]), t(*COPY["cap1b"]), t(*DRAWN), t(*COPY["scroll"])))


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
            % (header(t, km), t(*COPY["cap1a"]), t(*COPY["cap1b"]), t(*DRAWN), restarea_svg(label=lab(t, "lab1"))))


SCREENS = [("1", "One rest area at dusk", L1), ("2", "The garden and the kitchen", L2),
           ("3", "Many lights, and what a Silica Wat would be", L3), ("4", "First light, the Three Jewels, the footer", L4)]


def keep(km):
    """Safari (iOS 17.0 and 26.5) breaks a Khmer line BEFORE the repetition sign ៗ (/safari's record): keep such a word whole."""
    return re.sub(r"([ក-៿]+ៗ)", r'<span style="white-space:nowrap">\1</span>', km)


def tt(en, km):
    return '<span class="t-en">%s</span><span class="t-km" lang="km">%s</span>' % (en, keep(km))


def proto_cards():
    out = []
    for c in CARDS:
        kind, title, body, chip = c[:4]
        # the food paper's v7 is live (2026-12-01: the rest-area §2.4 and the Sig-8 repair), so its one link is live too
        go = '<a class="go" href="https://%s">%s</a><span class="url">%s</span>' % (c[5], tt(*c[4]), c[5]) if len(c) > 4 else ""
        out.append('<div class="card">%s<h3>%s</h3><p>%s</p><span class="chip">%s</span>%s</div>' % (spot(kind), tt(*title), tt(*body), tt(*chip), go))
    return "".join(out)


# ── phase 3: the prototype, ONE page that scrolls through the 3D scene (landing.html) ───────────────────────────────────
def proto(scene_js, scene_v, css):
    stills = [restarea_svg(label=COPY["lab1"][0]), garden_svg(label=COPY["lab2"][0]), many_svg(label=COPY["lab3"][0]), dawn_svg(label=COPY["lab4"][0])]

    def beat(i, a, b, dawn=False):
        return ('<section class="beat%s" data-beat="%d"><figure class="still">%s</figure><div class="cap"><p class="cap1">%s</p><p class="cap2">%s</p>%s</div></section>'
                % (" dawn" if dawn else "", i, stills[i], tt(*COPY[a]), tt(*COPY[b]), '<span class="cue">%s ↓</span>' % tt(*COPY["scroll"]) if i == 0 else ""))
    jewels = "".join('<%s class="jewel%s"%s><b>%s</b><span>%s</span></%s>' % ("a" if href else "div", " here" if here else "", ' href="%s"' % href if href else "",
                                                                         tt(*name), tt(*where), "a" if href else "div")
                     for name, where, href, here in JEWELS)
    themes = "".join('<button type="button" data-theme="%s"><b>%s</b></button>' % (k, tt(en, km)) for k, en, km in
                     zip(("system", "light", "dark"), COPY["themes"][0], COPY["themes"][1]))
    body = ('<header class="bar"><span class="wm">Silicon Wat ℠</span><span class="hr"><span class="seg"><button type="button" data-lang="en"><b>EN</b></button>'
            '<button type="button" data-lang="km"><b>ខ្មែរ</b></button></span><button type="button" class="icon" id="share" aria-label="Share">%s</button></span>'
            '<div class="draft">Khmer: our draft, not yet reviewed · ភាសាខ្មែរ៖ សេចក្តីព្រាងរបស់យើង មិនទាន់បានពិនិត្យ</div></header>'
            '<main>%s%s%s<section class="panel"><h2>%s</h2>%s</section>%s<section class="panel"><h2>%s</h2>%s<span class="about">%s →</span></section>'
            '<footer class="panel"><p>%s</p><p>%s</p><div class="row2"><span class="who">%s</span><span class="seg">%s</span></div>'
            '<p class="proto">%s</p></footer></main><div id="toast" hidden>%s</div>'
            % (SHARE, beat(0, "cap1a", "cap1b"), beat(1, "cap2a", "cap2b"), beat(2, "cap3a", "cap3b"), tt(*COPY["work"]), proto_cards(),
               beat(3, "cap4a", "cap4b", dawn=True), tt(*COPY["jewels"]), jewels, tt(*COPY["about"]), tt(*COPY["operated"]), tt(*COPY["visits"]),
               tt(*COPY["founder"]), themes,
               tt("A prototype on the drawings site: it charges nobody, and nothing here is built.",
                  "គំរូសាកល្បង នៅលើគេហទំព័រគំនូរ៖ មិនគិតប្រាក់នរណាទេ ហើយគ្មានអ្វីនៅទីនេះត្រូវបានសាងសង់ទេ។"),
               tt("Link copied", "បានចម្លងតំណ")))
    body = body.replace("℠", '<span class="sm">℠</span>')
    plain = re.sub(r"<[^>]+>", " ", re.sub(r"<(svg|script|style)\b.*?</\1>", " ", body, flags=re.S))
    labels = " ".join(re.findall(r'aria-label="([^"]*)"', body))
    for pat in BARRED + [r"ធនាគារ"]:
        for where, text in (("text", plain), ("label", labels)):
            assert not re.search(pat, text, re.I), "landing.html: barred %r in the %s" % (pat, where)
    assert not re.search(r"\d\s*%|[០-៩]\s*%", plain), "landing.html: a percentage"
    assert B.EMBLEM_SIG not in body, "landing.html: the B-Emblem path is in a Silicon Wat page"
    js = r"""(function(){var root=document.documentElement;
function pressed(sel,key,v){document.querySelectorAll(sel).forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset[key]===v))})}
function setLang(l){root.classList.toggle('km',l==='km');root.classList.toggle('en',l!=='km');root.lang=l==='km'?'km':'en';pressed('[data-lang]','lang',l)}
var lq=location.search.match(/[?&]lang=(en|km)\b/),l=lq?lq[1]:null;if(!l){try{l=localStorage.getItem('sw-lang')}catch(e){}}
if(!l&&/^km\b/i.test(navigator.language||''))l='km';
if(!l){try{l=Intl.DateTimeFormat().resolvedOptions().timeZone==='Asia/Phnom_Penh'?'km':'en'}catch(e){l='en'}}
setLang(l);
document.querySelectorAll('[data-lang]').forEach(function(b){b.addEventListener('click',function(){setLang(b.dataset.lang);try{localStorage.setItem('sw-lang',b.dataset.lang)}catch(e){}dispatchEvent(new Event('resize'))})});
function setTheme(m){root.classList.remove('t-system','t-light','t-dark');root.classList.add('t-'+m);pressed('[data-theme]','theme',m)}
var m='system';try{m=localStorage.getItem('sw-theme')||'system'}catch(e){}
setTheme(m);
document.querySelectorAll('[data-theme]').forEach(function(b){b.addEventListener('click',function(){setTheme(b.dataset.theme);try{localStorage.setItem('sw-theme',b.dataset.theme)}catch(e){}})});
document.getElementById('share').addEventListener('click',async function(){var url=location.href.split('?')[0];
try{if(navigator.share){await navigator.share({title:document.title,url:url});return}}catch(e){if(e&&e.name==='AbortError')return}
try{await navigator.clipboard.writeText(url);var t=document.getElementById('toast');t.hidden=false;setTimeout(function(){t.hidden=true},2200)}catch(e){window.prompt('',url)}});
var bm=location.search.match(/[?&]beat=(\d)/);if(bm)addEventListener('load',function(){var el=document.querySelector('[data-beat="'+bm[1]+'"]');if(el)el.scrollIntoView()});
})();"""
    colors = json.dumps(dict((k, v) for k, v in __import__("brand").SCENE.items()))
    return """<!doctype html>
<html lang="en" class="en t-system">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="googlebot" content="noindex,nofollow"><meta name="bingbot" content="noindex,nofollow">
<meta name="slurp" content="noindex,nofollow"><meta name="yandex" content="noindex,nofollow">
<title>siliconwat.org: the landing, a prototype</title>
<meta name="description" content="Silica Wats: rest areas for those who walk, with a kitchen and a food garden. A design: none is built yet. A prototype of the siliconwat.org landing, in English and Khmer.">
<meta property="og:type" content="website"><meta property="og:site_name" content="demo.siliconwat.org">
<meta property="og:title" content="siliconwat.org: the landing, a prototype">
<meta property="og:description" content="Silica Wats: rest areas for those who walk. A design: none is built yet. Scroll through it in 3D.">
<meta property="og:url" content="https://demo.siliconwat.org/landing.html">
<meta property="og:image" content="https://demo.siliconwat.org/og-landing.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="A rest area at first light on a walking path: an open sala with a glass roof, a garden, and a walker setting out.">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://demo.siliconwat.org/og-landing.png">
<meta name="theme-color" content="@NIGHT@">
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<style>[hidden]{display:none!important}</style>
%s
<style>%s</style>
<script src="./analytics.js"></script>
<script type="application/json" id="scene-colors">%s</script>
</head>
<body>
<canvas id="scene" aria-hidden="true"></canvas>
%s
<script>%s</script>
<script type="module" src="%s?v=%s"></script>
</body>
</html>
""" % (B.FONTS, css, colors, fill(body), js, scene_js, scene_v)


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
    for f, sid, render, title, dark, desk in (("LD1.html", "1", D1, "1 · One rest area at dusk, English, desktop", False, True),
                                               ("L3Dark.html", "3", L3, "3 · Many lights and the cards, dark pass, English, phone", True, False),
                                               ("L4Dark.html", "4", L4, "4 · The Three Jewels and the footer, dark pass, English, phone", True, False)):
        io.open(os.path.join(HERE, f), "w", encoding="utf-8").write(stamp(page(sid, render, "en", dark=dark, desk=desk)))
        w = DW if desk else W
        boards.append({"file": f, "page": PAGE, "title": title, "w": w, "h": hh(f, DH if desk else H), "x": x, "y": y3})
        x += w + 80
    pcss = fill(io.open(os.path.join(HERE, "landing-proto.base.css"), encoding="utf-8").read())
    sjs = os.path.join(HERE, "landing-scene.js")
    if os.path.exists(sjs):
        sv = hashlib.sha256(io.open(sjs, "rb").read()).hexdigest()[:8]
        io.open(os.path.join(HERE, "landing.html"), "w", encoding="utf-8").write(proto("landing-scene.js", sv, pcss))
        print("landing.html written (scene v=%s)" % sv)
    else:
        print("landing.html NOT written: landing-scene.js is missing; bundle it first (README)")
    canvas = {"pages": [{"id": PAGE, "name": "siliconwat.org (the landing)"}], "artboards": boards, "annotations": [],
              "launch": {"page": PAGE, "view": "canvas"}}
    io.open(os.path.join(HERE, "canvas.json"), "w", encoding="utf-8").write(json.dumps(canvas, ensure_ascii=False, indent=1))
    print("%d landing artboards written · landing.css v=%s" % (len(boards), lv))


if __name__ == "__main__":
    main()
