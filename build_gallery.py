"""Rebuild the standalone gallery using the two preview datasets."""
import base64
import json
from pathlib import Path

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
    payload = json.dumps(data, separators=(",", ":")).replace("<", r"\u003c")
    html = html.replace(f"__{name.upper()}__", payload)
for font in ("fredoka", "nunito"):
    data = (root / "fonts" / f"{font}.woff2").read_bytes()
    html = html.replace(f"fonts/{font}.woff2", "data:font/woff2;base64," + base64.b64encode(data).decode())
    license_text = (root / "fonts" / f"{font}-LICENSE").read_text(encoding="utf8")
    html = html.replace("</head>", f"<!-- {license_text} -->\n</head>")
(root / "bead_gallery.html").write_text(html, encoding="utf8")
