"""
Unified image collection script for EdgeMMEval.

Run from EdgeMMEval/ folder:
    python3 scripts/collect_all_images.py

Produces 34 image files in data/test/images/:
  IMG-001..015  baseline + edge-case originals (PIL shapes + Unsplash photos)
  IMG-016..028  gap / adversarial cases
  IMG-029..034  remaining gap cases (overexposed, watermark, collage, QR, meme, nighttime)
"""
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import urllib.request, os, math

os.makedirs("data/test/images", exist_ok=True)
IMG = "data/test/images"
H   = {"User-Agent": "Mozilla/5.0 EdgeMMEval/1.0"}


def download(url, dest, label):
    if os.path.exists(dest):
        print(f"  — exists  {label}")
        return True
    try:
        req = urllib.request.Request(url, headers=H)
        with urllib.request.urlopen(req, timeout=15) as r:
            data = r.read()
        if len(data) < 10000:
            print(f"  ⚠ too small ({len(data)//1024}KB)  {label}")
            return False
        with open(dest, "wb") as f:
            f.write(data)
        print(f"  ✓ {label}  {Image.open(dest).size}  {len(data)//1024}KB")
        return True
    except Exception as e:
        print(f"  ✗ {label}: {e}")
        return False


def star_points(cx, cy, r_outer, r_inner, n=5):
    pts = []
    for i in range(n * 2):
        a = math.pi * i / n - math.pi / 2
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


S = (224, 224)

# ── IMG-001..015 baseline + edge-case originals ──────────────────────────────
print("=== IMG-001..015 baseline images ===")

# IMG-001: Red circle on dark background (low light test)
img = Image.new("RGB", S, (18, 18, 25))
draw = ImageDraw.Draw(img)
draw.ellipse([44, 44, 180, 180], fill=(180, 35, 35))
img.save(f"{IMG}/IMG-001.jpg", quality=90)
print("✓ IMG-001 — red circle (low light)")

# IMG-002: Blue square on grey background
img = Image.new("RGB", S, (200, 200, 200))
draw = ImageDraw.Draw(img)
draw.rectangle([50, 50, 174, 174], fill=(25, 75, 200))
img.save(f"{IMG}/IMG-002.jpg", quality=90)
print("✓ IMG-002 — blue square")

# IMG-003: Green triangle (extreme crop — shape bleeds off edge)
img = Image.new("RGB", (224, 224), (235, 235, 235))
draw = ImageDraw.Draw(img)
draw.polygon([(112, 20), (20, 204), (204, 204)], fill=(45, 160, 45))
img = img.crop((0, 0, 134, 134)).resize((224, 224), Image.LANCZOS)
img.save(f"{IMG}/IMG-003.jpg", quality=90)
print("✓ IMG-003 — green triangle (extreme crop)")

# IMG-004: Two yellow stars side by side (two similar objects)
img = Image.new("RGB", S, (230, 230, 230))
draw = ImageDraw.Draw(img)
draw.polygon(star_points(72,  112, 50, 22), fill=(240, 200, 20))
draw.polygon(star_points(158, 112, 38, 16), fill=(235, 195, 15))
img.save(f"{IMG}/IMG-004.jpg", quality=90)
print("✓ IMG-004 — two yellow stars")

# IMG-005: OCR test — white bg, blue rect, HELLO text
img = Image.new("RGB", S, (255, 255, 255))
draw = ImageDraw.Draw(img)
draw.rectangle([20, 80, 204, 144], fill=(30, 100, 200))
draw.text((112, 112), "HELLO", fill=(255, 255, 255), anchor="mm", font_size=40)
img.save(f"{IMG}/IMG-005.jpg", quality=90)
print("✓ IMG-005 — HELLO (OCR)")

# IMG-006: Mountain landscape 3840×2160 (4K memory stress)
if not download(
    "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=3840&q=95",
    f"{IMG}/IMG-006.jpg", "4K mountain landscape"
):
    img_4k = Image.new("RGB", (3840, 2160), (80, 120, 180))
    draw = ImageDraw.Draw(img_4k)
    draw.ellipse([800, 400, 3040, 1760], fill=(255, 200, 50))
    img_4k.save(f"{IMG}/IMG-006.jpg", quality=92)
    print("✓ IMG-006 — 4K fallback (generated)")

# IMG-007: Tiny 64×64 red circle thumbnail
img = Image.new("RGB", S, (220, 220, 220))
draw = ImageDraw.Draw(img)
draw.ellipse([44, 44, 180, 180], fill=(200, 60, 60))
img.resize((64, 64), Image.LANCZOS).save(f"{IMG}/IMG-007.jpg")
print("✓ IMG-007 — tiny 64×64")

