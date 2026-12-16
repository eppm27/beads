"""
Parametric NFC charm generator.

Makes small flat charms with a hidden pocket for a round NFC sticker tag
(NTAG213/215/216). You pause the print at the top of the pocket, drop the
tag in, and resume, so the tag ends up sealed inside the plastic.

Shapes:  circle, hex, heart
Mounts:  loop       - one bail hole on top (dangle charm / keychain / jump ring)
         connector  - holes left + right (sits inline on a cord bracelet)
         slider     - two slots for a flat strap to pass through

Usage:
    python nfc_charm.py                       # default: 15 mm and 20 mm tags, all shapes/mounts
    python nfc_charm.py --tag-d 13 --tag-t 0.45 --shapes heart --mounts loop

Needs: pip install manifold3d numpy   (matplotlib too, for --preview)
"""
import argparse
import math
import os
import struct

import numpy as np
from manifold3d import CrossSection, JoinType, Manifold

SEG = 128  # circle smoothness


# ---------------------------------------------------------------- helpers
def circle(r, x=0.0, y=0.0):
    return CrossSection.circle(r, SEG).translate((x, y))


def rect(x0, y0, x1, y1):
    return CrossSection([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]])


def rounded_rect(x0, y0, x1, y1, r):
    return rect(x0 + r, y0 + r, x1 - r, y1 - r).offset(r, JoinType.Round, quality=SEG)


def extrude(cs, h, z=0.0):
    return Manifold.extrude(cs, h).translate((0, 0, z))


def snap(v, layer):
    """Round a height up to a whole number of layers so the pause lands on a layer boundary."""
    return math.ceil(round(v / layer, 6)) * layer


def edge_along(outline, axis, sign):
    """Outer edge of the outline along the x or y axis through the origin."""
    probe = rect(-0.05, -100, 0.05, 100) if axis == "y" else rect(-100, -0.05, 100, 0.05)
    xmin, ymin, xmax, ymax = (outline ^ probe).bounds()  # ^ = intersection
    if axis == "y":
        return ymax if sign > 0 else ymin
    return xmax if sign > 0 else xmin


# ---------------------------------------------------------------- outlines
def outline_circle(r_body):
    return circle(r_body)


def outline_hex(r_body):
    R = r_body / math.cos(math.pi / 6)  # circumradius so the flats clear r_body; flat top + bottom
    pts = [(R * math.cos(math.radians(60 * i)), R * math.sin(math.radians(60 * i))) for i in range(6)]
    # soften the corners a touch
    return CrossSection([pts]).offset(-0.8, JoinType.Round, quality=SEG).offset(0.8, JoinType.Round, quality=SEG)


def _dist_to_poly(pt, poly):
    a = poly
    b = np.roll(poly, -1, axis=0)
    ab = b - a
    t = np.clip(((pt - a) * ab).sum(1) / (ab * ab).sum(1), 0, 1)
    proj = a + ab * t[:, None]
    return np.min(np.linalg.norm(proj - pt, axis=1))


def outline_heart(r_body):
    """A chubby heart (two round lobes + soft tip), scaled so the pocket fits.
    The lobes add plenty of material, so the minimum side wall can be 0.6 mm thinner here."""
    half = CrossSection.batch_hull([circle(1.0, -0.5, 0.0), circle(0.22, 0.0, -1.45)])
    unit = half + half.mirror((1, 0))
    pts = np.array(unit.to_polygons()[0])
    best_y, best_r = 0.0, 0.0
    for y in np.linspace(-1.0, 0.6, 321):  # fattest spot on the centre line
        r = _dist_to_poly(np.array([0.0, y]), pts)
        if r > best_r:
            best_r, best_y = r, y
    s = (r_body - 0.6) / best_r
    return unit.translate((0, -best_y)).scale((s, s))

OUTLINES = {"circle": outline_circle, "hex": outline_hex, "heart": outline_heart}


# ---------------------------------------------------------------- mounts
def add_mount(outline, mount, p):
    hole_r = p.hole_d / 2
    ring_r = hole_r + p.ring_wall
    holes = []
    if mount == "loop":
        top = edge_along(outline, "y", +1)
        cy = top + hole_r + 0.6
        outline = outline + circle(ring_r, 0, cy) + rect(-ring_r * 0.8, top - 2, ring_r * 0.8, cy)
        holes.append(circle(hole_r, 0, cy))
    elif mount == "connector":
        for sgn in (-1, 1):
            side = edge_along(outline, "x", sgn)
            cx = side + sgn * (hole_r + 0.6)
            outline = outline + circle(ring_r, cx, 0) + rect(min(cx, side - sgn * 2), -ring_r * 0.8, max(cx, side - sgn * 2), ring_r * 0.8)
            holes.append(circle(hole_r, cx, 0))
    elif mount == "slider":
        h = p.band_w / 2 + p.bar
        for sgn in (-1, 1):
            side = edge_along(outline, "x", sgn)
            s0, s1 = side, side + sgn * p.slot_t
            outer = s1 + sgn * p.bar
            outline = outline + rounded_rect(min(side - sgn * 3, outer), -h, max(side - sgn * 3, outer), h, 1.2)
            holes.append(rounded_rect(min(s0, s1), -p.band_w / 2, max(s0, s1), p.band_w / 2, 0.6))
    else:
        raise ValueError(mount)
    for hcs in holes:
        outline = outline - hcs
    return outline


