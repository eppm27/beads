"""
Library edition NFC beads - made for a shared makerspace printer (one colour, Cura).
Soft and rounded: no points, spikes or thin bits that could poke anyone.

Every bead prints in ONE colour and is finished with paint pens:
  * fine lines (eyes, mouths, seeds, sprinkles) are ENGRAVED 0.6 mm deep, so paint
    sits inside them - colour in, wipe the surface, done.
  * blobs (blush, frosting, leaves, belly) are RAISED 0.8 mm with rounded tops.
Unpainted, the engraving and relief still read clearly.

Safety / comfort:
  * every outline corner is rounded to at least --min-r (1.0 mm); anything thinner than
    2 mm sticking out is removed, and small notches are smoothed;
  * top and bottom edges are rounded over (--round, 1.2 mm radius) instead of square;
  * raised blobs have rounded tops.

Two ways to fit the NFC tag:
  glue   - no pause. A round recess on the BACK of the bead. Glue the tag in after
           printing and cover it with a drop of UV resin, clear nail polish or a sticker.
           Tap the back of the bead with the phone.
  pause  - tag sealed inside. In Cura: Extensions > Post Processing > Modify G-Code >
           Add a script > Pause at height (ask the facilitator first).

Usage:
    python library_beads.py                     # all designs, both styles, 12 + 10 mm tags
    python library_beads.py --only ghost --styles glue --tag-d 12
    python library_beads.py --gallery lib.json  # preview data for the gallery page
"""
import argparse
import json
import math
import os

import numpy as np
from manifold3d import CrossSection, Error, JoinType, Manifold, Mesh64, triangulate

from capy_bead import arc, ellipse
from nfc_bead import cord_channel
from nfc_charm import SEG, circle, extrude, rect, snap, write_stl
from signature_beads import DESIGNS, design, inscribed_r, sleepy_eyes, svg_paths


def stroke_path(points, w):
    """A line of width w through the points, with round joints and ends."""
    cs = CrossSection()
    for a, b in zip(points, points[1:]):
        cs += CrossSection.batch_hull([circle(w / 2, *a), circle(w / 2, *b)])
    return cs


def bezier(p0, p1, p2, n=16):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def soften(cs, min_r, notch=0.5):
    """Round every convex corner to >= min_r (drops anything thinner than 2*min_r) and smooth notches."""
    r = JoinType.Round
    return cs.offset(-min_r, r, quality=SEG).offset(min_r, r, quality=SEG).offset(notch, r, quality=SEG).offset(-notch, r, quality=SEG)


# ------------------------------------------------------------------ designs (12 mm tag at the origin)

@design("berry", "Strawberry", ("#e5484d", "#ffe6a3", "#4caf50"),
        "Sweet as. Contact card, shop, or bake-sale menu.")
def berry(w):
    body = CrossSection.batch_hull([circle(6.4, -4.6, 2.0), circle(6.4, 4.6, 2.0), circle(3.0, 0, -9.4)])
    leaves = (circle(1.9, 0, 7.7) + circle(1.8, -2.8, 7.1) + circle(1.8, 2.8, 7.1)
              + circle(1.6, -5.0, 6.1) + circle(1.6, 5.0, 6.1) + circle(1.15, 0, 10.0))
    outline = body + leaves
    inside = body.offset(-1.6, JoinType.Round, quality=SEG)
    keep_out = leaves.offset(0.8, JoinType.Round, quality=SEG)
    seeds = CrossSection()
    for row, y in enumerate((2.6, -0.6, -3.8, -6.8, -9.4)):
        for i in range(-4, 5):
            x = i * 3.1 + (1.55 if row % 2 else 0)
            s = ellipse(0.62, 0.92, x, y, -12 if x > 0 else 12)
            if (s - inside).area() < 1e-6 and (s ^ keep_out).area() < 1e-6:
                seeds += s
    return outline, seeds, leaves


