# demo.siliconwat.org

Drawings of the `siliconwat.org` landing.

**The landing:** Silica Wats, drawn as rest areas on the walking paths of the world, each standing on its own (founder 2026-12-01): a glass sala (an open-sided rest house) with hammocks, its kitchen, food garden and pond, for monks and lay pilgrims who walk. B-Monk caretakers tend the garden and the kitchen in their own work aprons: machines, never ordained, never in a robe. A design: none is built yet. Four steps of one scroll (one rest area at dusk, the garden and the kitchen, many lights across an imagined world, first light), each on a phone in English and Khmer, one on a computer, and a dark pass. Drawn flat here; the page itself will be 3D. The landscape is imagined: no real place is drawn.

**Front door:** <https://demo.siliconwat.org/> · **The wall** (every screen at once): <https://demo.siliconwat.org/wall.html>

## Rebuild

```sh
python3 -m http.server 8334 --bind 127.0.0.1 &   # measure.py reads the boards over HTTP; localhost only
python3 build-boards.py            # board.css, from the brand layer
python3 build-landing.py           # the landing boards (L*.html) + landing.css + canvas.json
python3 measure.py                 # each board's real height → heights.json
python3 build-landing.py           # again, so canvas.json carries the measured heights
python3 build-index.py && python3 build-wall.py   # the front door and the wall, generated from canvas.json
python3 build-og.py && python3 build-icons.py     # the link-preview card, the icons, the manifest
node scripts/check-brand.mjs       # the vendored brand layer still matches brand.lock
```

⛔ Never hand-edit a generated file (`*.html`, `board.css`, `landing.css`, `canvas.json`, `heights.json`, the icons, `og.png`). Edit `build-boards.py`, `build-landing.py`, `board.base.css`, `landing.base.css` or `brand.py` (this surface's own colors and the placeholder icon live there, in one block).

## What the drawings never show

A robed figure of any kind · a B-Monk in a robe, a cloth over one shoulder, or saffron, orange, ochre, maroon or white (it is a stone-gray clay jar, an earthen lamp with its light inside, in its own indigo work apron) · a B-Monk seated in meditation, on a dais or before an altar, or haloed · a Buddha image · a sealed glass box (the sala is open-sided, under deep eaves, with shade trees) · a village wat beside a rest area, or a shrine in one · a hub or a center among the many places · a real place or map · a real person. The village wat is drawn in its own materials, never in glass.

## What the build refuses

*Sign in*, the regulated words, a countdown, a streak or a ranking, an AI model or vendor named as an author, and the heart, in the rendered text of every board and in every scene's label; the B-Emblem's path anywhere (it is HeartBank's mark; this is a Silicon Wat surface); in Khmer, the word for a bank. The landing's generator refuses more on top (its `BARRED` list: words that name what anyone lacks, a count of future wats, *drawn after Angkor*, and others), plus any patterns in `barred.local.txt`, a gitignored file kept on the build machine. Without it the build says so and checks only the public list.

The icon is a placeholder until Silicon Wat's own mark is settled. The Khmer is our own draft until a native reader approves it, and every Khmer board says so. Where a drawing and the memory disagree, memory is canonical. The spec these follow is private. This repo is public.
