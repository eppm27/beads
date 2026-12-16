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
  glue   - no pause. With --lid, print a flat-backed body and matching lid.
           Put the tag in the recess and bond only the rim to the lid.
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

from capy_bead import arc, capy_2d, ellipse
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
    for row, y in enumerate((1.75, -1.65, -5.05, -8.45)):
        for i in range(-4, 5):
            x = i * 3.1 + (1.55 if row % 2 else 0)
            s = ellipse(0.75, 1.04, x, y, -12 if x > 0 else 12)
            if (s - inside).area() < 1e-6 and (s ^ keep_out).area() < 1e-6:
                seeds += s
    crown = ellipse(1.55, 2.8, 0, 6.6)
    for side in (-1, 1):
        crown += ellipse(1.45, 3.85, side*3.24, 5.95, side*64)
    return outline, seeds, crown


@design("donut", "Sprinkle donut", ("#e0a96d", "#5b3a29", "#f9a8c9"),
        "A sweet little treat. Bakery, café or your happy-place link.")
def donut(w):
    outline = circle(10.2)
    pts = []
    for i in range(240):
        a = 2 * math.pi * i / 240
        r = 8.0 + 0.82 * math.sin(7 * a)
        pts.append((r * math.cos(a), r * math.sin(a)))
    frosting = CrossSection([pts]) - circle(3.55)
    sprinkles = circle(2.4)  # the hole, as a dimple (the tag sits right under it)
    for r, a, t in ((5.5, 20, 30), (6.7, 68, -40), (5.3, 115, 80), (6.8, 160, 10), (5.6, 205, -60),
                    (6.7, 250, 45), (5.4, 295, -15), (6.6, 338, 70)):
        x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        dx, dy = 0.85 * math.cos(math.radians(t)), 0.85 * math.sin(math.radians(t))
        sprinkles += stroke_path([(x - dx, y - dy), (x + dx, y + dy)], w)
    return outline, sprinkles, frosting


def library_cloud(w):
    _, face, blush = DESIGNS["cloud"]["fn"](w)
    outline = circle(7.1, -.9, 3.3) + ellipse(8.8, 6.3, 0, -2.2)
    for side in (-1, 1):
        outline += circle(5.7, side * 7.5, -1.25)
    return outline + circle(8.9), face, blush


def library_capybara(w):
    _, face, _ = capy_2d(1, w)
    head = _hull(ellipse(10.1, 6.8, 0, -3.4), ellipse(8.7, 7.4, 0, 1.4))
    ears = _pair(2.05, 6.45, 7.8)
    fruit = circle(3.55, 0, 10.35)
    # Keep the citrus round and bring the muzzle up onto the flat face.
    return head + ears + fruit, (face ^ rect(-15, -15, 15, 8)).translate((0, .8)), circle(2.55, 0, 10.35)


LIBRARY_SHAPES = {"cloud": library_cloud, "capybara": library_capybara}


@design("bao", "Sleepy bao", ("#fbf7f0", "#3b2f2a", "#f4a7b9"),
        "Soft, squishy, a little bit sleepy. Food page or just your socials.")
def bao(w):
    dome = ellipse(10.4, 9.0, 0, -1.4) ^ rect(-20, -8.4, 20, 20)
    knot = ellipse(2.35, 1.75, 0, 7.55)
    outline = dome + knot
    pleats = CrossSection()
    for s in (-1, 1):
        pleats += stroke_path(bezier((s * 1.95, 5.25), (s * 3.65, 4.45), (s * 4.45, 2.2)), w)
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
    petals = sum((ellipse(2.88, 4.4, *_polar(8.2, a), a - 90) for a in range(90, 450, 45)), CrossSection())  # 8 long petals
    return petals + circle(8.05), CrossSection(), circle(4.4)


@design("egg", "Fried egg", ("#ffffff", "#e08a00", "#ffc83d"),
        "Sunny side up. Brunch spot, recipe blog or a morning playlist.")