@design("donut", "Sprinkle donut", ("#e0a96d", "#5b3a29", "#f9a8c9"),
        "A sweet little treat. Bakery, café or your happy-place link.")
def donut(w):
    outline = circle(10.2)
    pts = []
    for i in range(240):
        a = 2 * math.pi * i / 240
        r = 8.0 + 0.55 * math.sin(7 * a)
        pts.append((r * math.cos(a), r * math.sin(a)))
    frosting = CrossSection([pts]) - circle(3.9)
    sprinkles = circle(2.4)  # the hole, as a dimple (the tag sits right under it)
    for r, a, t in ((5.5, 20, 30), (6.7, 68, -40), (5.3, 115, 80), (6.8, 160, 10), (5.6, 205, -60),
                    (6.7, 250, 45), (5.4, 295, -15), (6.6, 338, 70)):
        x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        dx, dy = 0.85 * math.cos(math.radians(t)), 0.85 * math.sin(math.radians(t))
        sprinkles += stroke_path([(x - dx, y - dy), (x + dx, y + dy)], w)
    return outline, sprinkles, frosting


@design("bao", "Sleepy bao", ("#fbf7f0", "#3b2f2a", "#f4a7b9"),
        "Soft, squishy, a little bit sleepy. Food page or just your socials.")
def bao(w):
    dome = ellipse(10.4, 9.0, 0, -1.4) ^ rect(-20, -8.4, 20, 20)
    knot = circle(2.0, 0, 7.6)
    outline = dome + knot
    pleats = CrossSection()
    for s in (-1, 1):
        pleats += stroke_path(bezier((s * 2.5, 4.7), (s * 3.3, 3.9), (s * 3.9, 2.7)), w)
    pleats += stroke_path([(0, 5.0), (0, 3.0)], w)
    face = sleepy_eyes(3.3, -1.4, 1.05, w) + arc(0, -3.4, 0.75, 200, 340, w)
    blush = ellipse(1.3, 0.8, -5.7, -3.2) + ellipse(1.3, 0.8, 5.7, -3.2)
    return outline, pleats + face, blush


@design("ghost", "Shy ghost", ("#ffffff", "#30323d", "#f4a7b9"),
        "A friendly little boo. Spooky-season playlist or your art account.")
def ghost(w):
    outline = (circle(8.8, 0, 1.0) + rect(-8.8, -8.2, 8.8, 1.0)
               + sum((circle(2.2, x, -8.2) for x in (-6.6, -2.2, 2.2, 6.6)), CrossSection()))
    face = circle(0.95, -3.0, 1.8) + circle(0.95, 3.0, 1.8) + arc(0, -0.2, 0.8, 200, 340, w)
    blush = ellipse(1.3, 0.8, -5.2, -0.6) + ellipse(1.3, 0.8, 5.2, -0.6)
    return outline, face, blush


@design("penguin", "Round penguin", ("#37465a", "#2a2f38", "#ffffff"),
        "Cool and cosy. Travel page, winter playlist or a cold-hands warm-heart link.")
def penguin(w):
    outline = (ellipse(9.0, 10.8, 0, -0.8) + ellipse(2.3, 4.4, -8.6, -2.0, 18) + ellipse(2.3, 4.4, 8.6, -2.0, -18)
               + ellipse(2.6, 1.5, -3.4, -11.2) + ellipse(2.6, 1.5, 3.4, -11.2))
    mask = ellipse(6.4, 7.4, 0, -3.0) + circle(3.6, -2.5, 3.3) + circle(3.6, 2.5, 3.3)
    face = sleepy_eyes(2.5, 3.6, 1.0, w) + ellipse(1.15, 0.8, 0, 0.8)
    return outline, face, mask


# ------------------------------------------------------------------ extra KISS designs for the tiny (6 mm) set
# Drawn so a circle of radius ~8 fits round the origin (where the tag sits); the builder scales to fit.
# Each one is a readable silhouette plus at most one kind of detail.

