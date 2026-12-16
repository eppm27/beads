"""
Parametric NFC bracelet bead.

A chunky bead with a cord hole running side to side, and a spot on top for a
tiny round NFC tag (10-13 mm sticker or micro epoxy tag).

Styles:
  open    - shallow recess on the top face. Print normally, then press/glue the
            tag in (optionally seal with a drop of UV resin or clear nail polish).
  sealed  - the tag is hidden inside. Pause the print at the given Z, drop the
            tag in, resume.

Shapes: circle, square, heart

Usage:
    python nfc_bead.py                                  # 10/12/13 mm tags, all shapes, both styles
    python nfc_bead.py --tag-d 12 --tag-t 0.4 --cord-d 2.4 --shapes heart --styles open

Needs: pip install manifold3d numpy
"""
import argparse
import math
import os

from manifold3d import CrossSection, JoinType, Manifold

from nfc_charm import SEG, circle, extrude, outline_circle, outline_heart, rounded_rect, snap, write_stl


def outline_square(r_body):
    return rounded_rect(-r_body, -r_body, r_body, r_body, 3.0)


OUTLINES = {"circle": outline_circle, "square": outline_square, "heart": outline_heart}


def cord_channel(d, length, z):
    """Teardrop-shaped hole along X so the roof prints cleanly without support."""
    r = d / 2
    tear = CrossSection.batch_hull([circle(r), circle(0.05, 0, r * 1.35)])
    m = Manifold.extrude(tear, length).translate((0, 0, -length / 2))
    return m.rotate((90, 0, 0)).rotate((0, 0, 90)).translate((0, 0, z))


def glyph(text, width):
    """Outline of a text symbol (e.g. '@'), centred and scaled to the given width. Needs matplotlib."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath

    tp = TextPath((0, 0), text, size=10, prop=FontProperties(family="DejaVu Sans", weight="bold"))
    cs = CrossSection.even_odd(tp.to_polygons())
    x0, y0, x1, y1 = cs.bounds()
    s = width / max(x1 - x0, y1 - y0)
    return cs.translate((-(x0 + x1) / 2, -(y0 + y1) / 2)).scale((s, s))


def build(shape, style, p):
    pocket_r = p.tag_d / 2 + p.clear
    r_body = pocket_r + p.wall
    L = p.layer

    bottom = snap(p.bottom, L)
    chan_top = bottom + p.cord_d * 1.35 / 2 + p.cord_d / 2  # bottom of hole .. tip of teardrop
    pocket_z = snap(chan_top + p.mid, L)  # floor of the tag pocket
    pocket_h = snap(p.tag_t + 0.15, L)
    cover = 0.0 if style == "open" else snap(p.cover, L)
    H = max(pocket_z + pocket_h + cover, snap(p.min_h, L))
    pocket_z = H - pocket_h - cover  # tag always sits just under (or in) the top face for best reads

    outline = OUTLINES[shape](r_body)
    c = p.edge
    inner = outline.offset(-c, JoinType.Round, quality=SEG)
    body = (extrude(inner, 2 * L) + extrude(outline, H - 4 * L, 2 * L) + extrude(inner, 2 * L, H - 2 * L))

    body -= cord_channel(p.cord_d, 4 * r_body + 10, bottom + p.cord_d / 2)

    body -= extrude(circle(pocket_r), pocket_h + (1 if style == "open" else 0), pocket_z)

    top_z = H
    if p.symbol:
        width = p.symbol_scale * (2 * (r_body - 0.6) - 2.0)  # fits inside every shape's top face
        body += extrude(glyph(p.symbol, width), snap(p.symbol_h, L), H)
        top_z = H + snap(p.symbol_h, L)

    x0, y0, _, x1, y1, _ = body.bounding_box()
    info = dict(H=top_z, face=H, size=(x1 - x0, y1 - y0), pocket_z=pocket_z, pause=pocket_z + pocket_h,
                cover=H - pocket_z - pocket_h)
    return body, info


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag-d", type=float, nargs="+", default=[10, 12, 13], help="tag diameter(s), mm")
    ap.add_argument("--tag-t", type=float, default=0.5, help="tag thickness, mm (epoxy micro tags ~1-2)")
    ap.add_argument("--cord-d", type=float, default=2.2, help="cord hole diameter (2.2 fits 0.8-1.2 mm elastic)")
    ap.add_argument("--layer", type=float, default=0.2)
    ap.add_argument("--clear", type=float, default=0.25, help="radial clearance around the tag")
    ap.add_argument("--wall", type=float, default=1.8, help="side wall around the tag")
    ap.add_argument("--bottom", type=float, default=1.2, help="plastic under the cord hole")
    ap.add_argument("--mid", type=float, default=0.8, help="plastic between cord hole and tag")
    ap.add_argument("--cover", type=float, default=0.8, help="sealed: plastic over the tag")
    ap.add_argument("--min-h", type=float, default=6.0, help="minimum bead thickness")
    ap.add_argument("--edge", type=float, default=0.5, help="edge bevel")
    ap.add_argument("--shapes", nargs="+", default=list(OUTLINES))
    ap.add_argument("--styles", nargs="+", default=["open", "sealed"])
    ap.add_argument("--symbol", default="", help="raised symbol/letter on top, e.g. @  (needs matplotlib)")
    ap.add_argument("--symbol-h", type=float, default=0.6, help="how far the symbol stands up, mm")
    ap.add_argument("--symbol-scale", type=float, default=0.85, help="symbol size, 1.0 = as big as fits")
    ap.add_argument("--out", default="stl_beads")
    p = ap.parse_args()

    tags = p.tag_d
    for tag_d in tags:
        p.tag_d = tag_d
        d = os.path.join(p.out, f"tag{tag_d:g}mm")
        os.makedirs(d, exist_ok=True)
        for shape in p.shapes:
            for style in p.styles:
                m, info = build(shape, style, p)
                assert not m.is_empty() and m.volume() > 0, (shape, style)
                tag = "at" if p.symbol == "@" else ("".join(ch for ch in p.symbol if ch.isalnum()) or "sym") if p.symbol else ""
                name = f"nfc_bead_{shape}_{style}{'_' + tag if tag else ''}_{tag_d:g}mm.stl"
                write_stl(m, os.path.join(d, name))
                w, h = info["size"]
                extra = (f"PAUSE after layer ending at Z={info['pause']:.2f} mm (cover {info['cover']:.1f} mm)"
                         if style == "sealed" else "no pause - glue tag into top recess")
                if p.symbol:
                    extra += f"; COLOR CHANGE after layer ending at Z={info['face']:.2f} mm for the symbol"
                print(f"{name:38s} {w:5.1f} x {h:5.1f} x {info['H']:.1f} mm   {extra}")


if __name__ == "__main__":
    main()
