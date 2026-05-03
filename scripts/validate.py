import json, os, sys

metadata_path = "data/test/metadata.jsonl"

with open(metadata_path, encoding="utf-8") as f:
    rows = [json.loads(l) for l in f if l.strip()]

print(f"Loaded {len(rows)} rows from metadata.jsonl\n")

REQUIRED_FIELDS  = ["test_id", "modality", "file_name", "prompt",
                    "reference", "reference_variants", "tags", "status"]
VALID_MODALITIES = {
    "image", "audio", "text",
    "multiturn", "combination",
    "structured_output",          # constraint-driven format cases
    "tool_call",                  # function-calling cases
}
VALID_STATUSES   = {"ready", "pending"}

errors   = []
warnings = []
ids_seen = {}

for i, row in enumerate(rows):
    tid = row.get("test_id", f"row_{i}")
    mod = row.get("modality", "")

    ids_seen[tid] = ids_seen.get(tid, 0) + 1

    # Required field check
    # structured_output rows may have file_name=null (text input); prompt always present
    for field in REQUIRED_FIELDS:
        if field == "prompt" and mod in ("multiturn", "combination"):
            continue
        if field == "file_name" and mod in ("structured_output", "tool_call"):
            continue   # file_name is optional (None) for these rows
        if field not in row:
            errors.append(f"{tid}: missing required field '{field}'")

    # Modality check
    if mod not in VALID_MODALITIES:
        errors.append(f"{tid}: unknown modality '{mod}'")

    # Status check
    if row.get("status") not in VALID_STATUSES:
        errors.append(f"{tid}: invalid status '{row.get('status')}'")

    # reference_variants check
    rv = row.get("reference_variants")
    if rv is None:
        errors.append(f"{tid}: missing reference_variants")
    elif not isinstance(rv, list):
        errors.append(f"{tid}: reference_variants must be a list, got {type(rv)}")
    elif len(rv) < 2:
        warnings.append(f"{tid}: only {len(rv)} reference_variant — add at least 2")

    # Prompt check — skip for multiturn/combination (they use turns instead)
    if tid not in ("TXT-08", "TXT-008") and mod not in ("multiturn", "combination", "tool_call") \
            and not row.get("prompt", "").strip():
        warnings.append(f"{tid}: empty prompt (only TXT-08 is allowed to have empty prompt)")

    # File existence check for single-turn image/audio rows
    fn = row.get("file_name")
    if mod in ("image", "audio"):
        if not fn:
            errors.append(f"{tid}: '{mod}' modality requires file_name")
        else:
            full_path = os.path.join("data/test", fn)
            if not os.path.exists(full_path):
                errors.append(f"{tid}: file not found → {full_path}")

    # multiturn/combination: warn if primary file_name is set but missing
    if mod in ("multiturn", "combination"):
        if fn and not os.path.exists(os.path.join("data/test", fn)):
            warnings.append(f"{tid}: primary file_name not found → data/test/{fn}")

    # ── Tool call specific checks ──────────────────────────────────────────
    if mod == "tool_call":
        if "tools" not in row or not row["tools"]:
            errors.append(f"{tid}: tool_call row missing 'tools'")
        if "reference_tool" not in row:
            errors.append(f"{tid}: tool_call row missing 'reference_tool'")
        if fn:
            full = os.path.join("data/test", fn)
            if not os.path.exists(full):
                errors.append(f"{tid}: file not found → {full}")

    # ── Structured output specific checks ─────────────────────────────────────
    if mod == "structured_output":
        if "constraint_type" not in row:
            errors.append(f"{tid}: structured_output row missing 'constraint_type'")
        elif row["constraint_type"] not in ("JSON_SCHEMA", "REGEX", "GRAMMAR"):
            errors.append(f"{tid}: unknown constraint_type '{row['constraint_type']}'")

        if "constraint" not in row or not row["constraint"]:
            errors.append(f"{tid}: structured_output row missing 'constraint'")

        if "input_modality" not in row:
            errors.append(f"{tid}: structured_output row missing 'input_modality'")

        ct = row.get("constraint_type")
        if ct == "JSON_SCHEMA":
            try:
                json.loads(row["constraint"])
            except Exception:
                errors.append(f"{tid}: constraint is not valid JSON for JSON_SCHEMA")

        elif ct == "REGEX":
            import re as _re
            try:
                _re.compile(row["constraint"])
            except Exception as e:
                errors.append(f"{tid}: invalid regex — {e}")

        # File check uses input_modality for structured_output rows
        input_mod = row.get("input_modality", "text")
        if input_mod in ("image", "audio") and fn:
            full_path = os.path.join("data/test", fn)
            if not os.path.exists(full_path):
                errors.append(f"{tid}: input file not found → {full_path}")
        elif input_mod == "text" and fn:
            warnings.append(f"{tid}: text input_modality but has file_name set")

# Duplicate ID check
for tid, count in ids_seen.items():
    if count > 1:
        errors.append(f"{tid}: duplicate test_id appears {count} times")

# Turn-level media reference check — reads embedded turns directly from metadata.jsonl
print("Checking turn-level media references...")
for row in rows:
    if row.get("modality") not in ("multiturn", "combination"):
        continue
    tid = row["test_id"]
    for turn in row.get("turns", []):
        media = turn.get("media")
        if media:
            full = os.path.join("data/test", media)
            if not os.path.exists(full):
                errors.append(f"{tid} turn {turn['turn']}: media not found → {full}")

# Print results
print()
if errors:
    print(f"✗  {len(errors)} ERROR(S) found:")
    for e in errors:
        print(f"   ✗ {e}")
else:
    print("✓  No errors found")

if warnings:
    print(f"\n⚠  {len(warnings)} WARNING(S):")
    for w in warnings:
        print(f"   ⚠ {w}")
else:
    print("✓  No warnings")

# Summary by modality
by_mod = {}
for r in rows:
    by_mod.setdefault(r["modality"], {"ready": 0, "pending": 0, "error": 0})
    by_mod[r["modality"]][r.get("status", "error")] += 1

print(f"\n{'Modality':<18} {'Ready':>6} {'Pending':>8} {'Total':>7}")
print("─" * 42)
for mod in ["image", "audio", "text", "multiturn", "combination", "structured_output", "tool_call"]:
    if mod not in by_mod:
        continue
    r = by_mod[mod].get("ready", 0)
    p = by_mod[mod].get("pending", 0)
    print(f"  {mod:<16} {r:>6} {p:>8} {r+p:>7}")
print("─" * 42)
total = len(rows)
ready = sum(v.get("ready", 0) for v in by_mod.values())
print(f"  {'TOTAL':<16} {ready:>6} {total-ready:>8} {total:>7}")

if errors:
    print(f"\n✗ Validation FAILED — fix {len(errors)} error(s) before proceeding")
    sys.exit(1)
else:
    print("\n✓ Validation PASSED")
    sys.exit(0)