def _hull(*cs):
    return CrossSection.batch_hull(list(cs))


def _polar(r, deg):
    return r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))


@design("clover", "Four-leaf clover", ("#3f8f3f", "#2f6b2f", "#8fd16a"),
        "Lucky find. Link to your portfolio, a good-luck playlist or your shop.")
def clover(w):
    # no stem; four big heart-shaped leaves on the diagonals, each one raised so it stands out
    leaves = circle(4.0)
    for a in (45, 135, 225, 315):
        base = circle(1.7, *_polar(3.4, a))  # two rounded halves meeting at a notch, tapering to the middle
        leaves += (_hull(circle(3.5, *_polar(9.0, a - 18)), base) + _hull(circle(3.5, *_polar(9.0, a + 18)), base)
                   + circle(3.0, *_polar(5.8, a - 24)) + circle(3.0, *_polar(5.8, a + 24)))  # plump, so the gaps are clean Vs
    valleys = CrossSection.square((40, 1.8)).translate((-20, -0.9)) + CrossSection.square((1.8, 40)).translate((-0.9, -20))
    raised = leaves.offset(-0.9, JoinType.Round, quality=SEG) - valleys
    return leaves, CrossSection(), raised


@design("daisy", "Daisy", ("#ffffff", "#e0a100", "#ffd23f"),
        "Fresh and sunny. Garden page, photo diary or a happy link.")
def daisy(w):
    petals = sum((ellipse(2.5, 3.9, *_polar(8.0, a), a - 90) for a in range(90, 450, 45)), CrossSection())  # 8 long petals
    return petals + circle(7.6), CrossSection(), circle(3.6)


@design("egg", "Fried egg", ("#ffffff", "#e08a00", "#ffc83d"),
        "Sunny side up. Brunch spot, recipe blog or a morning playlist.")
def egg(w):
    return ellipse(10.6, 8.2, 0, 0, -12), CrossSection(), circle(3.9, 1.4, 0.8)  # smooth oval white, yolk a little off-centre


@design("rice", "Onigiri", ("#ffffff", "#1f2a24", "#1f2a24"),
        "Rice ball. Food account, bento blog or a snack-run link.")
def rice(w):
    tri = _hull(circle(5.4, 0, 6.6), circle(5.6, -7.0, -5.2), circle(5.6, 7.0, -5.2))
    nori = CrossSection.square((7.6, 7.0)).translate((-3.8, -11.4))
    return tri, _pair(1.05, 3.0, 0.2), nori


@design("shroom", "Mushroom", ("#e5484d", "#ffffff", "#ffffff"),
        "Cottagecore. Forest walks, plant shop or your craft account.")
def shroom(w):
    # the tag sits in the middle of the cap; the stem hangs below it
    cap = ellipse(11.8, 13.6, 0, -5.0) ^ CrossSection.square((30, 20)).translate((-15, -5.0))
    stem = _hull(circle(3.4, -3.2, -9.1), circle(3.4, 3.2, -9.1), CrossSection.square((13.0, 1.0)).translate((-6.5, -6.0)))
    spots = circle(1.8, -6.0, 1.1) + circle(2.0, 0, 4.5) + circle(1.8, 6.0, 1.1)
    stem_paint = stem ^ CrossSection.square((30, 20)).translate((-15, -25.7))  # raised white stem, just clear of the cap
    return cap + stem, CrossSection(), spots + stem_paint


@design("cat", "Black cat", ("#2b2b30", "#ffd84d", "#ffd84d"),
        "Lucky black cat. Art account, pet page or a spooky playlist.")
def cat(w):
    head = _hull(ellipse(10.8, 8.4, 0, -0.6), circle(2.2, -6.8, 10.0), circle(2.2, 6.8, 10.0))  # one smooth shape...
    head = head - circle(5.6, 0, 15.0)  # ...with a soft round dip between the ears
    eyes = ellipse(1.25, 1.65, -3.8, 0.8) + ellipse(1.25, 1.65, 3.8, 0.8)
    return head, eyes, CrossSection()


