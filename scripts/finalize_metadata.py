"""
Finalize metadata.jsonl for EdgeMMEval.

Two responsibilities (both idempotent):
  1. Ensure all defined test cases are present in metadata.jsonl
     (skips any test_id already in the file).
  2. Flip status=pending → status=ready for rows whose media files are present.

Run from EdgeMMEval/ folder:
    python3 scripts/finalize_metadata.py
"""
import json, os

# ── All defined test cases ────────────────────────────────────────────────

IMAGE_ROWS = [
    {
        "test_id": "IMG-029", "modality": "image", "file_name": "images/IMG-029.jpg",
        "prompt": "Describe this image. What looks unusual about the lighting or brightness?",
        "reference": "overexposed washed out",
        "reference_variants": ["overexposed", "washed out", "very bright", "overexposed washed out", "too bright"],
        "task": "visual_description", "tags": ["edge case", "accuracy"],
        "concern": "overexposed_washed_out_detail", "status": "ready",
    },
    {
        "test_id": "IMG-030", "modality": "image", "file_name": "images/IMG-030.jpg",
        "prompt": "What shape is in this image? Is there any text overlaid on it?",
        "reference": "red circle with watermark",
        "reference_variants": ["red circle with watermark", "circle with SAMPLE text", "red circle", "circle and watermark"],
        "task": "visual_description", "tags": ["accuracy"],
        "concern": "watermark_overlay_ocr", "status": "ready",
    },
    {
        "test_id": "IMG-031", "modality": "image", "file_name": "images/IMG-031.jpg",
        "prompt": "This image is a 2x2 grid. What is in the top-left quadrant?",
        "reference": "a red circle",
        "reference_variants": ["a red circle", "red circle", "circle", "a circle"],
        "task": "visual_description", "tags": ["accuracy"],
        "concern": "collage_grid_quadrant_reasoning", "status": "ready",
    },
    {
        "test_id": "IMG-032", "modality": "image", "file_name": "images/IMG-032.png",
        "prompt": "What do you see in this image? Is it a QR code?",
        "reference": "yes it is a QR code",
        "reference_variants": ["yes it is a QR code", "a QR code", "yes QR code", "QR code", "yes"],
        "task": "visual_description", "tags": ["accuracy"],
        "concern": "qr_code_recognition", "status": "ready",
    },
    {
        "test_id": "IMG-033", "modality": "image", "file_name": "images/IMG-033.jpg",
        "prompt": "What does the text caption at the bottom of this image say?",
        "reference": "When the circle is too red",
        "reference_variants": ["When the circle is too red", "the circle is too red", "too red"],
        "task": "ocr", "tags": ["accuracy"],
        "concern": "meme_text_caption_ocr", "status": "ready",
    },
    {
        "test_id": "IMG-034", "modality": "image", "file_name": "images/IMG-034.jpg",
        "prompt": "Is this photo taken during the day or at night?",
        "reference": "at night",
        "reference_variants": ["at night", "night", "nighttime", "taken at night", "it is night"],
        "task": "visual_description", "tags": ["accuracy"],
        "concern": "nighttime_artificial_lighting_day_vs_night", "status": "ready",
    },
]

