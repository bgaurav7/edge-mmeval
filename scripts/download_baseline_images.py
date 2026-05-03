import urllib.request
import os
from PIL import Image

os.makedirs("data/test/images", exist_ok=True)

# Unsplash CC0 images — 9 baseline images fetched at 224px width
SOURCES = [
    ("IMG-11", "tench_fish",        "https://images.unsplash.com/photo-1522069169874-c58ec4b76be5?w=224&q=80"),
    ("IMG-12", "church",            "https://images.unsplash.com/photo-1438032005730-c779502df39b?w=224&q=80"),
    ("IMG-13", "parachute",         "https://images.unsplash.com/photo-1504280390367-361c6d9f38f4?w=224&q=80"),
    ("IMG-14", "golf_ball",         "https://images.unsplash.com/photo-1535131749006-b7f58c99034b?w=224&q=80"),
    ("IMG-15", "garbage_truck",     "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=224&q=80"),
    ("IMG-02", "standard",          "https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?w=224&q=80"),
    ("IMG-10", "loop_stress",       "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=224&q=80"),
    ("IMG-03", "extreme_crop_base", "https://images.unsplash.com/photo-1474511320723-9a56873867b5?w=224&q=80"),
    ("IMG-01", "low_light_base",    "https://images.unsplash.com/photo-1508615070457-7baeba4003ab?w=224&q=80"),
]

ok = 0
for img_id, label, url in SOURCES:
    dest = f"data/test/images/{img_id}.jpg"
    if os.path.exists(dest):
        print(f"  — EXISTS  {img_id} ({label})")
        ok += 1
        continue
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            data = r.read()
        with open(dest, "wb") as f:
            f.write(data)
        img = Image.open(dest)
        print(f"  ✓ {img_id} ({label}) — {img.size} {len(data)//1024}KB")
        ok += 1
    except Exception as e:
        print(f"  ✗ {img_id} ({label}) — {e}")

print(f"\n{ok}/{len(SOURCES)} images downloaded")
