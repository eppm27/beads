"""
Signature NFC beads - a collection of cute bead designs that all share the same insides:
a hidden NFC tag, a side-to-side cord hole, and three colours from layer changes.

Every design is three flat layers:
    outline  - the bead silhouette (colour 1, the body)
    detail   - raised 0.4 mm  (colour 2: faces, crusts, seeds...)
    top      - raised 1.0 mm  (colour 3: blush, butter, caps, labels...)
The builder scales each design so the tag always fits, so you can draw new ones freely.

Usage:
    python signature_beads.py                    # every design, 10 + 12 mm tags
    python signature_beads.py --only frog cloud --tag-d 12
    python signature_beads.py --gallery gallery_data.json
"""
import argparse
import json
import math
import os

from manifold3d import CrossSection, JoinType

from capy_bead import arc, capy_2d, ellipse
from nfc_bead import cord_channel
from nfc_charm import SEG, circle, extrude, rect, rounded_rect, snap, write_stl

DESIGNS = {}


def design(key, title, colors, idea):
    def deco(fn):
        DESIGNS[key] = dict(fn=fn, title=title, colors=colors, idea=idea)
        return fn
    return deco


def ring(r_out, r_in, x, y):
    return circle(r_out, x, y) - circle(r_in, x, y)


def sleepy_eyes(dx, y, r, w):
    return arc(-dx, y, r, 200, 340, w) + arc(dx, y, r, 200, 340, w)


# ------------------------------------------------------------------ the designs
# Drawn for a 12 mm tag centred on the origin; w = line width.

@design("capybara", "Sleepy capybara", ("#c08a5b", "#3b2a20", "#f5a524"),
        "Chill energy. Link-in-bio for the most unbothered friend.")
def capybara(w):
    return capy_2d(1.0, w)


@design("onigiri", "Onigiri", ("#fbfaf5", "#26332d", "#f4a7b9"),
        "A snack-sized hello. Food blog, recipe account or just your socials.")
def onigiri(w):
    tri = CrossSection([[(7 * math.cos(math.radians(a)), 7 * math.sin(math.radians(a))) for a in (90, 210, 330)]])
    outline = tri.offset(4.8, JoinType.Round, quality=SEG)
    nori = rect(-4.3, -20, 4.3, -3.7)
    face = sleepy_eyes(3.0, 1.6, 1.1, w) + arc(0, -0.5, 0.75, 200, 340, w)
    blush = ellipse(1.3, 0.8, -5.0, -0.5) + ellipse(1.3, 0.8, 5.0, -0.5)
    return outline, nori + face, blush


@design("toast", "Toast", ("#f0c98b", "#8a5a2b", "#ffe066"),
        "A toast to you. Portfolio, or a morning playlist.")
def toast(w):
    outline = (rounded_rect(-8.3, -9.6, 8.3, 4.6, 2.2) + circle(4.9, -4.3, 5.4) + circle(4.9, 4.3, 5.4)
               + circle(3.8, 0, 5.0))
    crust = outline - outline.offset(-1.8, JoinType.Round, quality=SEG)  # ~1.1 mm wide after the edge margin
    face = circle(0.65, -2.9, -2.6) + circle(0.65, 2.9, -2.6) + arc(0, -4.3, 0.85, 200, 340, w)
    butter = rounded_rect(-2.3, -2.3, 2.3, 2.3, 0.7).rotate(12).translate((0, 2.9))
    return outline, crust + face, butter


@design("mushroom", "Toadstool", ("#f6ead7", "#3b2a20", "#e0473c"),
        "Cottagecore forest friend. Photo journal or Instagram.")
def mushroom(w):
    cap = (ellipse(10.8, 9.2, 0, -1.0) ^ rect(-20, -2.6, 20, 20))
    cap = cap.offset(-1.0, JoinType.Round, quality=SEG).offset(1.0, JoinType.Round, quality=SEG)
    stem = rounded_rect(-7.4, -9.8, 7.4, -1.0, 3.4)
    outline = cap + stem
    dots = circle(1.6, -5.6, 1.8) + circle(1.8, -0.9, 5.0) + circle(1.4, 4.4, 2.6) + circle(0.95, 0.6, 0.6)
    face = sleepy_eyes(2.6, -5.0, 1.0, w) + arc(0, -7.1, 0.8, 200, 340, w)
    return outline, face, cap - dots


@design("frog", "Pond frog", ("#8cc66d", "#24361f", "#f4a7b9"),
        "Hop over to my profile. Happy closed eyes, rosy cheeks.")