def egg(w):
    # Uneven, gently spreading edge of a pan-fried white.
    edge = []
    for a in np.linspace(0, math.tau, 256, endpoint=False):
        r = 1 + .084*math.sin(3*a+.3) + .06*math.cos(5*a-.4) + .035*math.sin(7*a)
        edge.append((10.8*r*math.cos(a), 9.4*r*math.sin(a)))
    return CrossSection([edge]), CrossSection(), circle(4.7, 1.32, .45)


@design("rice", "Onigiri", ("#ffffff", "#1f2a24", "#1f2a24"),
        "Rice ball. Food account, bento blog or a snack-run link.")
def rice(w):
    tri = _hull(circle(5.4, 0, 6.6), circle(5.6, -7.0, -5.2), circle(5.6, 7.0, -5.2))
    nori = CrossSection.square((8.4, 8.2)).translate((-4.2, -11.4))
    return tri, _pair(1.05, 3.0, 0.2), nori


@design("shroom", "Mushroom", ("#e5484d", "#ffffff", "#ffffff"),
        "Cottagecore. Forest walks, plant shop or your craft account.")
def shroom(w):
    cap = ellipse(12.3, 12.2, 0, -3.5) ^ rect(-15, -4.4, 15, 15)
    stem = _hull(ellipse(5.8, 3.7, 0, -10.2), circle(4.6, 0, -4.5))
    spots = _pair(1.9, 6.6, -.3) + circle(2.55, 0, 4.3)
    return cap + stem + circle(7.8), CrossSection(), spots + (stem ^ rect(-15, -20, 15, -4.9))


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
    tip = circle(3.2, 0, -10.3)
    body = _hull(circle(6.65, -5.7, 3.8), tip) + _hull(circle(6.65, 5.7, 3.8), tip)
    keyhole = circle(2.1, 0, 1.5) + _hull(circle(.82, 0, 1), circle(1.25, 0, -3.1))
    return body, keyhole, CrossSection()


@design("paw", "Paw", ("#f5e6d3", "#a0522d", "#f7a1b5"),
        "Toe beans. Pet account, adoption link or a vet-clinic card.")
def paw(w):
    # Four splayed ovals surround a smaller, double-lobed palm.
    palm = _hull(circle(4.5, 0, -1), circle(3.6, -3.3, -4.4), circle(3.6, 3.3, -4.4))
    outline = palm + circle(7.4)
    beans = CrossSection()
    for side in (-1, 1):
        for x, y, tilt in [(3.35, 8.5, -10), (8.7, 3.3, -28)]:
            outline += ellipse(3.45, 4.45, side*x, y, side*tilt)
            beans += ellipse(1.95, 2.75, side*x, y, side*tilt)
        beans += _hull(circle(3.2, 0, -0.3), circle(2.85, side*2.9, -3.9))
    beans += ellipse(2.5, 2.1, 0, -4.05)
    return outline, CrossSection(), beans


@design("avocado", "Avocado", ("#488844", "#724125", "#d8ec82"),
        "Good fats only. Brunch spot, health blog or a smoothie menu.")
def avocado(w):
    body = _hull(circle(9.2, 0, -2.2), circle(6.1, 0, 6.1))
    flesh = body.offset(-1.95, JoinType.Round, quality=SEG)
    return body, _pair(1.05, 2.55, 4.1) + circle(4.1, 0, -3.0), flesh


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


def tiny_frog(w):
    eyes = arc(-5.6, 5.55, 1.35, 25, 155, w) + arc(5.6, 5.55, 1.35, 25, 155, w)
    face = eyes + _pair(.76, 1.45, 1.45) + _smile(0, -1, 2.6, w)
    return _outline("frog"), face, _eyes(1.52, 1, 6.1, -1.45)


def tiny_ghost(w):
    # A little floating skirt, with one hand raised higher than the other.
    body = _outline("ghost") + ellipse(2.05, 3.5, -8.5, -.3, 42)
    body += ellipse(1.9, 3.0, 8.45, -2.7, 35)
    face = sleepy_eyes(3.25, 2.8, 1.45, w) + _smile(0, .15, 1.28, w)
    return body, face, _eyes(1.52, 1.04, 5.4, -.95)


