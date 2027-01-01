#!/usr/bin/env python3
"""Build the 9 vertical-reel picture assets for the QGIS Automation Lab 5-capability reel.

Writes 1200x860 JPEGs into ~/Projects/hermes-vox/assets/ named qgis-<n>-<slug>.jpg.
Run: env -u PYTHONPATH /usr/bin/python3 make_reel_assets.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SITE = Path.home() / "projects/qgis-automation-lab/case-studies"
DEMO = Path.home() / "projects/telecom-gis-demo/out"
OUT = Path.home() / "Projects/hermes-vox/assets"
W, H = 1200, 860

PAPER = (246, 243, 233)
INK = (21, 23, 23)
YELLOW = (255, 220, 40)
RED = (232, 73, 41)

F_BOLD = "/System/Library/Fonts/HelveticaNeue.ttc"
F_MONO = "/System/Library/Fonts/Menlo.ttc"


def font(size, index=1, mono=False):
    return ImageFont.truetype(F_MONO if mono else F_BOLD, size, index=index)


def cover_fill(path, size=(W, H)):
    im = Image.open(path).convert("RGB")
    sw, sh = size
    scale = max(sw / im.width, sh / im.height)
    im = im.resize((int(im.width * scale) + 1, int(im.height * scale) + 1), Image.LANCZOS)
    left = (im.width - sw) // 2
    top = (im.height - sh) // 2
    return im.crop((left, top, left + sw, top + sh))


def canvas(bg=PAPER):
    im = Image.new("RGB", (W, H), bg)
    return im, ImageDraw.Draw(im)


def rule(d, y, x0=80, x1=W - 80, fill=INK, w=3):
    d.line([(x0, y), (x1, y)], fill=fill, width=w)


def save(im, name):
    p = OUT / name
    im.save(p, quality=92)
    return p


def cards():
    # 1 cover — flood-screening result map
    save(cover_fill(SITE / "flood-screening/after.png"), "qgis-01-cover.jpg")

    # 2 vectors + attributes — parcel atlas map
    save(cover_fill(SITE / "parcel-atlas/after.png"), "qgis-02-vectors.jpg")

    # 3 imagery to features — solar suitability (raster-derived) map
    save(cover_fill(SITE / "solar-suitability/after.png"), "qgis-03-imagery.jpg")

    # 4 QA card — defect table from the telecom demo run
    im, d = canvas()
    d.text((80, 70), "QA REGISTER", font=font(34), fill=RED)
    rule(d, 130)
    rows = [
        ("QA-DUPPOLE", "3", "duplicate poles at same coordinate"),
        ("QA-DANGLE", "2", "line ends with no connection"),
        ("QA-ATTR", "2", "missing or invalid attribute"),
        ("QA-SELFINT", "1", "line intersects itself"),
        ("QA-SHORTSEG", "1", "segment shorter than 5 m"),
    ]
    y = 190
    for code, n, why in rows:
        d.text((80, y), code, font=font(40, mono=True), fill=INK)
        d.text((470, y), n, font=font(44, index=1), fill=INK)
        d.text((560, y + 8), why, font=font(30, index=0), fill=(70, 70, 70))
        rule(d, y + 66, fill=(210, 204, 190), w=2)
        y += 92
    d.text((80, y + 20), "9 defects found  ·  6 auto-repaired  ·  3 flagged for review",
           font=font(34), fill=INK)
    save(im, "qgis-04-qa.jpg")

    # 5 metadata card — layer metadata fields
    im, d = canvas(INK)
    d.text((80, 70), "layer metadata, written on the same run", font=font(40), fill=PAPER)
    rule(d, 135, fill=YELLOW)
    fields = [
        ("title", "poles_clean - telecom field survey"),
        ("abstract", "Surveyed poles, cleaned and validated"),
        ("crs", "EPSG:4326 / EPSG:32651"),
        ("lineage", "144 GPS points, 9 defects repaired"),
        ("contact", "QGIS Automation Lab"),
        ("keywords", "qgis, gis, automation, qa"),
    ]
    y = 180
    for k, v in fields:
        d.text((80, y), k, font=font(34, mono=True), fill=YELLOW)
        d.text((330, y), v, font=font(36, index=0), fill=PAPER)
        y += 96
    save(im, "qgis-05-metadata.jpg")

    # 6 formats card
    im, d = canvas()
    d.text((80, 70), "ONE RUN, EVERY FORMAT", font=font(34), fill=RED)
    rule(d, 130)
    chips = ["GeoPackage", "Shapefile", "GeoJSON", "KML", "GPX", "GeoParquet"]
    y = 200
    for i, c in enumerate(chips):
        x = 80 if i % 2 == 0 else 640
        w = 480
        d.rectangle([x, y, x + w, y + 140], fill=INK if i % 2 else PAPER, outline=INK, width=6)
        d.text((x + 40, y + 45), c, font=font(48), fill=PAPER if i % 2 else INK)
        if i % 2 == 1:
            y += 180
    save(im, "qgis-06-formats.jpg")

    # 7 proof numbers card
    im, d = canvas(INK)
    nums = [("144", "GPS points ingested"), ("9", "defects found by QA"), ("6", "repaired automatically")]
    y = 120
    for n, label in nums:
        d.text((90, y), n, font=font(210), fill=YELLOW)
        d.text((560, y + 90), label, font=font(44, index=0), fill=PAPER)
        y += 240
    save(im, "qgis-07-proof.jpg")

    # 8 headless terminal card
    im, d = canvas(INK)
    d.text((80, 60), "headless, from the command line", font=font(36), fill=YELLOW)
    rule(d, 120, fill=YELLOW)
    lines = [
        "$ qgis-pp-cli run native:reprojectlayer \\",
        "      INPUT=poles.gpkg OUTPUT=poles_utm.gpkg \\",
        "      TARGET_CRS=EPSG:32651",
        "$ qgis-pp-cli run native:checkgeometryduplicate \\",
        "      INPUT=poles_utm.gpkg OUTPUT=dupes.gpkg",
        "$ qgis-pp-cli run gdal:polygonize \\",
        "      INPUT=slope.tif BAND=1 OUTPUT=zones.gpkg",
        "$ qgis-pp-cli py script render_map.py",
    ]
    y = 170
    for ln in lines:
        d.text((80, y), ln, font=font(31, mono=True), fill=PAPER)
        y += 66
    d.text((80, y + 30), "every step logged to cli_run_log.json", font=font(30, index=0), fill=YELLOW)
    save(im, "qgis-08-headless.jpg")

    # 9 CTA card
    im, d = canvas(YELLOW)
    d.text((90, 210), "QGIS", font=font(150), fill=INK)
    d.text((90, 360), "Automation", font=font(150), fill=INK)
    d.text((90, 510), "Lab", font=font(150), fill=INK)
    rule(d, 690, x0=90, x1=W - 90, w=5)
    d.text((90, 720), "selrach84.github.io/QGIS-Automation-Lab", font=font(40), fill=INK)
    save(im, "qgis-09-cta.jpg")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    cards()
    print("wrote", len(list(OUT.glob("qgis-*.jpg"))), "assets to", OUT)