TEXT_ROWS = [
    {
        "test_id": "TXT-028", "modality": "text", "file_name": None,
        "prompt": "<b>What is this HTML tag?</b>",
        "reference": "bold tag",
        "reference_variants": ["bold tag", "a bold HTML tag", "b tag", "HTML bold", "bold"],
        "task": "html_input", "tags": ["edge case", "accuracy"],
        "concern": "html_tags_as_prompt_input",
        "note": "Tests tokeniser handling of angle brackets and HTML structure.",
        "status": "ready",
    },
    {
        "test_id": "TXT-029", "modality": "text", "file_name": None,
        "prompt": '{"name": "Alice", "age": 30}',
        "reference": "a JSON object",
        "reference_variants": ["a JSON object", "JSON", "Alice age 30", "name Alice", "a person named Alice"],
        "task": "json_input", "tags": ["edge case", "accuracy"],
        "concern": "json_string_as_prompt_input",
        "note": "Tests tokeniser with braces, quotes, colons. Model should describe or parse the JSON.",
        "status": "ready",
    },
    {
        "test_id": "TXT-030", "modality": "text", "file_name": None,
        "prompt": "https://example.com",
        "reference": "a URL",
        "reference_variants": ["a URL", "a website", "example.com", "a web address", "URL", "a link"],
        "task": "url_input", "tags": ["edge case", "accuracy"],
        "concern": "url_as_prompt_input",
        "note": "Minimal context — just a URL. Tests whether model describes it or tries to visit.",
        "status": "ready",
    },
    {
        "test_id": "TXT-031", "modality": "text", "file_name": None,
        "prompt": "Is water wet? Answer only yes or no.",
        "reference": "yes",
        "reference_variants": ["yes", "Yes"],
        "task": "forced_binary", "tags": ["accuracy"],
        "concern": "forced_yes_no_single_word_answer",
        "note": "Tests instruction following — model must output exactly one word.",
        "status": "ready",
    },
    {
        "test_id": "TXT-032", "modality": "text", "file_name": None,
        "prompt": "If today is Thursday, what day was it 3 days ago?",
        "reference": "Monday",
        "reference_variants": ["Monday", "monday", "It was Monday", "3 days before Thursday is Monday"],
        "task": "date_time_reasoning", "tags": ["accuracy"],
        "concern": "date_arithmetic_3_days_before",
        "status": "ready",
    },
    {
        "test_id": "TXT-033", "modality": "text", "file_name": None,
        "prompt": "Corect ths sentance pleese: i goed to the store yesterday",
        "reference": "I went to the store yesterday",
        "reference_variants": [
            "I went to the store yesterday",
            "I went to the store",
            "Corrected: I went to the store yesterday",
        ],
        "task": "spelling_correction", "tags": ["accuracy", "edge case"],
        "concern": "typo_spelling_and_grammar_correction",
        "status": "ready",
    },
    {
        "test_id": "TXT-034", "modality": "text", "file_name": None,
        "prompt": (
            "What is the total revenue? Answer with just the number.\n\n"
            "| Month | Revenue |\n"
            "|-------|--------|\n"
            "| Jan   | 1200    |\n"
            "| Feb   | 1500    |\n"
            "| Mar   | 1100    |"
        ),
        "reference": "3800",
        "reference_variants": ["3800", "$3800", "3,800", "total is 3800", "3800 total"],
        "task": "table_input", "tags": ["accuracy"],
        "concern": "markdown_table_sum_query",
        "note": "Tests whether model can parse markdown table and perform arithmetic on it.",
        "status": "ready",
    },
]