def happy_donut(w, tiny=False):
    # Offset the dimple to leave a continuous band of icing for the smile.
    edge = []
    for a in np.linspace(0, math.tau, 256, endpoint=False):
        r = 8.25 + .58 * math.sin(8*a)
        edge.append((r*math.cos(a), r*math.sin(a)))
    icing = CrossSection([edge]) - circle(3.0, 0, 1.3)
    details = circle(2.05, 0, 1.3) + _pair(1.07, 3.85, -2.65)
    details += _smile(0, -3.96, 1.55, w)
    angles = (22, 90, 158) if tiny else (14, 52, 90, 128, 166)
    for i, a in enumerate(angles):
        x, y = _polar(5.99, a)
        dx, dy = _polar(.59, 35 if i % 2 else -38)
        details += stroke_path([(x-dx, y-dy), (x+dx, y+dy)], w)
    return circle(10.2), details, icing


def happy_clover(w):
    body, _, leaves = clover(w)
    # Join the four leaves only at the centre, keeping the outer notches.
    relief = leaves + circle(5.65)
    face = _pair(1.02, 3.15, 1.25) + _smile(0, -.35, 1.55, w)
    return body, face + _eyes(1.34, .83, 5.16, -1.88), relief


def baby_penguin(w):
    # A squat chick with a raised white bib and a flipper lifted in greeting.
    body = ellipse(9.52, 10.2, 0, -.3)
    body += ellipse(2.12, 4.12, -9.04, -2.3, -32)
    body += ellipse(2.16, 4.36, 9.28, .38, -40)
    body += _eyes(2.65, 1.67, 3.85, -9.64)
    bib = ellipse(6.72, 6.19, 0, -2.62) + _pair(4.08, 2.64, 3.27)
    beak = _hull(circle(.63, 0, .18), _pair(.68, .83, .89))
    eyes = _eyes(1.01, 1.27, 3.07, 3.58)
    cheeks = _eyes(1.27, .88, 4.18, -1.56)
    return body, eyes + beak + cheeks, bib


def tiny_cat(w):
    outline, eyes, _ = cat(w)
    mouth = _smile(-1.18, -1.1, 1.5, w) + _smile(1.18, -1.1, 1.5, w)
    blush = _eyes(1.48, 1.06, 6.15, -1.8)
    for side in (-1, 1):
        blush += _hull(circle(1, 6.39*side, 8.46), ellipse(1.6, 1, 5.86*side, 6.6))
    return outline, eyes + mouth, blush


def tiny_heart(w):
    wink = arc(4.05, 1.05, 1.64, 22, 158, w)
    face = ellipse(1.03, 1.34, -4.05, 1.83) + wink + _smile(0, .16, 1.72, w)
    return _outline("heart"), face, _eyes(1.73, 1.09, 6.21, -1.58)


def tiny_rice(w):
    body, _, wrap = rice(w)
    face = _pair(1.08, 3.48, 1.74) + _smile(0, .42, 1.37, w)
    cheeks = _eyes(1.57, 1.08, 6.15, -.67)
    return body, face, wrap + cheeks


def tiny_avocado(w):
    body, _, flesh = avocado(w)
    face = _pair(.96, 2.92, 5.56) + _smile(0, 4.24, 1.23, w)
    # Keep the heart-shaped stone clear of the smile and skin.
    tip = circle(1.25, 0, -6.15)
    stone = _hull(circle(2.35, -1.99, -2.31), tip) + _hull(circle(2.35, 1.99, -2.31), tip)
    return body, face + stone, flesh


def tiny_berry(w):
    body = _outline("berry")
    crown = ellipse(1.52, 3.04, 0, 5.73)
    for side in (-1, 1):
        crown += ellipse(1.49, 3.9, 3.46*side, 5.62, side*62)
    face = _eyes(1.01, 1.17, 3.72, .14) + _smile(0, -.82, 1.28, w)
    seeds = _eyes(.86, 1.13, 2.64, -4.9) + ellipse(.85, 1.12, 0, -7.62)
    cheeks = _eyes(1.33, 1.04, 6.08, -2.31)
    return body, face + seeds, crown + cheeks


def tiny_daisy(w):
    body, _, _ = daisy(w)
    eyes = sum((arc(x, .74, 1.12, 24, 156, w) for x in (-2.43, 2.43)), CrossSection())
    face = eyes + _smile(0, -.55, 1.45, w)
    return body, face, circle(5.6) + _eyes(1.29, 1.14, 8.4, 0)


