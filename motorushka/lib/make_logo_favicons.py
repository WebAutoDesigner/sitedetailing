"""
One-shot image pipeline for Motorushka:
  1) Strip black background from source PNG  -> transparent
  2) Header logo (with MOTORUSHKA caption)   -> images/logo.png
  3) Favicon set (matryoshka only, no caption, no bg) ->
       public/favicon-16x16.png
       public/favicon-32x32.png
       public/favicon-96x96.png
       public/favicon-192x192.png
       public/favicon-512x512.png
       public/apple-touch-icon.png (180x180, white bg — iOS quirk)
       public/favicon.ico (16+32+48 multi-size)
"""
from PIL import Image
from pathlib import Path

SRC = Path(r"C:/Users/хост/Pictures/Screenshot_4.png")
ROOT = Path(__file__).parent.parent
IMG_DIR = ROOT / "images"
PUB_DIR = ROOT / "public"
PUB_DIR.mkdir(exist_ok=True)
IMG_DIR.mkdir(exist_ok=True)

# ── 1. Load + strip black bg ─────────────────────────────────────────────────
im = Image.open(SRC).convert("RGBA")
print(f"source: {im.size}, mode={im.mode}")

# Black-to-transparent: pixels darker than threshold become alpha=0.
# Threshold conservative so matryoshka's dark outline survives.
BLACK_THR = 18  # max of R,G,B must be > BLACK_THR to be kept opaque
pixels = im.load()
W, H = im.size
removed = 0
for y in range(H):
    for x in range(W):
        r, g, b, a = pixels[x, y]
        if r <= BLACK_THR and g <= BLACK_THR and b <= BLACK_THR:
            pixels[x, y] = (0, 0, 0, 0)
            removed += 1
print(f"removed {removed} black px ({removed*100/(W*H):.1f}% of image)")

# Crop to tight bbox after bg removal
bbox = im.getbbox()
im_full = im.crop(bbox)
print(f"after crop full: {im_full.size}")

# ── 2. Header logo (with caption) ────────────────────────────────────────────
# Save the full cropped image as logo.png. Header CSS scales it to 134x96.
im_full.save(IMG_DIR / "logo.png", "PNG", optimize=True)
print(f"wrote {IMG_DIR/'logo.png'} ({(IMG_DIR/'logo.png').stat().st_size//1024} KB)")

# ── 3. Favicon (matryoshka only) ─────────────────────────────────────────────
# Find where the red caption plate starts (scan bottom-up) and crop above it.
# Red plate = pixel dominated by red channel (R > 160, G < 90, B < 90).
W2, H2 = im_full.size
px = im_full.load()

def red_row_ratio(y):
    # Count pixels that are clearly "red plate" — strong red, low green/blue.
    # Whites (caption letters) and transparent pixels are ignored.
    n_red = 0; n_sampled = 0
    for x in range(W2):
        r, g, b, a = px[x, y]
        if a < 30: continue
        n_sampled += 1
        if r > 140 and g < 110 and b < 110 and (r - max(g, b)) > 40:
            n_red += 1
    return (n_red / n_sampled) if n_sampled else 0

# Diagnostic: red ratio for every 20th row
print("red-ratio per row (every 20px):")
for y in range(0, H2, 20):
    print(f"  y={y:3d}: {red_row_ratio(y):.2f}")

# Plate detection:
#   - Matryoshka itself has red clothing parts → can't use threshold on full image
#   - Strategy: scan only the BOTTOM HALF, find first row with red_ratio >= 0.7
#     (a row that's almost solidly red = the plate, not random red dress patches),
#     then walk UP from there while ratio stays > 0.3 to find the plate's top edge.
plate_anchor = H2
for y in range(H2 // 2, H2):
    if red_row_ratio(y) >= 0.70:
        plate_anchor = y
        break
plate_top = plate_anchor
while plate_top > 0 and red_row_ratio(plate_top - 1) > 0.30:
    plate_top -= 1

print(f"plate anchor (first >=0.70 in bottom half): y={plate_anchor}, top edge after walk-up: y={plate_top}")
caption_top = plate_top

# Crop matryoshka = everything from top to (caption_top - small gap)
# Add a tiny safety margin upward so we don't catch the top of the plate
matryoshka = im_full.crop((0, 0, W2, max(1, caption_top - 4)))
# Re-tight after removing plate
bb2 = matryoshka.getbbox()
matryoshka = matryoshka.crop(bb2)
print(f"matryoshka size after tight crop: {matryoshka.size}")

# Pad to square (centered) so favicon doesn't squish
mw, mh = matryoshka.size
side = max(mw, mh)
sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
sq.paste(matryoshka, ((side - mw)//2, (side - mh)//2), matryoshka)

# Generate all favicon sizes (transparent bg)
for sz in (16, 32, 96, 192, 512):
    resized = sq.resize((sz, sz), Image.Resampling.LANCZOS)
    out = PUB_DIR / f"favicon-{sz}x{sz}.png"
    resized.save(out, "PNG", optimize=True)
    print(f"wrote {out.name} ({out.stat().st_size//1024 or '<1'} KB)")

# apple-touch-icon 180x180 — iOS doesn't like transparency, give white bg
apple = Image.new("RGBA", (180, 180), (255, 255, 255, 255))
shrunk = sq.resize((180, 180), Image.Resampling.LANCZOS)
apple.paste(shrunk, (0, 0), shrunk)
apple.convert("RGB").save(PUB_DIR / "apple-touch-icon.png", "PNG", optimize=True)
print(f"wrote apple-touch-icon.png")

# favicon.ico — multi-size (16, 32, 48) so OS/browser picks the right one
ico_sizes = [(16, 16), (32, 32), (48, 48)]
sq.save(PUB_DIR / "favicon.ico", format="ICO", sizes=ico_sizes)
print(f"wrote favicon.ico ({(PUB_DIR/'favicon.ico').stat().st_size//1024 or '<1'} KB, sizes={ico_sizes})")

print("\nDONE")
