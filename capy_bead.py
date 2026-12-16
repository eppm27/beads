"""
Sleepy capybara NFC bead - with a yuzu on its head.

A signature bracelet bead: the bead is the same for everyone, and whoever wears
it writes their own link (socials, portfolio, playlist...) to the hidden tag.

Three colours from one nozzle, using layer changes only:
    body (brown)  ->  colour change at the top face  -> eyes, nose, leaf (dark)
                  ->  colour change 0.4 mm higher    -> top of the yuzu (orange)
Print it in one colour and it still looks good.

Usage:
    python capy_bead.py                     # 10 mm and 12 mm tag versions
    python capy_bead.py --tag-d 12 --cord-d 2.2

Needs: pip install manifold3d numpy
"""
import argparse
import math
import os

from manifold3d import CrossSection, JoinType

from nfc_bead import cord_channel
from nfc_charm import SEG, circle, extrude, rounded_rect, snap, write_stl


def ellipse(rx, ry, x=0.0, y=0.0, angle=0.0):
    return CrossSection.circle(1.0, SEG).scale((rx, ry)).rotate(angle).translate((x, y))


def arc(cx, cy, r, a0, a1, width):
    """A stroke along a circular arc with round ends."""
    n = 40
    angs = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    outer = [(cx + (r + width / 2) * math.cos(a), cy + (r + width / 2) * math.sin(a)) for a in angs]
    inner = [(cx + (r - width / 2) * math.cos(a), cy + (r - width / 2) * math.sin(a)) for a in reversed(angs)]
    cs = CrossSection([outer + inner]) + CrossSection([list(reversed(outer + inner))])  # either winding
    for a in (angs[0], angs[-1]):
        cs += circle(width / 2, cx + r * math.cos(a), cy + r * math.sin(a))
    return cs


def capy_2d(s, stroke):
    """All the 2D layers of the design, for a 12 mm tag at s = 1 (tag centred on the origin)."""
    # boxy capybara head: a bit taller than wide, long blunt snout
    head = rounded_rect(-8.4 * s, -10.2 * s, 8.4 * s, 8.4 * s, 5.4 * s)
    ears = circle(1.7 * s, -5.9 * s, 8.3 * s) + circle(1.7 * s, 5.9 * s, 8.3 * s)  # tiny ear nubs
    yuzu = circle(3.0 * s, 0, 10.6 * s)
    leaf = ellipse(1.6 * s, 1.15 * s, 1.9 * s, 13.4 * s, 25)  # plump, rounded leaf
    outline = head + ears + yuzu + leaf  # leaf is part of the silhouette so nothing overhangs

    eyes = arc(-4.2 * s, 3.0 * s, 1.4 * s, 200, 340, stroke) + arc(4.2 * s, 3.0 * s, 1.4 * s, 200, 340, stroke)
    nose = ellipse(1.0 * s, 0.62 * s, -1.9 * s, -5.4 * s, -20) + ellipse(1.0 * s, 0.62 * s, 1.9 * s, -5.4 * s, 20)
    mouth = arc(-0.9 * s, -7.4 * s, 0.9 * s, 200, 340, stroke) + arc(0.9 * s, -7.4 * s, 0.9 * s, 200, 340, stroke)
    yuzu_top = circle(2.7 * s, 0, 10.6 * s) - leaf.offset(0.3, JoinType.Round)  # keeps the leaf separate
    return outline, eyes + nose + mouth + leaf, yuzu_top


def build(p):
    L = p.layer
    pocket_r = p.tag_d / 2 + p.clear
    s = (pocket_r + p.wall) / 8.05  # design is drawn for a 12 mm tag
    outline, details, yuzu_top = capy_2d(s, p.stroke)

    bottom = snap(p.bottom, L)
    chan_top = bottom + p.cord_d * 1.35 / 2 + p.cord_d / 2
    pocket_z = snap(chan_top + p.mid, L)
    pocket_h = snap(p.tag_t + 0.15, L)
    H = pocket_z + pocket_h + snap(p.cover, L)
    d1 = snap(p.detail_h, L)        # dark details
    d2 = snap(p.yuzu_h, L)          # yuzu stands taller

    c = p.edge
    inner = outline.offset(-c, JoinType.Round, quality=SEG)
    body = extrude(inner, 2 * L) + extrude(outline, H - 4 * L, 2 * L) + extrude(inner, 2 * L, H - 2 * L)
    body -= cord_channel(p.cord_d, 60, bottom + p.cord_d / 2)
    body -= extrude(circle(pocket_r), pocket_h, pocket_z)
    body += extrude(details, d1, H)
    body += extrude(yuzu_top, d2, H)

    x0, y0, _, x1, y1, _ = body.bounding_box()
    return body, dict(size=(x1 - x0, y1 - y0), H=H + d2, face=H, dark_top=H + d1,
                      pause=pocket_z + pocket_h, pocket_z=pocket_z)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag-d", type=float, nargs="+", default=[10, 12])
    ap.add_argument("--tag-t", type=float, default=0.5)
    ap.add_argument("--cord-d", type=float, default=2.8)
    ap.add_argument("--layer", type=float, default=0.2)
    ap.add_argument("--clear", type=float, default=0.25)
    ap.add_argument("--wall", type=float, default=1.8)
    ap.add_argument("--bottom", type=float, default=1.2)
    ap.add_argument("--mid", type=float, default=0.8)
    ap.add_argument("--cover", type=float, default=0.6)
    ap.add_argument("--edge", type=float, default=0.5)
    ap.add_argument("--stroke", type=float, default=0.9, help="eye/mouth line width (keep >= 2x nozzle)")
    ap.add_argument("--detail-h", type=float, default=0.4)
    ap.add_argument("--yuzu-h", type=float, default=1.0)
    ap.add_argument("--out", default="stl_capy")
    p = ap.parse_args()
    os.makedirs(p.out, exist_ok=True)
    for tag_d in list(p.tag_d):
        p.tag_d = tag_d
        m, i = build(p)
        name = f"capy_bead_{tag_d:g}mm.stl"
        write_stl(m, os.path.join(p.out, name))
        print(f"{name}: {i['size'][0]:.1f} x {i['size'][1]:.1f} x {i['H']:.1f} mm\n"
              f"   1) PAUSE        after layer ending at Z={i['pause']:.2f}  -> drop NFC tag in\n"
              f"   2) COLOR CHANGE after layer ending at Z={i['face']:.2f}  -> dark (eyes, nose, leaf)\n"
              f"   3) COLOR CHANGE after layer ending at Z={i['dark_top']:.2f}  -> orange (yuzu)")


if __name__ == "__main__":
    main()
