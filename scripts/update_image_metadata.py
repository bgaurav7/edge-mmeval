import json, os

metadata_path = "data/test/metadata.jsonl"

with open(metadata_path, "r") as f:
    rows = [json.loads(line) for line in f if line.strip()]

updated, missing = 0, []

for row in rows:
    if row["modality"] == "image" and row["file_name"]:
        path = f"data/test/{row['file_name']}"
        if os.path.exists(path):
            row["status"] = "ready"
            updated += 1
        else:
            missing.append(row["test_id"])

with open(metadata_path, "w") as f:
    for row in rows:
        f.write(json.dumps(row) + "\n")

print(f"Updated {updated} rows → status=ready")
if missing:
    print(f"Still missing: {', '.join(missing)}")
else:
    print("All image files present ✓")