def frog(w):
    outline = ellipse(10.6, 8.4, 0, -0.4) + circle(3.7, -5.6, 6.4) + circle(3.7, 5.6, 6.4)
    eyes = arc(-5.6, 5.8, 1.5, 20, 160, w) + arc(5.6, 5.8, 1.5, 20, 160, w)
    nose = circle(0.5, -1.1, 2.2) + circle(0.5, 1.1, 2.2)
    smile = arc(0, 1.2, 4.2, 237, 303, w)
    blush = ellipse(1.5, 0.9, -6.9, -1.2) + ellipse(1.5, 0.9, 6.9, -1.2)
    return outline, eyes + nose + smile, blush


@design("cloud", "Sleepy cloud", ("#ffffff", "#3a3f55", "#f4a7b9"),
        "Head in the clouds. Photo album, art portfolio, daydream board.")
def cloud(w):
    outline = (circle(6.0, -6.4, -0.8) + circle(7.3, 0, 2.4) + circle(5.6, 6.6, -0.6)
               + rounded_rect(-11.6, -8.6, 11.6, -1.0, 3.6))
    face = sleepy_eyes(3.4, 0.4, 1.1, w) + arc(0, -1.7, 0.75, 200, 340, w)
    blush = ellipse(1.3, 0.8, -6.0, -1.9) + ellipse(1.3, 0.8, 6.0, -1.9)
    return outline, face, blush


@design("cassette", "Mixtape", ("#b9a7e8", "#2d2640", "#fdf3e1"),
        "Tap to play. Your playlist, your band, your podcast.")
def cassette(w):
    outline = rounded_rect(-12.6, -8.4, 12.6, 8.4, 1.6)
    reels = ring(2.7, 1.7, -5.2, 1.6) + ring(2.7, 1.7, 5.2, 1.6) + circle(0.7, -5.2, 1.6) + circle(0.7, 5.2, 1.6)
    screws = sum((circle(0.65, sx * 11.0, sy * 6.8) for sx in (-1, 1) for sy in (-1, 1)), CrossSection())
    trap = CrossSection([[(-7.4, -9.0), (7.4, -9.0), (5.7, -4.4), (-5.7, -4.4)]])
    head = (trap - trap.offset(-w, JoinType.Miter)) + circle(0.7, -3.4, -6.6) + circle(0.7, 3.4, -6.6)
    label = rounded_rect(-10.8, -3.4, 10.8, 7.0, 1.0) - rounded_rect(-8.6, -1.3, 8.6, 4.5, 2.4)
    return outline, reels + screws + head, label


@design("strawberry", "Strawberry", ("#e5484d", "#ffe6a3", "#4caf50"),
        "Sweet as. Contact card, shop, or bake-sale menu.")
def strawberry(w):
    body = CrossSection.batch_hull([circle(6.3, -4.6, 2.2), circle(6.3, 4.6, 2.2), circle(2.4, 0, -9.8)])
    crown = CrossSection()
    for t in (-62, -31, 0, 31, 62):
        a = math.radians(t)
        crown += ellipse(1.35, 3.0, 2.4 * math.sin(a), 8.4 - 2.4 * math.cos(a), t)
    stem = rounded_rect(-0.8, 8.0, 0.8, 11.2, 0.6)
    leaves = crown + stem
    outline = body + leaves
    inside = body.offset(-1.4, JoinType.Round, quality=SEG)
    keep_out = leaves.offset(0.7, JoinType.Round, quality=SEG)
    seeds = CrossSection()
    for row, y in enumerate((2.6, -0.6, -3.8, -6.8, -9.4)):
        for i in range(-4, 5):
            x = i * 3.1 + (1.55 if row % 2 else 0)
            s = ellipse(0.55, 0.85, x, y, -12 if x > 0 else 12)
            if (s - inside).area() < 1e-6 and (s ^ keep_out).area() < 1e-6:
                seeds += s
    return outline, seeds, leaves


# ------------------------------------------------------------------ builder
def inscribed_r(cs):
    lo, hi = 0.0, 30.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if (circle(mid) - cs).area() < 1e-4:
            lo = mid
        else:
            hi = mid
    return lo