@design("heart", "Locked heart", ("#ff8fab", "#7a1f3d", "#ffffff"),
        "Heart-shaped padlock: tap to unlock. Contact card for someone you like, or your main link.")
def heart(w):
    body = _hull(circle(7.2, -4.6, 2.2), circle(2.8, 0, -11.2)) + _hull(circle(7.2, 4.6, 2.2), circle(2.8, 0, -11.2))
    keyhole = circle(1.7, 0, 1.4) + _hull(circle(0.8, 0, 1.0), circle(1.1, 0, -3.6))
    return body, keyhole, CrossSection()


@design("paw", "Paw", ("#f5e6d3", "#a0522d", "#f7a1b5"),
        "Toe beans. Pet account, adoption link or a vet-clinic card.")
def paw(w):
    pad = _hull(circle(7.2, 0, 0.2), circle(4.6, -5.2, -3.2), circle(4.6, 5.2, -3.2))  # the big pad holds the tag
    toes = [(*_polar(8.8, a), r) for a, r in ((160, 2.6), (118, 2.8), (62, 2.8), (20, 2.6))]
    outline = pad + sum((circle(r, x, y) for x, y, r in toes), CrossSection())  # four toes peeking over the pad
    beans = pad.offset(-1.4, JoinType.Round, quality=SEG) + sum((circle(r - 0.8, x, y) for x, y, r in toes), CrossSection())
    return outline, CrossSection(), beans - pad.offset(-0.2, JoinType.Round, quality=SEG) + pad.offset(-1.4, JoinType.Round, quality=SEG)


@design("avocado", "Avocado", ("#7cb342", "#3b2a20", "#8d5a3b"),
        "Good fats only. Brunch spot, health blog or a smoothie menu.")
def avocado(w):
    body = _hull(circle(9.2, 0, -1.6), circle(6.4, 0, 6.0))
    return body, _pair(1.0, 2.6, 4.4), circle(3.9, 0, -2.6)


EXTRA_TINY = ["clover", "daisy", "egg", "rice", "shroom", "cat", "heart", "paw", "avocado"]


# ------------------------------------------------------------------ tiny faces
# At ~half-coin size: same outlines (12 mm-tag drawing coordinates), only the details that make the shape readable.
def _outline(key):
    return DESIGNS[key]["fn"](1.0)[0]


def _eyes(rx, ry, dx, y):
    return ellipse(rx, ry, -dx, y) + ellipse(rx, ry, dx, y)


def _smile(x, y, r, w):
    return arc(x, y, r, 218, 322, w)


def _pair(r, dx, y):
    return circle(r, -dx, y) + circle(r, dx, y)


def _tiny_berry(w):
    """Leafy cap across the whole top (rounded leaf tips hanging down) + seeds in the classic 3-over-2 pattern."""
    outline = _outline("berry")
    cap = outline ^ CrossSection.square((30, 20)).translate((-15, 4.6))
    cap += sum((circle(1.9, x, 4.4 - 0.25 * abs(x)) for x in (-6.0, -3.0, 0.0, 3.0, 6.0)), CrossSection())
    seeds = sum((ellipse(0.95, 1.25, x, y) for x, y in ((-4.4, -0.6), (0, -0.6), (4.4, -0.6), (-2.2, -5.0), (2.2, -5.0))),
                CrossSection())
    return outline, seeds, cap