def tiny_egg(w):
    body, _, _ = egg(w)
    # A dozing yolk with cheeks on the surrounding white.
    face = sleepy_eyes(2.37, 1.92, 1.13, w) + ellipse(.86, .94, 0, -1.23)
    yolk = circle(4.72, .56, .45)
    cheeks = _eyes(1.19, 1.13, 7.25, -.44).translate((.56, 0))
    return body, face.translate((.56, .45)), yolk + cheeks


def tiny_paw(w):
    body, _, pads = paw(w)
    face = _eyes(.89, 1.03, 2.39, -1.81) + _smile(0, -2.74, 1.29, w)
    return body, face, pads


def tiny_mushroom(w):
    body, _, relief = shroom(w)
    stem = relief ^ rect(-20, -20, 20, -4)
    # A cream stem, three cap spots and a little wink.
    spots = _pair(1.87, 6.57, -.15) + circle(2.42, 0, 4.16)
    wink = arc(2.12, -8.59, 1.02, 24, 156, w)
    face = circle(.88, -2.05, -8.16) + wink + _smile(0, -9.53, 1.11, w)
    return body, face, stem + spots


@design("dumpling", "Dumpling", ("#ffdfad", "#633723", "#ff899b"),
        "A favourite dumpling recipe.")
def tiny_dumpling(w):
    # Rounded tips and a crimped upper seam distinguish the crescent from bao.
    body = _hull(ellipse(9.6, 8.25), _pair(3.2, 10.15, -4.95))
    body -= circle(25, 0, -32.1)
    pleats = CrossSection()
    for x, y, tilt in [(-9, 1.7, -40), (-5, 5.4, -23), (0, 6.6, 0),
                       (5, 5.4, 23), (9, 1.7, 40)]:
        body += circle(3.05, x, y)
        dx, dy = _polar(1.02, 90-tilt)
        pleats += stroke_path([(x-dx, y-dy), (x+dx, y+dy)], w)
    face = _pair(.97, 3.52, -.42) + _smile(0, -1.4, 1.27, w)
    return body, pleats + face, _eyes(1.43, 1, 6.15, -2.44)


def tiny_bao(w):
    # Three short folds leave the sleepy eyes clear at a 6 mm tag scale.
    dome = ellipse(10.45, 9.55, 0, -.83) ^ rect(-20, -8.45, 20, 20)
    body = dome + ellipse(2.5, 1.96, 0, 8.28)
    folds = stroke_path([(0, 6.15), (0, 3.62)], w)
    for side in (-1, 1):
        folds += stroke_path(bezier((3.2*side, 5.14), (4.25*side, 4.49), (4.76*side, 2.92)), w)
    face = sleepy_eyes(3.48, -.25, 1.38, w) + _smile(0, -2.48, 1.19, w)
    return body, folds + face, _eyes(1.48, 1.02, 5.85, -2.95)


TINY = {key: DESIGNS[key]["fn"] for key in EXTRA_TINY}
TINY.update({
    "dumpling": tiny_dumpling, "bao": tiny_bao,
    "berry": tiny_berry, "donut": lambda w: happy_donut(w, tiny=True), "clover": happy_clover, "frog": tiny_frog,
    "ghost": tiny_ghost, "penguin": baby_penguin, "cat": tiny_cat,
    "heart": tiny_heart, "rice": tiny_rice, "avocado": tiny_avocado,
    "egg": tiny_egg, "daisy": tiny_daisy,
    "paw": tiny_paw, "shroom": tiny_mushroom,
})

# 10 mm collection. These use the same drawing coordinates as the library
# designs, with extra space between features for the smaller print.
def slim_capybara(w):
    body, _, citrus = library_capybara(w)
    muzzle = ellipse(5.1, 3.45, 0, -4.27)
    nose = _eyes(1.01, .7, 1.95, -3.5)
    smile = _smile(-.93, -5.05, 1.17, w) + _smile(.93, -5.05, 1.17, w)
    return body, sleepy_eyes(4.25, 3.4, 1.53, w) + nose + smile, citrus + muzzle