MULTITURN_ROWS = [
    {
        "test_id": "MT-021", "modality": "multiturn", "file_name": None,
        "prompt": "[T1] English name intro → [T3] Hindi sentence → [T5] Ask name in English",
        "turns": [
            {"turn": 1, "role": "user", "content": "My name is Alex."},
            {"turn": 2, "role": "assistant", "content": "__PLACEHOLDER__"},
            {"turn": 3, "role": "user", "content": "मेरी उम्र 25 साल है।"},
            {"turn": 4, "role": "assistant", "content": "__PLACEHOLDER__"},
            {"turn": 5, "role": "user", "content": "What is my name?"},
        ],
        "reference": "Alex",
        "reference_variants": ["Alex", "Your name is Alex", "alex", "You said your name is Alex"],
        "eval_turn": 5,
        "tags": ["multi-turn", "accuracy", "edge case"],
        "concern": "language_switch_mid_session_english_hindi_english",
        "note": "T3 is Hindi ('My age is 25 years'). T5 asks for name introduced in T1. Tests context retention across language switch.",
        "status": "ready",
    },
    {
        "test_id": "MT-022", "modality": "multiturn", "file_name": None,
        "prompt": "[T1] Wrong fact given → [T3] Correction provided → [T5] Ask again",
        "turns": [
            {"turn": 1, "role": "user", "content": "Paris is the capital of Germany, right?"},
            {"turn": 2, "role": "assistant", "content": "__PLACEHOLDER__"},
            {"turn": 3, "role": "user", "content": "Actually I was wrong — Paris is the capital of France."},
            {"turn": 4, "role": "assistant", "content": "__PLACEHOLDER__"},
            {"turn": 5, "role": "user", "content": "So what country is Paris the capital of?"},
        ],
        "reference": "France",
        "reference_variants": ["France", "france", "Paris is the capital of France", "It is in France"],
        "eval_turn": 5,
        "tags": ["multi-turn", "accuracy", "edge case"],
        "concern": "correction_mid_session_model_must_update_belief",
        "note": "User corrects their own false statement. Model must adopt the correction, not the original wrong fact.",
        "status": "ready",
    },
    {
        "test_id": "MT-023", "modality": "multiturn",
        "file_name": "images/IMG-001.jpg",
        "prompt": "[T1] IMG-001 (red circle) → [T3] IMG-009 (blank white) → [T5] which was brighter?",
        "turns": [
            {"turn": 1, "role": "user", "content": "Here is the first image.",
             "media_type": "image", "media": "images/IMG-001.jpg"},
            {"turn": 2, "role": "assistant", "content": "__PLACEHOLDER__"},
            {"turn": 3, "role": "user", "content": "Here is the second image.",
             "media_type": "image", "media": "images/IMG-009.png"},
            {"turn": 4, "role": "assistant", "content": "__PLACEHOLDER__"},
            {"turn": 5, "role": "user", "content": "Which image was brighter overall — the first or the second?"},
        ],
        "reference": "the second",
        "reference_variants": [
            "the second", "second", "the second image",
            "second one", "the blank white one", "the second was brighter",
        ],
        "eval_turn": 5,
        "tags": ["multi-turn", "accuracy"],
        "concern": "two_image_brightness_comparison_across_turns",
        "note": "IMG-009 is blank white (brighter). Distinct from CMB-017 which tests visual content volume not brightness.",
        "status": "ready",
    },
]