TINY = {
    "capybara": lambda w: (_outline("capybara"), _pair(1.45, 4.1, 2.6) + _pair(1.05, 2.0, -5.6),
                           circle(2.7, 0, 10.6)),
    "cloud": lambda w: (_outline("cloud"), _pair(1.45, 3.6, 0.6),
                        ellipse(1.9, 1.15, -6.4, -2.4) + ellipse(1.9, 1.15, 6.4, -2.4)),
    "bao": lambda w: (_outline("bao"), _pair(1.4, 3.4, -1.6) + stroke_path([(0, 5.0), (0, 3.2)], w),
                      ellipse(1.8, 1.1, -6.0, -4.0) + ellipse(1.8, 1.1, 6.0, -4.0)),
    # KISS for the 6 mm set: the shape does the work, plus one or two signature details, no faces.
    "berry": lambda w: _tiny_berry(w),
    "donut": lambda w: (_outline("donut"), circle(2.6), DESIGNS["donut"]["fn"](1.0)[2]),  # icing + hole
    "frog": lambda w: (_outline("frog"), _pair(1.2, 5.6, 6.0), CrossSection()),  # just the two eyes in the bumps
    "ghost": lambda w: (_outline("ghost"), _eyes(0.95, 1.3, 3.0, 1.0), CrossSection()),  # just two eyes
    "penguin": lambda w: (_outline("penguin"), _pair(1.0, 2.6, 4.6), ellipse(5.0, 5.9, 0, -3.6)),  # two eye dots + low oval tummy
}
TINY.update({k: DESIGNS[k]["fn"] for k in EXTRA_TINY})

LIBRARY = ["capybara", "frog", "cloud", "berry", "donut", "bao", "ghost", "penguin"]
# At tiny size only the shapes you can tell at a glance: the silhouette alone says what it is.
TINY_KEEP = ["clover", "berry", "donut", "frog", "ghost", "penguin", "daisy", "egg", "rice", "shroom", "cat", "paw",
             "avocado", "heart"]
TINY_TITLE = {"donut": "Iced donut", "ghost": "Little ghost"}
TINY_IDEA = {"frog": "Hop over to my profile. Two eyes on top and it's a frog."}
TINY_PAINT = {"penguin": ("#37465a", "#ffffff", "#ffffff")}  # eyes and tummy share one white paint pen
PAINT = {  # suggested filament, line paint, blob paint
    "capybara": ("#c08a5b", "#2e211a", "#f5a524"),
    "frog": ("#8cc66d", "#22311d", "#f4a7b9"),
    "cloud": ("#ffffff", "#3a3f55", "#f4a7b9"),
    "berry": ("#e5484d", "#ffe6a3", "#4caf50"),
    "donut": ("#e0a96d", "#5b3a29", "#f9a8c9"),
    "bao": ("#fbf7f0", "#3b2f2a", "#f4a7b9"),
    "ghost": ("#ffffff", "#30323d", "#f4a7b9"),
    "penguin": ("#37465a", "#2a2f38", "#ffffff"),
}


# ------------------------------------------------------------------ builder
def rounded_extrude(cs, H, R, z=0.0, bottom=True):
    """Loft nested outlines around a quarter circle, independently of slicer layers."""
    if R <= 0:
        return extrude(cs, H, z)
    if R * (2 if bottom else 1) > H:
        raise ValueError("Edge radius exceeds available height")

    vertices, faces = [], []

    def ring(paths, height):
        ids = []
        for path in paths:
            ids.append(np.arange(len(vertices), len(vertices) + len(path)))
            vertices.extend((x, y, height) for x, y in path)
        return ids

    def surface(paths, ids, flip):
        if paths:
            triangles = np.concatenate(ids)[triangulate(paths)]
            faces.extend(triangles[:, ::-1] if flip else triangles)

    outline = cs.simplify(0.002).to_polygons()
    low_z, high_z = z + (R if bottom else 0), z + H - R
    lower = ring(outline, low_z)
    upper = lower if abs(high_z - low_z) < 1e-8 else ring(outline, high_z)
    if upper is not lower:
        for a, b in zip(lower, upper):
            for j in range(len(a)):
                faces.extend([(a[j-1], a[j], b[j]), (a[j-1], b[j], b[j-1])])

    # A narrow relief may split near its crown. Triangulate each annulus
    # using reversed inner boundaries so separate islands close cleanly.
    if not bottom:
        surface(outline, lower, True)
    prev = outline
    steps = 10
    for i in range(1, steps + 1):
        angle = i * math.pi / (2 * steps)
        # Relief details are softened at 0.5 mm. Limit the horizontal
        # radius so even narrow details retain their full height.
        radius = R if bottom else min(R, 0.45)
        inset = radius * (1 - math.cos(angle))
        inner = cs.offset(-inset, JoinType.Round, quality=SEG).simplify(0.002).to_polygons()
        if not inner:
            break
        height = R * math.sin(angle)
        paths = prev + [p[::-1] for p in inner]
        new_upper = ring(inner, high_z + height)
        surface(paths, upper + [idx[::-1] for idx in new_upper], False)
        upper = new_upper
        if bottom:
            new_lower = ring(inner, low_z - height)
            surface(paths, lower + [idx[::-1] for idx in new_lower], True)
            lower = new_lower
        prev = inner
    surface(prev, upper, False)
    if bottom:
        surface(prev, lower, True)
    model = Manifold(Mesh64(np.array(vertices), np.array(faces, dtype=np.uint64)))
    if model.status() != Error.NoError:
        raise ValueError(model.status())
    return model