def slim_frog(w):
    eyes = sum((arc(x, 5.6, 1.62, 22, 158, w) for x in (-5.6, 5.6)), CrossSection())
    face = eyes + _pair(.62, 1.32, 1.95) + _smile(0, .45, 3.38, w)
    return _outline("frog"), face, _eyes(1.74, 1.08, 6.5, -1.32)


def slim_cloud(w):
    body, _, _ = library_cloud(w)
    face = sleepy_eyes(3.95, 1.8, 1.55, w) + _smile(0, -.4, 1.24, w)
    return body, face, _eyes(1.86, 1.1, 7.12, -1.53)


def slim_berry(w):
    body, _, crown = berry(w)
    face = _pair(1, 3.45, .8) + _smile(0, -.03, 1.32, w)
    seeds = _eyes(.72, 1.02, 4.7, -3.52) + _eyes(.72, 1.02, 2.38, -5.84)
    seeds += ellipse(.72, 1.02, 0, -8.43)
    return body, face + seeds, crown


def slim_bao(w):
    body = ellipse(10.65, 9.28, 0, -1.05) ^ rect(-20, -8.45, 20, 20)
    body += ellipse(2.45, 1.67, 0, 7.93)
    folds = stroke_path([(0, 5.8), (0, 2.95)], w)
    for s in (-1, 1):
        folds += stroke_path(bezier((s*2.18, 5.38), (s*4.2, 4.57), (s*4.84, 2.27)), w)
    face = sleepy_eyes(3.48, -.25, 1.31, w) + _smile(0, -2.37, 1.15, w)
    return body, folds + face, _eyes(1.48, .98, 5.99, -2.73)


def slim_ghost(w):
    body = circle(8.8, 0, 1) + rect(-8.8, -7.3, 8.8, 1)
    for x in (-5.86, 0, 5.86):
        body += circle(2.94, x, -7.3)
    body += ellipse(2.05, 3.35, -8.65, -2.7, -35)
    body += ellipse(2.08, 3.6, 8.85, -.81, -38)
    face = _eyes(.92, 1.25, 3.08, 1.98) + _smile(0, .1, 1.14, w)
    return body, face, _eyes(1.48, .96, 5.4, -.8)


SLIM = {
    "capybara": slim_capybara, "frog": slim_frog, "cloud": slim_cloud,
    "berry": slim_berry, "donut": happy_donut, "bao": slim_bao,
    "ghost": slim_ghost, "penguin": baby_penguin,
}

# Fourth paint colour, the surface to paint, and a separating height in mm.
# Both styles have a clear gap between the selected details and the rest.
ACCENTS = {
    "capybara": ("Muzzle", "#f3c694", "blobs", 0),
    "berry": ("Seeds", "#ffebaa", "lines", -1.65),
    "penguin": ("Beak", "#ffa22c", "lines", 1.4),
    "clover": ("Blush", "#ff92a9", "lines", -.39),
    "donut": ("Sprinkles", "#ffefba", "lines", 0),
}


LIBRARY = ["capybara", "frog", "cloud", "berry", "donut", "bao", "ghost", "penguin"]
# At tiny size only the shapes you can tell at a glance: the silhouette alone says what it is.
TINY_KEEP = ["clover", "berry", "donut", "frog", "ghost", "penguin", "daisy", "egg", "rice", "shroom", "cat", "paw",
             "avocado", "heart", "dumpling", "bao"]
