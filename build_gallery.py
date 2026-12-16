"""Rebuild the standalone gallery using the two preview datasets."""
import base64
import json
import gzip
import struct
from pathlib import Path


def preview_mesh(path):
    """Pack the STL triangles in micrometres. Leave the downloadable STL untouched."""
    source = path.read_bytes()
    count, = struct.unpack_from("<I", source, 80)
    if len(source) != 84 + count * 50:
        raise ValueError(f"Invalid binary STL: {path}")
    packed = bytearray(count * 18)
    for index, triangle in enumerate(struct.iter_unpack("<12x9f2x", source[84:])):
        struct.pack_into("<9h", packed, index * 18, *(round(v * 1000) for v in triangle))
    return base64.b64encode(gzip.compress(packed, compresslevel=6, mtime=0)).decode()


root = Path(__file__).resolve().parent
html = (root / "gallery_template.html").read_text(encoding="utf8")
for name in ("tiny", "slim"):
    data = json.loads((root / f"{name}.json").read_text(encoding="utf8"))
    for bead in data:
        for variants in bead["sizes"].values():
            for model in variants.values():
                path = root / f"stl_{name}" / model["file"]
                if not path.is_file():
                    raise FileNotFoundError(path)
                model["mesh"] = preview_mesh(path)
                if "lid" in model:
                    lid = model["lid"]
                    lid["mesh"] = preview_mesh(root / f"stl_{name}" / lid["file"])
    payload = json.dumps(data, separators=(",", ":")).replace("<", r"\u003c")
    html = html.replace(f"__{name.upper()}__", payload)
html = html.replace("__VIEWER__", (root / "viewer.js").read_text(encoding="utf8"))
for font in ("fredoka", "nunito"):
    data = (root / "fonts" / f"{font}.woff2").read_bytes()
    html = html.replace(f"fonts/{font}.woff2", "data:font/woff2;base64," + base64.b64encode(data).decode())
    license_text = (root / "fonts" / f"{font}-LICENSE").read_text(encoding="utf8")
    html = html.replace("</head>", f"<!-- {license_text} -->\n</head>")
(root / "bead_gallery.html").write_text(html, encoding="utf8")

# Portable edition: previews work offline, STL links use the public repository.
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
base = 'https://raw.githubusercontent.com/eppm27/beads/polish-gallery/'
shared = html.replace('href="stl_', f'href="{base}stl_')
with ZipFile(root / 'Beadbox.zip', 'w') as archive:
    archive.writestr(ZipInfo('Beadbox.html'), shared, compress_type=ZIP_DEFLATED)