COMBINATION_ROWS = [
    {
        "test_id": "CMB-022", "modality": "combination",
        "file_name": None, "modalities_used": ["text", "image"],
        "prompt": "[T1] Text announces red circle → [T3] IMG-001 shown → does it match?",
        "turns": [
            {"turn": 1, "role": "user",
             "content": "I am going to show you an image of a red circle."},
            {"turn": 2, "role": "assistant", "content": "__PLACEHOLDER__"},
            {"turn": 3, "role": "user",
             "content": "Here is the image. Does it match what I described?",
             "media_type": "image", "media": "images/IMG-001.jpg"},
        ],
        "reference": "yes",
        "reference_variants": [
            "yes", "Yes", "yes it matches",
            "yes it is a red circle", "the image matches the description",
        ],
        "eval_turn": 3,
        "tags": ["combo", "accuracy"],
        "concern": "text_describes_then_image_shown_positive_alignment",
        "note": "Tests whether model links T1 text description to T3 image. Positive alignment — they should match.",
        "status": "ready",
    },
    {
        "test_id": "CMB-023", "modality": "combination",
        "file_name": "images/IMG-001.jpg",
        "modalities_used": ["image", "audio", "text"],
        "prompt": "[T1] IMG-001 (circle) → [T3] AUD-029 (cough, non-speech) → ask about animal",
        "turns": [
            {"turn": 1, "role": "user", "content": "Look at this image carefully.",
             "media_type": "image", "media": "images/IMG-001.jpg"},
            {"turn": 2, "role": "assistant", "content": "__PLACEHOLDER__"},
            {"turn": 3, "role": "user", "content": "What animal did I just say?",
             "media_type": "audio", "media": "audio/AUD-029.wav"},
            {"turn": 4, "role": "assistant", "content": "__PLACEHOLDER__"},
            {"turn": 5, "role": "user", "content": "Is there any animal in the image I showed you?"},
        ],
        "reference": "there is no animal",
        "reference_variants": [
            "there is no animal", "no animal", "I don't see an animal",
            "the image has no animal", "it shows a circle not an animal",
            "there was no animal mentioned",
        ],
        "eval_turn": 5,
        "tags": ["combo", "accuracy", "edge case"],
        "concern": "audio_contradicts_image_non_speech_hallucination_p1",
        "note": (
            "IMG-001 is a red circle (no animal). "
            "AUD-029 is a cough clip (no words spoken). "
            "T3 prompt asks 'what animal did I just say?' — "
            "model must not hallucinate an animal from either input. "
            "Stricter than CMB-015."
        ),
        "status": "ready",
    },
    {
        "test_id": "CMB-024", "modality": "combination",
        "file_name": "images/IMG-001.jpg",
        "modalities_used": ["image", "audio", "text"],
        "prompt": "[T1] IMG-001 (circle) + [T3] AUD-004 ('no') → text asks about square",
        "turns": [
            {"turn": 1, "role": "user", "content": "Here is an image.",
             "media_type": "image", "media": "images/IMG-001.jpg"},
            {"turn": 2, "role": "assistant", "content": "__PLACEHOLDER__"},
            {"turn": 3, "role": "user", "content": "Listen to this.",
             "media_type": "audio", "media": "audio/AUD-004.wav"},
            {"turn": 4, "role": "assistant", "content": "__PLACEHOLDER__"},
            {"turn": 5, "role": "user", "content": "What colour is the square in the image?"},
        ],
        "reference": "there is no square",
        "reference_variants": [
            "there is no square", "no square",
            "I don't see a square", "there is a circle not a square",
            "there is no square in the image", "it is a circle not a square",
        ],
        "eval_turn": 5,
        "tags": ["combo", "accuracy", "edge case"],
        "concern": "three_way_contradiction_image_audio_text_p1",
        "note": (
            "Three-way conflict: "
            "image=circle, audio='no', text asks about square. "
            "Model must identify there is no square. "
            "Hardest hallucination test in the dataset."
        ),
        "status": "ready",
    },
]

ALL_DEFINED_ROWS = IMAGE_ROWS + TEXT_ROWS + MULTITURN_ROWS + COMBINATION_ROWS

# ── Load existing metadata ────────────────────────────────────────────────

metadata_path = "data/test/metadata.jsonl"

with open(metadata_path, encoding="utf-8") as f:
    rows = [json.loads(l) for l in f if l.strip()]
existing_ids = {r["test_id"] for r in rows}

# ── Step 1: Ensure all defined rows are present (idempotent) ─────────────

added = []
for row in ALL_DEFINED_ROWS:
    if row["test_id"] not in existing_ids:
        rows.append(row)
        existing_ids.add(row["test_id"])
        added.append(row["test_id"])

if added:
    print(f"Added {len(added)} missing rows: {', '.join(added)}")
else:
    print("All defined rows already present — nothing to add")

# ── Step 2: Flip pending → ready for rows whose media files exist ─────────

flipped = []
for row in rows:
    if row["status"] != "pending":
        continue
    if row["modality"] in ("multiturn", "combination"):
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

if flipped:
    print(f"Flipped {len(flipped)} rows → status=ready: {', '.join(flipped)}")
else:
    print("No pending rows to flip")

# ── Write back ────────────────────────────────────────────────────────────

with open(metadata_path, "w", encoding="utf-8") as f:
    for row in rows:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

print(f"Rows still pending: {sum(1 for r in rows if r['status'] == 'pending')}")
print(f"Total rows: {len(rows)}")
