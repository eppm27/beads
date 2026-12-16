# Beadbox · NFC bracelet beads

Print a bracelet bead, tuck a round NFC tag inside and tap it with a phone to share a playlist, portfolio or contact card.

![Beadbox gallery with a strawberry, daisy, frog, iced donut and ghost on a bracelet](preview_gallery.png)

## Start with the gallery

[Download the shareable gallery](https://raw.githubusercontent.com/eppm27/beads/polish-gallery/Beadbox.zip), unzip it and open **Beadbox.html** in a browser. Previews work offline. STL downloads use the public repository.

For local STL files, [download the repository](https://github.com/eppm27/beads/archive/refs/heads/polish-gallery.zip), unzip it and open **[bead_gallery.html](bead_gallery.html)** in a browser. Keep the STL folders beside it so the download buttons work. No server or Python installation is needed.

Choose a **tag diameter**, then select a bead to see its dimensions, paint colours and STL files. Hearts save favourites in your browser.

Swipe, drag or use the arrow keys to rotate a bead. Switch between **Glue lid**, **Pause print** and **Snap · test** to inspect the print geometry. **Inside** shows an illustrative gold NFC tag and teal cord. These are separate parts you supply. The viewer embeds the models for offline use.

| Collection | Tag | Designs | Separate body and lid | Pause during printing |
| --- | --- | ---: | --- | --- |
| Tiny | 6 mm | 16 | [Bodies and lids](stl_tiny/glue) | [Pause files](stl_tiny/pause) |
| Slim | 10 mm | 8 | [Bodies and lids](stl_slim/glue) | [Pause files](stl_slim/pause) |

[View all 24 designs side by side](preview_collection.png)

**Cord channels** are circular across all three gallery versions. Tiny uses a 1.8 mm diameter and Slim uses 2.0 mm. Print one sample first and check the cord slides through. A horizontal hole may sag slightly at the top.

**First print?** Test the bare tag with your phone before embedding it. Some phones struggle with 6 mm tags. For a two-piece bead, also test the tag through the dry-fitted lid before bonding.

## Snap lid prototype

[Fit test and assembly instructions](SNAP.md) · [Tiny snap parts](stl_tiny/snap) · [Slim snap parts](stl_slim/snap)

![Snap lid and NFC tag](preview_snap.png)

Print a test ring and lid before committing to a design. The thicker snap assembly may reduce NFC read reliability. These parts have not been physically tested.

## Assemble a body and lid

![Exploded view of the frog body, NFC tag and matching lid](preview_parts.png)

1. In **Glue lid**, choose **Parts** for an exploded view. Download both STLs for the same design and tag diameter. The `_glue_` file is the body and the `_lid_` file is the cover. Use the updated flat-backed body.
2. Print the two parts separately as oriented, flat faces on the bed. Use 0.2 mm layers including the first layer. The lid is three layers (0.6 mm). Check that the pocket roof bridges cleanly and remove any loose strands.
3. Write and test the tag. Leave its backing on if it fits. Place it loose in the round recess. Flip the lid left to right so the two bed-facing surfaces meet. Check that the lid sits flat without squeezing the tag, then test a scan through the lid with the intended phone.
4. Remove the lid and apply a small amount of adhesive to the outer rim only, away from the tag and cord openings. Use an adhesive rated for the printed plastic that cures without light. Follow its full cure instructions before wearing. Avoid UV nail gel in the hidden joint. [Light and shadow curing](https://dymax.com/content/download/7228/file/65ec08e96ad5d742d2f7249b2e6f6cd7.pdf#page=18) and [skin contact with uncured gel](https://www.bad.org.uk/dermatologists-issue-warning-about-uk-artificial-nail-allergy-epidemic) are relevant here.

The tables below include the 0.6 mm lid in assembled dimensions, excluding adhesive. The pause versions use no lid.

## Tiny beads for a 6 mm tag

![All 16 Tiny beads in the 3D viewer](preview_tiny.png)

These 16 designs pair rounded outlines with sleepy eyes, rosy cheeks and small painted details. Use a fine paint pen for the engraved faces.

| Design | Pause version (W × H × T, mm) | Body + lid (mm) |
|---|---|---|
| Iced donut | 8.9 × 8.9 × 5.6 | 9.5 × 9.5 × 6.2 |
| Little ghost | 11.9 × 10.9 × 5.6 | 12.7 × 11.6 × 6.2 |
| Strawberry (raised leafy cap across the top) | 11.2 × 11.3 × 5.6 | 12.0 × 12.0 × 6.2 |
| Round penguin | 11.4 × 9.9 × 5.6 | 12.2 × 10.6 × 6.2 |
| Pond frog | 11.8 × 10.5 × 5.6 | 12.6 × 11.2 × 6.2 |
| Paw (four oval toes and a raised pad) | 14.9 × 12.6 × 5.6 | 15.9 × 13.4 × 6.2 |
| Avocado (raised flesh, heart-shaped pit) | 9.8 × 12.5 × 5.6 | 10.4 × 13.4 × 6.2 |
| Fried egg (wavy white, raised yolk) | 12.4 × 10.2 × 5.6 | 13.2 × 10.9 × 6.2 |
| Daisy (8 long petals, raised centre) | 13.9 × 13.9 × 5.6 | 14.9 × 14.9 × 6.2 |
| Mushroom (raised spots + raised white stem) | 14.0 × 12.9 × 5.6 | 15.0 × 13.8 × 6.2 |
| Black cat (smooth head, yellow eyes) | 10.7 × 10.5 × 5.6 | 11.4 × 11.2 × 6.2 |
| Onigiri (two eyes, raised nori) | 12.7 × 11.5 × 5.6 | 13.5 × 12.2 × 6.2 |
| Four-leaf clover (smiling centre and rosy cheeks) | 13.5 × 13.5 × 5.6 | 14.4 × 14.4 × 6.2 |
| Sweetheart (wink and raised cheeks) | 15.2 × 14.7 × 5.6 | 16.2 × 15.7 × 6.2 |
| Dumpling | 16.7 × 11.2 × 5.6 | 17.9 × 11.9 × 6.2 |
| Sleepy bao | 11.0 × 9.8 × 5.6 | 11.7 × 10.5 × 6.2 |

- **Tag:** 6 mm round NTAG213, up to about 0.45 mm thick. These only read when the phone almost touches the exact NFC spot (top back on iPhone, varies on Android), and some phones can't read them at all. Tap-test a bare tag on your phone and a friend's **before** buying a pack.
- **Cord hole:** 1.8 mm, fits embroidery floss or 0.8 mm stretch cord. Not 1 mm cord.
- **Details:** engraved 0.4 mm deep, raised 0.6 mm, edges rounded 0.6 mm. Print at 0.2 mm layers or finer with the standard 0.4 mm nozzle; a paint pen with a fine tip works best.
- **Pause version:** in Cura, *Pause at height* at **4.3 mm** (pocket ends at 4.2). The two-piece version needs no pause.
- Regenerate with: `python library_beads.py --tiny --tag-d 6 --tag-t 0.4 --cord-d 1.8 --round 0.6 --min-r 0.8 --stroke 0.8 --engrave 0.4 --raised 0.6 --bottom 0.8 --mid 0.6 --styles pause --wall 1.2 --out stl_tiny` (and `--styles glue --wall 1.5 --lid`).

## Slim beads for a 10 mm tag

![Eight painted Slim beads shown in the 3D viewer](preview_slim.png)

`stl_slim/pause/` and `stl_slim/glue/`. Eight rounded designs, made as small as a 10 mm tag allows, for a friendship bracelet. The gallery page `bead_gallery.html` shows these.

| Design | Pause version (W × H × T, mm) | Body + lid (mm) |
|---|---|---|
| Sprinkle donut | 12.9 × 12.9 × 7.0 | 13.5 × 13.5 × 7.2 |
| Sleepy capybara | 14.7 × 17.5 × 7.0 | 15.4 × 18.3 × 7.2 |
| Shy ghost | 18.1 × 15.9 × 7.0 | 19.0 × 16.7 × 7.2 |
| Strawberry | 16.3 × 16.4 × 7.0 | 17.1 × 17.2 × 7.2 |
| Round penguin | 16.6 × 14.4 × 7.0 | 17.4 × 15.1 × 7.2 |
| Pond frog | 17.1 × 15.2 × 7.0 | 17.9 × 15.9 × 7.2 |
| Sleepy bao | 16.5 × 13.9 × 7.0 | 17.2 × 14.6 × 7.2 |
| Sleepy cloud | 19.1 × 14.0 × 7.0 | 20.0 × 14.6 × 7.2 |

- **What changed from the regular library edition:** side walls are 1.2 mm (1.5 mm on the glue-in version, so the rim around the back recess stays strong), the cord hole is 2.0 mm (fits about 1 mm stretch cord or embroidery floss), the edge rounding is 0.8 mm, and the engraved lines are 0.9 mm wide.
- **Pause version:** in Cura, *Pause at height* at **5.3 mm**. The tag pocket ends at 5.2. Check the preview.
- **Body + lid:** place the tag in the recess, bond the lid around the rim and tap the back.
- Regenerate with: `python library_beads.py --tag-d 10 --styles pause --wall 1.2 --cord-d 2.0 --round 0.8 --stroke 0.9 --out stl_slim`, and for glue `--styles glue --wall 1.5 --lid`.

## Library edition (regular size)

Made for the free Open Maker sessions at The Learning Space, Rhodes (one filament color, Cura, you run the printer yourself).
Designs: capybara, frog, cloud, strawberry (round leaves), sprinkle donut, sleepy bao, shy ghost and round penguin. Each comes with 10 and 12 mm tags in `stl_library/`. The interactive gallery covers the Tiny and Slim collections.

- **Soft and rounded, nothing sharp.** Every outline corner has at least a 1 mm radius, anything thinner than 2 mm that sticks out is removed, the top and bottom edges are rounded over (1.2 mm radius, one layer at a time), and the raised bits have rounded tops. After printing, run a fingertip around each bead and sand any rough spot with 400+ grit sandpaper. Skip the brim if you can.
- **One color, then paint.** Lines (eyes, mouths, seeds, sprinkles, pleats) are **engraved 0.6 mm**. Color them in with a fine paint pen and wipe the surface with a damp cloth. Blobs (blush, frosting, leaves, yuzu, penguin face) are **raised 0.8 mm**, ready to dab with paint. Finish with a clear coat.
- **`stl_library/glue/`: no pause needed.** There's a round recess on the back. Glue the tag in afterwards and seal it with UV resin, clear nail polish or a sticker. Tap the back with the phone. Use 12 mm tags for this version.
- **`stl_library/pause/`: tag sealed inside.** In Cura go to Extensions → Post Processing → Modify G-Code → Add a script → *Pause at height*, and set it to **6.3 mm**. The pocket ends at 6.2, and you should check the preview. Ask the facilitator first.
- **Cura settings:** 0.2 mm layers (initial layer 0.2 too), no supports, flat side down, about 20% infill, 3 walls. Avoid a brim, since removing it can leave a sharp lip. If you need one, trim it fully and sand the edge.
- **Ask the facilitator:** which colors they have, whether pausing to insert a sticker is OK, time limits, and whether you can print several beads on one plate.
- **Booking:** you need to be 16+, have a free library membership, do the Safety Induction and a workshop, and book on Humanitix. Sessions are Monday and Thursday, 6–8pm. Check the 2027 dates; phone 9911 6332.

Make more with `python library_beads.py`. Each design is three 2D shapes: the outline, the engraved lines and the raised blobs.

## Signature bead collection (8 designs)

*Older multi-color set. These don't have the rounded edges or corners of the library edition (the mixtape has corners and the strawberry has pointy leaves), so use the library edition for anything you'll wear or give away.*
Capybara, onigiri, toast, toadstool, frog, sleepy cloud, mixtape and strawberry. Each comes in a 10 mm and a 12 mm tag version in `stl_signature/`.
Every bead has the same inside and prints the same way: **pause at Z 6.2** (drop the tag in), **color change at 6.8** (details), **color change at 7.2** (top bits). Make more with `python signature_beads.py`. New designs are just three 2D layers, and the builder scales them so the tag fits.

## Signature bead: sleepy capybara with a yuzu

![capybara bead](preview_capy.png)

`stl_capy/capy_bead_12mm.stl` (16.8 × 24.6 × 7.8 mm) and `capy_bead_10mm.stl` (14.7 × 21.5 × 7.8 mm).
The bead is the same for everyone. The tag is sealed inside, and each friend writes their own link to it.

**Three colors from a single nozzle** (0.2 mm layers):
1. Brown body → **pause** after Z = **6.2**. Drop the tag in and resume.
2. **Color change** after Z = **6.8** → dark brown or black (sleepy eyes, nostrils, mouth, leaf).
3. **Color change** after Z = **7.2** → orange (top of the yuzu).

Skip steps 2–3 and it still looks cute in one color (cream or matte brown). The details are raised 0.4 mm and the yuzu stands 1.0 mm. Lines are 0.9 mm wide, so use a 0.4 mm nozzle (not 0.6).

The cord hole is 2.8 mm and runs side to side behind the eyes. Regenerate with `python capy_bead.py --cord-d 2.2` and so on.

## The "@" centerpiece bead (friendship bracelet → socials / portfolio)

![@ beads](preview_at_beads.png)

`stl_at_beads/tag10mm` and `tag12mm`: circle, square and heart. The tag is sealed inside, there's a raised `@` on top, and a **2.8 mm cord hole** that fits stretch cord or a few strands of embroidery floss.

| Tag | Circle / square | Heart |
|---|---|---|
| 12 mm (easier to tap) | 16.1 × 16.1 × 7.4 mm | 19.9 × 17.7 × 7.4 mm |
| 10 mm (smaller) | 14.1 × 14.1 × 7.4 mm | 17.2 × 15.3 × 7.4 mm |

**Slicer setup** (0.2 mm layers, 0.4 mm nozzle):
1. **Pause** after the layer ending at **Z = 6.2** (slider at 6.4). Drop the tag in, sticky side down, and resume.
2. **Color change** after the layer ending at **Z = 6.8** (slider at 7.0). Swap filament so the `@` comes out in a second color.

On a Bambu with AMS you can skip step 2 and paint the `@` with the paint tool instead. Step 1 is still a manual pause.

**What pops up:** write a **URL** to the tag, such as your Instagram or LinkedIn profile or your portfolio. Even better, use a link-in-bio page or short link you control, so you can change where it goes later. Lock or password-protect the tag once it's finished, so strangers can't rewrite it.

Other symbols: `python nfc_bead.py --tag-d 12 --styles sealed --symbol "@" --cord-d 2.8 --cover 0.6` (swap `@` for a letter like `K`, `#`, `♥`, and so on).

## Classic beads and flat charms

![Classic bracelet beads](preview_beads_12mm.png)

| File | What it is |
|---|---|
| `stl_beads/tag5mm`, `tag6mm`, `tag10mm`, `tag12mm`, `tag13mm` | Ready-to-slice STLs. 3 shapes (circle, square, heart) × 2 styles (open, sealed) |
| `nfc_bead.py` | The generator. Change tag size, cord hole, thickness and so on, then regenerate |
| `stl_flat_charms/`, `nfc_charm.py`, `preview_flat_charms.png` | First idea: flat dangle charms, connectors and strap sliders. Kept as a bonus |

## 1. Pick a tag

- **Type:** NTAG213 (144 bytes, fine for a URL) or NTAG215/216 (more room, e.g. a contact card). They work with iPhone and Android.
- **Size:** smaller tags read less reliably. **12–13 mm** is the sweet spot for a bead. A 10 mm tag works, but you have to touch the phone's exact NFC spot (top edge on iPhone, middle of the back on most Androids).
- **Tiny 5–6 mm tags** fit a ~10 mm bead (see `preview_beads_6mm.png`). Their antenna is very small, though: expect a read range of only a few mm, and some phones can't read them at all. **Test the bare tag against your phone first.** These beads use a thinner 0.6 mm cover (`--cover 0.6`). Make that 0.4 if reads are flaky.
- **Measure it with calipers** before printing. Stickers are usually 0.3–0.5 mm thick. Epoxy "micro" tags are 1–2 mm, so regenerate with `--tag-t`.

## 2. Pick a style

**Open** (easiest, no pause): a shallow recess on top. Print the bead, stick or glue the tag in, then optionally seal it with a drop of UV resin or clear nail polish. Good for a first test.

**Sealed** (cleanest, tag fully hidden): pause the print and drop the tag in.
1. Slice at **0.2 mm layers** (first layer 0.2 too), so the pause lands on a layer boundary.
2. Add a pause **after the layer ending at Z = 5.4 mm**, which is the first layer that covers the pocket at 5.6 mm.
   - Bambu Studio / OrcaSlicer: move the layer slider to 5.6, right-click → *Add pause*.
   - PrusaSlicer: at layer 5.6, click the "+" → *Add pause print*.
   - Check the preview: the pocket should still be open at the paused layer.
3. When it pauses, peel the sticker backing and press the tag flat into the pocket so the nozzle can't drag it. Then resume.

## 3. Print settings

- PLA or PETG. PETG survives sweat, sun and wear better.
- **Avoid metal-filled, "real metal" or carbon-fiber filaments.** They can block NFC. Silk, matte and glitter PLA are fine.
- On these older classic models, the cord hole is teardrop-shaped, so it prints cleanly with **no supports**. Print the bead flat side down.
- Default hole is **2.2 mm**, which fits 0.8–1.2 mm stretch cord. For thicker cord use `--cord-d 3` (and so on).

## 4. Program the tag

Use a free app like **NFC Tools** (iOS/Android). **Write and test the tag before you embed it**, so a dud tag doesn't waste a print. You can still rewrite it through the plastic later. Only use "lock" when you're 100% done, because it's permanent.

## Regenerating

```
pip install manifold3d numpy
python nfc_bead.py --tag-d 12 --tag-t 0.45 --cord-d 2.4 --shapes heart --styles sealed
```

Run `python nfc_bead.py -h` for all options (wall, cover thickness, minimum height, clearance…).
A sealed bead prints its own pause height in the output, so use that number if you change anything.


## Editing the gallery

Edit `gallery_template.html` or `viewer.js` and run `python3 build_gallery.py` from the repository root. The script checks the referenced STL paths and packs the STL triangles at 0.001 mm precision and embeds the previews from `tiny.json` and `slim.json` along with the local Fredoka and Nunito fonts. Font licences are in [fonts](fonts). Commit the regenerated `bead_gallery.html` alongside your changes.