def build(key, p):
    L = p.layer
    pocket_r = p.tag_d / 2 + p.clear
    fn = DESIGNS[key]["fn"]
    k = (pocket_r + p.wall) / inscribed_r(fn(1.0)[0])  # scale so the tag fits with a full wall all round
    outline, detail, top = (cs.scale((k, k)) for cs in fn(p.stroke / k))

    margin = outline.offset(-(p.edge + 0.15), JoinType.Round, quality=SEG)  # keep raised bits off the bevel
    detail, top = detail ^ margin, top ^ margin

    bottom = snap(p.bottom, L)
    chan_top = bottom + p.cord_d * 1.35 / 2 + p.cord_d / 2
    pocket_z = snap(chan_top + p.mid, L)
    pocket_h = snap(p.tag_t + 0.15, L)
    H = pocket_z + pocket_h + snap(p.cover, L)
    d1, d2 = snap(p.detail_h, L), snap(p.top_h, L)

    c = p.edge
    inner = outline.offset(-c, JoinType.Round, quality=SEG)
    body = extrude(inner, 2 * L) + extrude(outline, H - 4 * L, 2 * L) + extrude(inner, 2 * L, H - 2 * L)
    body -= cord_channel(p.cord_d, 80, bottom + p.cord_d / 2)
    body -= extrude(circle(pocket_r), pocket_h, pocket_z)
    body += extrude(detail, d1, H) + extrude(top, d2, H)

    x0, y0, _, x1, y1, _ = body.bounding_box()
    thin = lambda cs: (cs - cs.offset(-0.4, JoinType.Round).offset(0.4, JoinType.Round)).area()  # < 0.8 mm bits
    info = dict(size=(x1 - x0, y1 - y0), H=H + d2, face=H, dark_top=H + d1, pause=pocket_z + pocket_h,
                pocket_z=pocket_z, scale=k, thin_detail=thin(detail), thin_top=thin(top))
    return body, info, (outline, detail, top)


def svg_paths(cs, digits=2):
    out = []
    for poly in cs.to_polygons():
        pts = " ".join(f"{x:.{digits}f},{-y:.{digits}f}" for x, y in poly)
        out.append(f"M{pts}Z")
    return "".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="+", default=list(DESIGNS), choices=list(DESIGNS))
    ap.add_argument("--tag-d", type=float, nargs="+", default=[12, 10])
    ap.add_argument("--tag-t", type=float, default=0.5)
    ap.add_argument("--cord-d", type=float, default=2.8)
    ap.add_argument("--layer", type=float, default=0.2)
    ap.add_argument("--clear", type=float, default=0.25)
    ap.add_argument("--wall", type=float, default=1.8)
    ap.add_argument("--bottom", type=float, default=1.2)
    ap.add_argument("--mid", type=float, default=0.8)
    ap.add_argument("--cover", type=float, default=0.6)
    ap.add_argument("--edge", type=float, default=0.5)
    ap.add_argument("--stroke", type=float, default=1.0, help="face line width, mm")
    ap.add_argument("--detail-h", type=float, default=0.4)
    ap.add_argument("--top-h", type=float, default=1.0)
    ap.add_argument("--out", default="stl_signature")
    ap.add_argument("--gallery", help="also write preview data (JSON) for the gallery page")
    p = ap.parse_args()

    gallery, tags = [], list(p.tag_d)
    for key in p.only:
        meta = DESIGNS[key]
        entry = dict(key=key, title=meta["title"], colors=meta["colors"], idea=meta["idea"], sizes={})
        for tag_d in tags:
            p.tag_d = tag_d
            m, i, (outline, detail, top) = build(key, p)
            name = f"bead_{key}_{tag_d:g}mm.stl"
            os.makedirs(p.out, exist_ok=True)
            write_stl(m, os.path.join(p.out, name))
            flag = "" if max(i["thin_detail"], i["thin_top"]) < 0.5 else "  <-- has features under 0.8 mm"
            print(f"{name:28s} {i['size'][0]:5.1f} x {i['size'][1]:5.1f} x {i['H']:.1f} mm  "
                  f"pause {i['pause']:.1f} / colour {i['face']:.1f} / colour {i['dark_top']:.1f}  "
                  f"thin bits {i['thin_detail']:.2f}+{i['thin_top']:.2f} mm2{flag}")
            entry["sizes"][f"{tag_d:g}"] = dict(w=round(i["size"][0], 1), h=round(i["size"][1], 1), t=round(i["H"], 1),
                                                file=name)
            if tag_d == 12:
                entry["svg"] = dict(body=svg_paths(m.project()), detail=svg_paths(m.slice(i["face"] + 0.2)),
                                    top=svg_paths(m.slice(i["dark_top"] + 0.2)), tag_r=tag_d / 2,
                                    cord=p.cord_d)
                entry["steps"] = dict(pause=round(i["pause"], 1), c2=round(i["face"], 1), c3=round(i["dark_top"], 1))
        gallery.append(entry)
    if p.gallery:
        with open(p.gallery, "w", encoding="utf-8") as f:
            json.dump(gallery, f)


if __name__ == "__main__":
    main()