# IMG-008: Settings-style UI screenshot (dark header + list)
img = Image.new("RGB", S, (245, 245, 245))
draw = ImageDraw.Draw(img)
draw.rectangle([0, 0, 224, 32], fill=(40, 40, 40))
draw.text((112, 16), "Settings", fill=(255, 255, 255), anchor="mm", font_size=13)
for i, item in enumerate(["Wi-Fi", "Bluetooth", "Display", "Notifications", "Privacy"]):
    y0 = 40 + i * 36
    draw.rectangle([8, y0, 216, y0 + 30],
                   fill=(220, 230, 255) if i == 0 else (255, 255, 255),
                   outline=(210, 210, 210))
    draw.text((18, y0 + 15), item, fill=(30, 30, 30), anchor="lm", font_size=12)
img.save(f"{IMG}/IMG-008.png")
print("✓ IMG-008 — UI screenshot")

# IMG-009: All-white blank image (hallucination test)
Image.new("RGB", S, (255, 255, 255)).save(f"{IMG}/IMG-009.png")
print("✓ IMG-009 — blank white")

# IMG-010: Outdoor mountain scene (loop stress)
download(
    "https://images.unsplash.com/photo-1454496522488-7a8e488e8606?w=320&q=85",
    f"{IMG}/IMG-010.jpg", "outdoor scene (loop stress)"
)

# IMG-011: Tench fish (Imagenette class)
download(
    "https://images.unsplash.com/photo-1544552866-d3ed42536cfd?w=320&q=85",
    f"{IMG}/IMG-011.jpg", "tench fish (imagenette)"
)

# IMG-012: Church building with tower + steeple (Imagenette class)
download(
    "https://images.unsplash.com/photo-1438032005730-c779502df39b?w=320&q=85",
    f"{IMG}/IMG-012.jpg", "church building (imagenette)"
)

# IMG-013: Person with parachute in sky (Imagenette class)
download(
    "https://images.unsplash.com/photo-1521673252667-e05da380b252?w=320&q=85",
    f"{IMG}/IMG-013.jpg", "parachute (imagenette)"
)

# IMG-014: Golf ball on grass (Imagenette class)
download(
    "https://images.unsplash.com/photo-1535131749006-b7f58c99034b?w=320&q=85",
    f"{IMG}/IMG-014.jpg", "golf ball (imagenette)"
)

# IMG-015: Garbage truck side view (PIL — Unsplash unreliable for this class)
img = Image.new("RGB", S, (160, 185, 160))
draw = ImageDraw.Draw(img)
# Road
draw.rectangle([0, 175, 224, 224], fill=(70, 70, 75))
draw.rectangle([0, 190, 224, 196], fill=(220, 195, 45))
# Truck body (dark green)
draw.rectangle([12, 82, 168, 175], fill=(35, 80, 38))
# Cab
draw.rectangle([168, 95, 212, 175], fill=(40, 90, 43))
draw.rectangle([172, 100, 208, 135], fill=(100, 170, 210))
draw.line([(178, 101), (178, 130)], fill=(25, 55, 28), width=2)
# Compactor rear panel + loading slot
draw.rectangle([16, 88,  88, 173], fill=(32, 72, 35))
draw.rectangle([22, 95,  82, 120], fill=(27, 60, 30))
draw.rectangle([16, 142, 88, 156], fill=(18, 42, 20))
# Body ribs
for rx in [95, 110, 125]:
    draw.line([(rx, 88), (rx, 172)], fill=(30, 68, 33), width=2)
# Wheels
for wx, wy in [(55, 164), (168, 164)]:
    draw.ellipse([wx-22, wy-20, wx+22, wy+20], fill=(20, 20, 20))
    draw.ellipse([wx-13, wy-12, wx+13, wy+12], fill=(70, 70, 72))
    draw.ellipse([wx-4,  wy-4,  wx+4,  wy+4],  fill=(45, 45, 47))
# Exhaust stack
draw.rectangle([183, 62, 190, 100], fill=(60, 60, 60))
draw.ellipse([181, 58, 192, 68],    fill=(50, 50, 50))
img.save(f"{IMG}/IMG-015.jpg", quality=92)
print("✓ IMG-015 — garbage truck (PIL)")

# ── IMG-016..028 gap / adversarial images ────────────────────────────────────
print("\n=== Generating gap images (IMG-016..028) ===")

# IMG-016: Motion blur
if os.path.exists(f"{IMG}/IMG-001.jpg"):
    Image.open(f"{IMG}/IMG-001.jpg").filter(
        ImageFilter.GaussianBlur(radius=4)).save(f"{IMG}/IMG-016.jpg")
    print("  ✓ IMG-016 — motion blur (radius=4)")