# ---------------------------------------------------------------- icon
def tap_icon(scale):
    """Generic contactless 'tap' mark: a dot and three arcs."""
    wedge = CrossSection([[(0, 0), (10 * math.cos(math.radians(-42)), 10 * math.sin(math.radians(-42))),
                           (10, 0), (10 * math.cos(math.radians(42)), 10 * math.sin(math.radians(42)))]])
    icon = circle(0.8)
    for r in (2.4, 4.0, 5.6):
        icon = icon + ((circle(r + 0.4) - circle(r - 0.4)) ^ wedge)
    return icon.translate((-2.4, 0)).scale((scale, scale))


# ---------------------------------------------------------------- build
def build(shape, mount, p):
    pocket_r = p.tag_d / 2 + p.clear
    r_body = pocket_r + p.wall
    floor = snap(p.floor, p.layer)
    pocket_h = snap(p.tag_t + 0.2, p.layer)
    top = snap(p.top, p.layer)
    H = floor + pocket_h + top

    outline = add_mount(OUTLINES[shape](r_body), mount, p)

    c = p.edge  # small stepped bevel on top/bottom edges
    inner = outline.offset(-c, JoinType.Round, quality=SEG)
    body = extrude(inner, p.layer * 2) + extrude(outline, H - p.layer * 4, p.layer * 2) + extrude(inner, p.layer * 2, H - p.layer * 2)

    body = body - extrude(circle(pocket_r), pocket_h, floor)
    if p.icon:
        body = body - extrude(tap_icon(p.tag_d / 15), 1, H - p.icon_depth)
    info = dict(H=H, floor=floor, pocket_h=pocket_h, pause_after=floor + pocket_h,
                cover=H - floor - pocket_h - (p.icon_depth if p.icon else 0))
    return body, info


def write_stl(m, path):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3].astype(np.float32)
    t = np.asarray(mesh.tri_verts)
    tri = v[t]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    with open(path, "wb") as f:
        f.write(b"nfc charm".ljust(80, b" "))
        f.write(struct.pack("<I", len(t)))
        rec = np.zeros(len(t), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        rec["n"], rec["v"] = n, tri
        f.write(rec.tobytes())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag-d", type=float, nargs="+", default=[15, 20], help="NFC sticker diameter(s), mm")
    ap.add_argument("--tag-t", type=float, default=0.5, help="sticker thickness incl. adhesive, mm (measure yours)")
    ap.add_argument("--layer", type=float, default=0.2, help="layer height you will slice with")
    ap.add_argument("--clear", type=float, default=0.3, help="radial clearance around the tag")
    ap.add_argument("--wall", type=float, default=2.0, help="side wall around the pocket")
    ap.add_argument("--floor", type=float, default=1.0, help="plastic under the tag")
    ap.add_argument("--top", type=float, default=1.0, help="plastic over the tag (keep <= ~1.2 for good reads)")
    ap.add_argument("--edge", type=float, default=0.4, help="edge bevel")
    ap.add_argument("--hole-d", type=float, default=3.2, help="loop/connector hole diameter")
    ap.add_argument("--ring-wall", type=float, default=1.8)
    ap.add_argument("--band-w", type=float, default=10.5, help="slider: strap width + clearance")
    ap.add_argument("--slot-t", type=float, default=2.4, help="slider: strap thickness + clearance")
    ap.add_argument("--bar", type=float, default=2.2, help="slider: bar width outside the slot")
    ap.add_argument("--no-icon", dest="icon", action="store_false")
    ap.add_argument("--icon-depth", type=float, default=0.4)
    ap.add_argument("--shapes", nargs="+", default=list(OUTLINES))
    ap.add_argument("--mounts", nargs="+", default=["loop", "connector", "slider"])
    ap.add_argument("--out", default="stl_flat_charms")
    p = ap.parse_args()

    lines = []
    for tag_d in p.tag_d:
        p.tag_d = tag_d
        d = os.path.join(p.out, f"tag{tag_d:g}mm")
        os.makedirs(d, exist_ok=True)
        for shape in p.shapes:
            for mount in p.mounts:
                m, info = build(shape, mount, p)
                x0, y0, _, x1, y1, _ = m.bounding_box()
                assert not m.is_empty() and m.volume() > 0, (shape, mount)
                name = f"nfc_{shape}_{mount}_{tag_d:g}mm.stl"
                write_stl(m, os.path.join(d, name))
                lines.append(f"{name:36s} {x1 - x0:5.1f} x {y1 - y0:5.1f} x {info['H']:.1f} mm   "
                             f"PAUSE after layer ending at Z={info['pause_after']:.2f} mm   "
                             f"cover over tag {info['cover']:.1f} mm")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
