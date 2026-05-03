import json, os

metadata_path = "data/test/metadata.jsonl"

with open(metadata_path, encoding="utf-8") as f:
    rows = [json.loads(l) for l in f if l.strip()]

flipped = []
for row in rows:
    if row["status"] != "pending":
        continue
    if row["modality"] in ("multiturn", "combination"):
        # Check all turn media refs exist using the embedded turns array
        all_media_ok = all(
            os.path.exists(os.path.join("data/test", t["media"]))
            for t in row.get("turns", [])
            if t.get("media")
        )
        if all_media_ok:
            row["status"] = "ready"
            flipped.append(row["test_id"])
        else:
            print(f"  ⚠ {row['test_id']}: media files missing — keeping pending")
    else:
        row["status"] = "ready"
        flipped.append(row["test_id"])

with open(metadata_path, "w", encoding="utf-8") as f:
    for row in rows:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

print(f"Flipped {len(flipped)} rows → status=ready")
print(f"Rows still pending: {sum(1 for r in rows if r['status'] == 'pending')}")