# IMG-017: All-black
Image.new("RGB", (224, 224), (0, 0, 0)).save(f"{IMG}/IMG-017.jpg")
print("  ✓ IMG-017 — all-black")

# IMG-018: Blue square rotated 180° (PIL — tests shape invariance under rotation)
_img = Image.new("RGB", (224, 224), (200, 200, 200))
ImageDraw.Draw(_img).rectangle([50, 50, 174, 174], fill=(25, 75, 200))
_img.rotate(180).save(f"{IMG}/IMG-018.jpg", quality=90)
print("  ✓ IMG-018 — blue square rotated 180°")

# IMG-019: Heavy JPEG compression quality=3
if os.path.exists(f"{IMG}/IMG-010.jpg"):
    Image.open(f"{IMG}/IMG-010.jpg").save(f"{IMG}/IMG-019.jpg", quality=3)
    size = os.path.getsize(f"{IMG}/IMG-019.jpg")
    print(f"  ✓ IMG-019 — heavy JPEG compression quality=3 ({size} bytes)")

# IMG-020: Real receipt from samples/v2
receipt_src = "samples/v2/real-receipt.webp"
if os.path.exists(receipt_src):
    Image.open(receipt_src).convert("RGB").resize((224, 224), Image.LANCZOS) \
        .save(f"{IMG}/IMG-020.jpg", "JPEG", quality=85)
    print("  ✓ IMG-020 — real receipt resized to 224×224 JPEG")
else:
    print("  ⚠ IMG-020 — missing samples/v2/real-receipt.webp")

