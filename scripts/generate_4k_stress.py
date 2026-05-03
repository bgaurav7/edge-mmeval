from PIL import Image, ImageDraw
import random, os

img = Image.new("RGB", (3840, 2160), (80, 120, 180))
draw = ImageDraw.Draw(img)
random.seed(42)
for _ in range(80000):
    x = random.randint(0, 3839)
    y = random.randint(0, 2159)
    r = random.randint(1, 4)
    c = (random.randint(60, 200), random.randint(80, 210), random.randint(120, 255))
    draw.ellipse([x-r, y-r, x+r, y+r], fill=c)
draw.text((1920, 1080), "4K MEMORY STRESS TEST", fill=(255, 255, 255),
          anchor="mm", font_size=120)
img.save("data/test/images/IMG-06.jpg", quality=92)

size_mb = os.path.getsize("data/test/images/IMG-06.jpg") / 1024 / 1024
print(f"IMG-06.jpg saved: {size_mb:.1f}MB")