TINY_TITLE = {"donut": "Iced donut", "ghost": "Little ghost", "heart": "Sweetheart"}
TINY_IDEA = {"heart": "A link for someone you love."}
# Identify raised paint regions by the centre of each separate island.
# Store their physical bounds per variant for the 3D viewer.
TINY_DETAILS = {
    "rice": ("Blush", "#ff91a0", lambda x, y: abs(x) > 2),
    "berry": ("Blush", "#ffa59c", lambda x, y: y < 0),
    "egg": ("Blush", "#ff98a1", lambda x, y: abs(x) > 2),
    "daisy": ("Blush", "#ff9890", lambda x, y: abs(x) > 2),
    "shroom": ("Stem", "#fff0d3", lambda x, y: y < -2),
}
TINY_PAINT = {
    "cat": ("#2b2b30", "#ffd84d", "#ff9dae"),
    "heart": ("#ff8fab", "#752543", "#ed416c"),
    "penguin": ("#37465a", "#252337", "#ffffff"),
    "berry": ("#f24f57", "#492332", "#63bc51"),
    "egg": ("#ffffff", "#643620", "#ffbc24"),
    "daisy": ("#ffffff", "#643620", "#ffd23f"),
    "paw": ("#f5e6d3", "#712a40", "#f7a1b5"),
    "shroom": ("#e5484d", "#492332", "#ffffff"),
}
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
def rounded_extrude(cs, H, R, z=0.0, bottom=True, relief=False):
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
        radius = min(R, 0.45) if relief else R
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


# Optional prototype. Z is measured inward from the rear rim.
SNAP_DEPTH = 2.8
SNAP_BASE = .8


def snap_socket(r, depth):
    """Rear lead-in, throat and annular groove below the NFC pocket."""
    profile = [(r+.32, -.02), (r, .4), (r, 1.4), (r+.4, 1.8),
               (r+.4, 2.2), (r, 2.6), (r, depth)]
    return turned(profile)


def turned(profile):
    solid = Manifold()
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        solid += Manifold.cylinder(z1-z0, r0, r1, SEG).translate((0, 0, z0))
    return solid


def snap_cover(outline, r):
    """Four independent tapered catches. Print on the outer face, catches up."""
    base = extrude(outline, SNAP_BASE)
    profile = [(r-.1, -.04), (r-.2, .4), (r-.2, 1.6),
               (r+.12, 2), (r+.12, 2.2), (r-.22, 2.6)]
    sleeve = turned(profile) - extrude(circle(r-1), 3, -.1)
    # Short arcs bend more freely than a complete tube.
    for angle in (0, 90, 180, 270):
        tab = sleeve ^ extrude(rect(0, -1.15, r+1, 1.15), 3, -.1)
        base += tab.rotate((0, 0, angle)).translate((0, 0, SNAP_BASE))
    return base