def build(key, style, p):
    L = p.layer
    pocket_r = p.tag_d / 2 + p.clear
    need = pocket_r + p.wall
    fn = TINY[key] if p.tiny else DESIGNS[key]["fn"]
    k = need / inscribed_r(fn(1.0)[0])
    for _ in range(3):  # softening can nibble the outline, so re-check the tag still fits
        outline, lines, blobs = (cs.scale((k, k)) for cs in fn(p.stroke / k))
        outline = soften(outline, p.min_r)
        r_in = inscribed_r(outline)
        if r_in >= need - 0.02:
            break
        k *= need / r_in
    margin = outline.offset(-(p.round + 0.3), JoinType.Round, quality=SEG)  # stay on the flat top
    lines, blobs = lines ^ margin, soften(blobs ^ margin, 0.5, 0.3)

    pocket_h = snap(p.tag_t + 0.15, L)
    eng, raise_ = snap(p.engrave, L), snap(p.raised, L)
    if style == "pause":
        bottom = snap(p.bottom, L)
        chan_top = bottom + p.cord_d * 1.35 / 2 + p.cord_d / 2
        pocket_z = snap(chan_top + p.mid, L)
        H = pocket_z + pocket_h + snap(eng + p.min_over_tag, L)  # engraving never reaches the tag
    else:
        pocket_z = 0.0
        bottom = pocket_h + snap(p.mid + 0.4, L)
        chan_top = bottom + p.cord_d * 1.35 / 2 + p.cord_d / 2
        H = snap(chan_top + eng + 0.8, L)

    body = rounded_extrude(outline, H, p.round)
    body -= cord_channel(p.cord_d, 80, bottom + p.cord_d / 2)
    if style == "pause":
        body -= extrude(circle(pocket_r), pocket_h, pocket_z)
    else:
        body -= extrude(circle(pocket_r), pocket_h + 0.01, -0.01)
    if not blobs.is_empty():
        body += rounded_extrude(blobs, raise_, raise_, z=H, bottom=False)
    body -= extrude(lines, eng + raise_ + 1, H - eng)

    x0, y0, _, x1, y1, _ = body.bounding_box()
    # Match the model resolution so coarse offsets do not flag curved edges.
    thin = lambda cs: (cs - cs.offset(-0.4, JoinType.Round, quality=SEG).offset(0.4, JoinType.Round, quality=SEG)).area()
    narrow_gap = lambda cs: (cs.offset(0.4, JoinType.Round, quality=SEG).offset(-0.4, JoinType.Round, quality=SEG) - cs).area()
    sharp = (outline - outline.offset(-p.min_r + 0.05, JoinType.Round, quality=SEG).offset(p.min_r - 0.05, JoinType.Round, quality=SEG)).area()
    info = dict(size=(round(x1 - x0, 1), round(y1 - y0, 1)), H=round(body.bounding_box()[5], 1), face=H,
                pause=round(pocket_z + pocket_h, 2), thin=thin(lines), gaps=narrow_gap(lines), sharp=sharp,
                fits=inscribed_r(outline) >= need - 0.05)
    return body, info, (outline, lines, blobs)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="+", default=None, choices=list(DESIGNS))
    ap.add_argument("--styles", nargs="+", default=["glue", "pause"], choices=["glue", "pause"])
    ap.add_argument("--tag-d", type=float, nargs="+", default=[12, 10])
    ap.add_argument("--tag-t", type=float, default=0.5)
    ap.add_argument("--cord-d", type=float, default=2.8)
    ap.add_argument("--layer", type=float, default=0.2)
    ap.add_argument("--clear", type=float, default=0.25)
    ap.add_argument("--wall", type=float, default=1.8)
    ap.add_argument("--bottom", type=float, default=1.2)
    ap.add_argument("--mid", type=float, default=0.8)
    ap.add_argument("--min-over-tag", type=float, default=0.4, help="plastic left over the tag under engraved lines")
    ap.add_argument("--round", type=float, default=1.2, help="radius of the rounded top/bottom edges")
    ap.add_argument("--min-r", type=float, default=1.0, help="smallest corner radius on the outline")
    ap.add_argument("--stroke", type=float, default=1.0, help="engraved line width")
    ap.add_argument("--engrave", type=float, default=0.6)
    ap.add_argument("--raised", type=float, default=0.8)
    ap.add_argument("--tiny", action="store_true", help="simplified dot-eye faces for very small beads")
    ap.add_argument("--out", default="stl_library")
    ap.add_argument("--gallery")
    p = ap.parse_args()

    gallery, tags = [], list(p.tag_d)
    for key in p.only or (TINY_KEEP if p.tiny else LIBRARY):
        meta = DESIGNS[key]
        entry = dict(key=key, title=(TINY_TITLE if p.tiny else {}).get(key, meta["title"]), idea=(TINY_IDEA if p.tiny else {}).get(key, meta["idea"]), colors=(TINY_PAINT if p.tiny else {}).get(key) or PAINT.get(key, meta["colors"]), sizes={})
        for tag_d in tags:
            p.tag_d = tag_d
            for style in p.styles:
                m, i, (outline, lines, blobs) = build(key, style, p)
                d = os.path.join(p.out, style)
                os.makedirs(d, exist_ok=True)
                name = f"lib_{key}_{style}_{tag_d:g}mm.stl"
                write_stl(m, os.path.join(d, name))
                flag = "  <-- check" if i["thin"] > 1.0 or i["gaps"] > 1.0 or i["sharp"] > 0.05 or not i["fits"] else ""
                extra = f"pause at Z {i['pause']:.1f}" if style == "pause" else "glue tag into back"
                print(f"{name:28s} {i['size'][0]:5.1f} x {i['size'][1]:5.1f} x {i['H']:.1f} mm  {extra:19s} "
                      f"thin {i['thin']:.2f} gaps {i['gaps']:.2f} sharp {i['sharp']:.3f} fits {i['fits']}{flag}")
                entry["sizes"].setdefault(f"{tag_d:g}", {})[style] = dict(w=i["size"][0], h=i["size"][1], t=i["H"],
                                                                          file=f"{style}/{name}", pause=i["pause"])
                if "svg" not in entry:  # preview from the first size/style built
                    entry["svg"] = dict(body=svg_paths(outline), lines=svg_paths(lines), blobs=svg_paths(blobs))
        gallery.append(entry)
    if p.gallery:
        with open(p.gallery, "w", encoding="utf-8") as f:
            json.dump(gallery, f)


if __name__ == "__main__":
    main()