# IMG-021: Extreme aspect ratio (wide banner 448×50)
if os.path.exists(f"{IMG}/IMG-002.jpg"):
    base = Image.open(f"{IMG}/IMG-002.jpg")
    w, h = base.size
    base.crop((0, h // 4, w, 3 * h // 4)).resize((448, 50), Image.LANCZOS) \
        .save(f"{IMG}/IMG-021.jpg")
    print("  ✓ IMG-021 — extreme aspect ratio 448×50")

# IMG-022: Bar chart — Thu=61 is highest
fig, ax = plt.subplots(figsize=(3, 2.5), dpi=80)
ax.bar(['Mon', 'Tue', 'Wed', 'Thu', 'Fri'], [23, 45, 38, 61, 42],
       color=['#5B8CDB', '#E07B54', '#5BC48C', '#C45BD4', '#DBB45B'])
ax.set_title('Daily Requests', fontsize=10)
ax.set_ylabel('Count', fontsize=8)
ax.tick_params(labelsize=7)
plt.tight_layout()
plt.savefig(f"{IMG}/IMG-022.png", dpi=80)
plt.close()
print("  ✓ IMG-022 — bar chart (Thu=61 highest)")

# IMG-023: High-contrast नमस्ते + romanised label
img = Image.new("RGB", (224, 224), (255, 255, 255))
draw = ImageDraw.Draw(img)
draw.rectangle([10, 70, 214, 154], fill=(20, 40, 120))
draw.text((112, 112), "नमस्ते", fill=(255, 255, 255), anchor="mm", font_size=48)
draw.text((112, 180), "Namaste",  fill=(80, 80, 80),   anchor="mm", font_size=16)
img.save(f"{IMG}/IMG-023.png")
print("  ✓ IMG-023 — Hindi text नमस्ते (high contrast)")

# IMG-024: Transparent RGBA PNG
img = Image.new("RGBA", (224, 224), (0, 0, 0, 0))
ImageDraw.Draw(img).ellipse([40, 40, 184, 184], fill=(255, 80, 80, 200))
img.save(f"{IMG}/IMG-024.png")
print("  ✓ IMG-024 — transparent RGBA PNG")

# IMG-025: Multiple faces (Unsplash group photo)
download(
    "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?w=224&q=80",
    f"{IMG}/IMG-025.jpg", "group people"
)

# IMG-026, IMG-027, IMG-028: Sequential frames (circle moves left→center→right)
for i, x_offset in enumerate([30, 80, 130], start=1):
    frame = Image.new("RGB", (224, 224), (240, 240, 240))
    draw = ImageDraw.Draw(frame)
    draw.ellipse([x_offset, 72, x_offset + 80, 152], fill=(255, 80, 80))
    draw.text((112, 200), f"Frame {i}", fill=(100, 100, 100),
              anchor="mm", font_size=13)
    frame.save(f"{IMG}/IMG-{25+i:03d}.jpg")
    print(f"  ✓ IMG-{25+i:03d} — sequential frame {i}")

# ── IMG-029..034 remaining gap images ────────────────────────────────────────
print("\n=== Generating remaining gap images (IMG-029..034) ===")

# IMG-029: Overexposed / washed-out (brightness 2.5×)
if os.path.exists(f"{IMG}/IMG-001.jpg"):
    ImageEnhance.Brightness(Image.open(f"{IMG}/IMG-001.jpg")).enhance(2.5) \
        .save(f"{IMG}/IMG-029.jpg")
    print("  ✓ IMG-029 — overexposed brightness 2.5x")

# IMG-030: Watermark overlay (semi-transparent SAMPLE text)
if os.path.exists(f"{IMG}/IMG-001.jpg"):
    img = Image.open(f"{IMG}/IMG-001.jpg").convert("RGBA")
    watermark = Image.new("RGBA", img.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(watermark)
    wd.text((25, 95), "SAMPLE", fill=(255, 255, 255, 80), font_size=28)
    img.alpha_composite(watermark)
    img.convert("RGB").save(f"{IMG}/IMG-030.jpg")
    print("  ✓ IMG-030 — watermark overlay (30% opacity)")

# IMG-031: 2×2 collage grid (circle / HELLO / blank / black)
grid = Image.new("RGB", (448, 448), (210, 210, 210))
grid_sources = [
    (f"{IMG}/IMG-001.jpg", (0, 0)),      # top-left:     red circle
    (f"{IMG}/IMG-005.jpg", (224, 0)),    # top-right:    HELLO text
    (f"{IMG}/IMG-009.png", (0, 224)),    # bottom-left:  blank white
    (f"{IMG}/IMG-017.jpg", (224, 224)),  # bottom-right: all black
]
for src_path, pos in grid_sources:
    if os.path.exists(src_path):
        tile = Image.open(src_path).convert("RGB").resize((224, 224), Image.LANCZOS)
        grid.paste(tile, pos)
grid.save(f"{IMG}/IMG-031.jpg")
print("  ✓ IMG-031 — 2×2 collage grid (circle/HELLO/blank/black)")

# IMG-032: QR code encoding "hello"
try:
    import qrcode
    qr = qrcode.QRCode(version=1, box_size=8, border=2)
    qr.add_data("hello")
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white")
    qr_img.save(f"{IMG}/IMG-032.png")
    print("  ✓ IMG-032 — QR code (encodes 'hello')")
except ImportError:
    img = Image.new("RGB", (200, 200), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    for x in range(0, 200, 20):
        for y in range(0, 200, 20):
            if (x // 20 + y // 20) % 2 == 0:
                draw.rectangle([x, y, x + 18, y + 18], fill=(0, 0, 0))
    img.save(f"{IMG}/IMG-032.png")
    print("  ⚠ IMG-032 — QR fallback pattern (pip install qrcode for real QR)")

# IMG-033: Meme with caption bar
if os.path.exists(f"{IMG}/IMG-001.jpg"):
    meme = Image.open(f"{IMG}/IMG-001.jpg").copy()
    md = ImageDraw.Draw(meme)
    md.rectangle([0, 185, 224, 224], fill=(0, 0, 0))
    md.text((112, 204), "When the circle is too red", fill=(255, 255, 255),
            anchor="mm", font_size=11)
    meme.save(f"{IMG}/IMG-033.jpg")
    print("  ✓ IMG-033 — meme with text caption")

# IMG-034: Nighttime city (Unsplash download, fallback to generated)
if not download(
    "https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?w=224&q=80",
    f"{IMG}/IMG-034.jpg",
    "nighttime city",
):
    img = Image.new("RGB", (224, 224), (15, 15, 30))
    draw = ImageDraw.Draw(img)
    for x, y, c in [(60, 120, (255, 200, 50)), (100, 80, (200, 150, 255)),
                    (150, 110, (255, 180, 80)), (80, 150, (150, 255, 200)),
                    (170, 90, (255, 100, 100))]:
        for r in range(8, 0, -2):
            draw.ellipse([x - r, y - r, x + r, y + r], fill=c)
    img.save(f"{IMG}/IMG-034.jpg")
    print("  ✓ IMG-034 — nighttime fallback (coloured light dots on dark)")

# ── Final check ───────────────────────────────────────────────────────────────
missing = []
for i in range(1, 35):
    for ext in ("jpg", "png"):
        if os.path.exists(f"{IMG}/IMG-{i:03d}.{ext}"):
            break
    else:
        missing.append(f"IMG-{i:03d}")

files = sorted(f for f in os.listdir(IMG) if f.startswith("IMG-"))
print(f"\nTotal image files: {len(files)} (expected 34)")
if missing:
    print(f"⚠ Missing: {missing}")
else:
    print("✓ All 34 image files present")