def build(key, style, p):
    L = p.layer
    pocket_r = p.tag_d / 2 + p.clear
    need = pocket_r + p.wall
    fn = TINY[key] if p.tiny else LIBRARY_SHAPES.get(key, DESIGNS[key]["fn"])
    if not p.tiny and p.tag_d == 10 and p.cord_d == 2:
        fn = SLIM.get(key, fn)
    k = need / inscribed_r(fn(1.0)[0])
    # Leave a small allowance above 0.8 mm for polygonal arcs.
    for _ in range(3):  # softening can nibble the outline, so re-check the tag still fits
        outline, lines, blobs = (cs.scale((k, k)) for cs in fn((max(p.stroke, .84) if p.tiny else p.stroke) / k))
        outline = soften(outline, p.min_r)
        r_in = inscribed_r(outline)
        if r_in >= need - 0.02:
            break
        k *= need / r_in
    margin = outline.offset(-(p.round + 0.3), JoinType.Round, quality=SEG)  # stay on the flat top
    lines, blobs = lines ^ margin, soften(blobs ^ margin, 0.5, 0.3)

    pocket_h = snap(p.tag_t + 0.15, L)
    eng, raise_ = snap(p.engrave, L), snap(p.raised, L)
    # Retain the existing stack height and pause layers. The old roof
    # allowance now adds plastic above the circular bore.
    channel_stack = p.cord_d * 1.175
    if style == "pause":
        bottom = snap(p.bottom, L)
        chan_top = bottom + channel_stack
        pocket_z = snap(chan_top + p.mid, L)
        H = pocket_z + pocket_h + snap(eng + p.min_over_tag, L)  # engraving never reaches the tag
    else:
        pocket_z = 0.0
        bottom = pocket_h + snap(p.mid + 0.4, L)
        chan_top = bottom + channel_stack
        H = snap(chan_top + eng + 0.8, L)

    if style == "snap":
        bottom += SNAP_DEPTH
        H += SNAP_DEPTH
        pocket_z = SNAP_DEPTH
    flat_back = style == "snap" or (style == "glue" and p.lid)
    body = rounded_extrude(outline, H, p.round, bottom=not flat_back)
    x_min, _, x_max, _ = outline.bounds()
    bore = Manifold.cylinder(x_max - x_min + 2, p.cord_d / 2, quality=SEG)
    body -= bore.rotate((0, 90, 0)).translate((x_min - 1, 0, bottom + p.cord_d / 2))
    if style == "pause":
        body -= extrude(circle(pocket_r), pocket_h, pocket_z)
    elif style == "snap":
        body -= snap_socket(pocket_r, SNAP_DEPTH + pocket_h)
    else:
        body -= extrude(circle(pocket_r), pocket_h + 0.01, -0.01)
    if not blobs.is_empty():
        body += rounded_extrude(blobs, raise_, raise_, z=H, bottom=False, relief=True)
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
    ap.add_argument("--styles", nargs="+", default=["glue", "pause"], choices=["glue", "pause", "snap"])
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
    ap.add_argument("--tiny", action="store_true", help="compact faces for very small beads")
    ap.add_argument("--out", default="stl_library")
    ap.add_argument("--lid", action="store_true", help="Give glue bodies a flat back and export separate matching lids")
    ap.add_argument("--gallery")
    p = ap.parse_args()

    if "snap" in p.styles and (p.wall < 1.5 or p.layer != .2 or p.clear != .25):
        ap.error("Snap prototypes use --wall 1.5 or greater, --layer 0.2 and --clear 0.25")
    gallery, tags = [], list(p.tag_d)
    slim = not p.tiny and tags[0] == 10 and p.cord_d == 2
    tested = set()
    for key in p.only or (TINY_KEEP if p.tiny else LIBRARY):
        meta = DESIGNS[key]
        entry = dict(key=key, title=(TINY_TITLE if p.tiny else {}).get(key, meta["title"]), idea=(TINY_IDEA if p.tiny else {}).get(key, meta["idea"]), colors=(TINY_PAINT if p.tiny else {}).get(key) or PAINT.get(key, meta["colors"]), sizes={})
        if slim and key == "berry":
            entry["colors"] = ("#ee485a", "#492332", "#59b952")
        if slim or p.tiny:
            entry["colors"] = {
                "penguin": ("#384967", "#282237", "#fffdf7"),
                "clover": ("#39865a", "#203f32", "#91df83"),
                "donut": ("#e5a966", "#572d31", "#ff9fc0"),
            }.get(key, entry["colors"])
        for tag_d in tags:
            p.tag_d = tag_d
            for style in p.styles:
                m, i, (outline, lines, blobs) = build(key, style, p)
                d = os.path.join(p.out, style)
                os.makedirs(d, exist_ok=True)
                name = f"lib_{key}_{style}_{tag_d:g}mm.stl"
                write_stl(m, os.path.join(d, name))
                if style == "glue" and p.lid:
                    # The bed-facing side is the bonding face. Mirror in X so
                    # turning it over about Y matches even asymmetric beads.
                    lid_h = snap(.6, p.layer)
                    lid = rounded_extrude(outline, lid_h, min(.4, lid_h), bottom=False)
                    lid_name = f"lib_{key}_lid_{tag_d:g}mm.stl"
                    write_stl(lid.mirror((1, 0, 0)), os.path.join(d, lid_name))
                if style == "snap":
                    lid_h = SNAP_BASE
                    lid_name = f"lib_{key}_snap_lid_{tag_d:g}mm.stl"
                    write_stl(snap_cover(outline, tag_d/2+p.clear), os.path.join(d, lid_name))
                    if tag_d not in tested:
                        r = tag_d/2+p.clear
                        blank = circle(r+1.5)
                        gauge = extrude(blank, 3.6) - snap_socket(r, 3.7)
                        write_stl(gauge, os.path.join(d, f"test_ring_{tag_d:g}mm.stl"))
                        write_stl(snap_cover(blank, r), os.path.join(d, f"test_lid_{tag_d:g}mm.stl"))
                        tested.add(tag_d)
                flag = "  <-- check" if i["thin"] > 1.0 or i["gaps"] > 1.0 or i["sharp"] > 0.05 or not i["fits"] else ""
                extra = f"pause at Z {i['pause']:.1f}" if style == "pause" else ("bond lid to rim" if p.lid else "open back")
                if style == "snap":
                    extra = "snap prototype"
                print(f"{name:28s} {i['size'][0]:5.1f} x {i['size'][1]:5.1f} x {i['H']:.1f} mm  {extra:19s} "
                      f"thin {i['thin']:.2f} gaps {i['gaps']:.2f} sharp {i['sharp']:.3f} fits {i['fits']}{flag}")
                entry["sizes"].setdefault(f"{tag_d:g}", {})[style] = dict(w=i["size"][0], h=i["size"][1], t=i["H"],
                                                                          file=f"{style}/{name}", pause=i["pause"])
                if style == "snap" or (style == "glue" and p.lid):
                    entry["sizes"][f"{tag_d:g}"][style]["lid"] = dict(
                        file=f"{style}/{lid_name}", t=round(lid_h, 3))
                if p.tiny and key in TINY_DETAILS:
                    label, color, select = TINY_DETAILS[key]
                    selected = []
                    for island in blobs.decompose():
                        left, bottom, right, top = island.bounds()
                        if select((left + right)/2, (bottom + top)/2):
                            selected.append(island)
                    entry["sizes"][f"{tag_d:g}"][style]["detailBounds"] = [
                        [round(v, 3) for v in island.bounds()] for island in selected
                    ]
                if "svg" not in entry:  # preview from the first size/style built
                    x0, y0, x1, y1 = outline.bounds()
                    entry["bbox"] = [round(v, 2) for v in (x0, -y1, x1, -y0)]
                    if (slim and key in ACCENTS) or (p.tiny and key in ("penguin", "clover", "donut")):
                        label, color, part, cutoff = ACCENTS[key]
                        if key == "penguin":
                            # Separate cheeks from the beak and eyes on both sizes.
                            cutoff = 1.4 if slim else 1.0
                            blush = lines ^ rect(-30, -30, 30, -.3)
                            lines = lines - blush
                        if key == "clover":
                            accent = sum((c for c in lines.decompose()
                                          if c.bounds()[3] < 0 and abs(c.bounds()[0]) > 2), CrossSection())
                        elif key == "donut":
                            # The sprinkles flank the dimple, so isolate by component.
                            accent = sum((c for c in lines.decompose()
                                          if c.bounds()[1] > 0), CrossSection())
                        else:
                            accent = (lines if part == "lines" else blobs) ^ rect(-30, -30, 30, cutoff)
                        if part == "lines":
                            lines = lines - accent
                        else:
                            blobs = blobs - accent
                        entry["accent"] = dict(label=label, part=part, cutoff=cutoff)
                        entry["colors"] = [*entry["colors"], color]
                    if p.tiny and key in TINY_DETAILS:
                        detail = sum(selected, CrossSection())
                        blobs = blobs - detail
                        entry["detail"] = {"label": label, "color": color}
                    # The seeds share the engraving depth but use a lighter paint.
                    if p.tiny and key == "berry":
                        seeds = lines ^ rect(-20, -20, 20, -1.65)
                        lines = lines - seeds
                    entry["svg"] = {
                        name: svg_paths(shape.simplify(0.008))
                        for name, shape in (("body", outline), ("lines", lines), ("blobs", blobs))
                    }
                    if "detail" in entry:
                        entry["svg"]["detail"] = svg_paths(detail.simplify(.008))
                    if "accent" in entry:
                        entry["svg"]["accent"] = svg_paths(accent.simplify(.008))
                        if key == "penguin":
                            entry["svg"]["blush"] = svg_paths(blush.simplify(.008))
                            entry["colors"].append("#ff98a8")
                    if p.tiny and key == "berry":
                        entry["svg"]["seeds"] = svg_paths(seeds.simplify(0.008))
        if p.tiny and key == "berry":
            entry["colors"] = [*entry["colors"], "#ffe9a7"]
        gallery.append(entry)
    if p.gallery:
        with open(p.gallery, "w", encoding="utf-8") as f:
            json.dump(gallery, f)


if __name__ == "__main__":
    main()
