from PIL import Image, ImageDraw, ImageEnhance
import os

os.makedirs("data/test/images", exist_ok=True)

# ── IMG-01: Low-light ─────────────────────────────────────────────────────
base = Image.open("data/test/images/IMG-01.jpg")
dark = ImageEnhance.Brightness(base).enhance(0.15)
dark.save("data/test/images/IMG-01.jpg")
print("  ✓ IMG-01 — low-light (brightness 15%)")

# ── IMG-02: Rotated 180° ──────────────────────────────────────────────────
base = Image.open("data/test/images/IMG-02.jpg")
base.rotate(180).save("data/test/images/IMG-02.jpg")
print("  ✓ IMG-02 — rotated 180°")

# ── IMG-03: Extreme crop ──────────────────────────────────────────────────
base = Image.open("data/test/images/IMG-03.jpg")
w, h = base.size
cropped = base.crop((0, 0, w // 4, h // 4)).resize((224, 224), Image.LANCZOS)
cropped.save("data/test/images/IMG-03.jpg")
print("  ✓ IMG-03 — extreme crop (top-left quarter → 224x224)")

# ── IMG-04: Two similar objects ───────────────────────────────────────────
img = Image.new("RGB", (224, 224), (200, 220, 200))
draw = ImageDraw.Draw(img)
draw.ellipse([15, 60, 100, 145], fill=(180, 140, 100), outline=(100, 80, 60), width=2)
draw.text((57, 155), "cat", fill=(80, 60, 40), anchor="mm", font_size=12)
draw.ellipse([120, 60, 205, 145], fill=(160, 120, 80), outline=(100, 80, 60), width=2)
draw.text((162, 155), "dog", fill=(80, 60, 40), anchor="mm", font_size=12)
img.save("data/test/images/IMG-04.jpg")
print("  ✓ IMG-04 — two similar objects (cat + dog)")

# ── IMG-05: OCR text ──────────────────────────────────────────────────────
img = Image.new("RGB", (224, 224), (255, 255, 255))
draw = ImageDraw.Draw(img)
draw.rectangle([20, 80, 204, 144], fill=(30, 100, 200))
draw.text((112, 112), "HELLO", fill=(255, 255, 255), anchor="mm", font_size=40)
img.save("data/test/images/IMG-05.png")
print("  ✓ IMG-05 — OCR text (HELLO on blue background)")

# ── IMG-07: Tiny 64x64 thumbnail ─────────────────────────────────────────
base = Image.open("data/test/images/IMG-11.jpg")
base.resize((64, 64), Image.LANCZOS).save("data/test/images/IMG-07.jpg")
print("  ✓ IMG-07 — tiny thumbnail (64x64)")

# ── IMG-08: Screenshot / UI ───────────────────────────────────────────────
img = Image.new("RGB", (224, 224), (245, 245, 245))
draw = ImageDraw.Draw(img)
draw.rectangle([0, 0, 224, 28], fill=(40, 40, 40))
draw.text((112, 14), "Settings", fill=(255, 255, 255), anchor="mm", font_size=13)
items = ["Wi-Fi", "Bluetooth", "Display", "Notifications", "Privacy"]
for i, item in enumerate(items):
    y0 = 36 + i * 34
    fill = (220, 230, 255) if i == 0 else (255, 255, 255)
    draw.rectangle([8, y0, 216, y0 + 28], fill=fill, outline=(210, 210, 210))
    draw.text((18, y0 + 14), item, fill=(30, 30, 30), anchor="lm", font_size=12)
img.save("data/test/images/IMG-08.png")
print("  ✓ IMG-08 — screenshot / UI (Settings menu)")

# ── IMG-09: Blank white ───────────────────────────────────────────────────
Image.new("RGB", (224, 224), (255, 255, 255)).save("data/test/images/IMG-09.png")
print("  ✓ IMG-09 — blank white (hallucination test)")

print("\nAll edge case images generated.")
