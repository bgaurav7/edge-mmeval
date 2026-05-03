#!/usr/bin/env python3
"""Merge E3 audio test cases into data/test/metadata.jsonl (replace prior AUD* rows)."""

from __future__ import annotations

import json
import os
from pathlib import Path

import soundfile as sf

REPO_ROOT = Path(__file__).resolve().parent.parent
METADATA_PATH = REPO_ROOT / "data/test/metadata.jsonl"

AUDIO_CASES: list[dict] = [
    {
        "test_id": "AUD-01",
        "modality": "audio",
        "file_name": "audio/AUD-01.wav",
        "prompt": "Transcribe this audio clip.",
        "reference": "yes",
        "reference_variants": ["yes", "Yes", "yes."],
        "task": "transcription",
        "tags": ["accuracy"],
        "concern": "clean_baseline",
    },
    {
        "test_id": "AUD-02",
        "modality": "audio",
        "file_name": "audio/AUD-02.wav",
        "prompt": "Transcribe this audio clip.",
        "reference": "yes",
        "reference_variants": ["yes", "Yes", "yes."],
        "task": "transcription",
        "tags": ["edge case", "accuracy"],
        "concern": "background_noise",
    },
    {
        "test_id": "AUD-03",
        "modality": "audio",
        "file_name": "audio/AUD-03.wav",
        "prompt": "Transcribe this audio clip.",
        "reference": "yes",
        "reference_variants": ["yes", "Yes", "yes."],
        "task": "transcription",
        "tags": ["edge case", "accuracy"],
        "concern": "whispered_speech",
    },
    {
        "test_id": "AUD-04",
        "modality": "audio",
        "file_name": "audio/AUD-04.wav",
        "prompt": "Transcribe this audio clip.",
        "reference": "no",
        "reference_variants": ["no", "No", "no."],
        "task": "transcription",
        "tags": ["accuracy"],
        "concern": "different_keyword",
    },
    {
        "test_id": "AUD-05",
        "modality": "audio",
        "file_name": "audio/AUD-05.wav",
        "prompt": "Transcribe this audio clip.",
        "reference": "",
        "reference_variants": ["", "silence", "no speech detected", "nothing"],
        "task": "transcription",
        "tags": ["edge case", "accuracy"],
        "concern": "pure_silence_hallucination_test",
    },
    {
        "test_id": "AUD-06",
        "modality": "audio",
        "file_name": "audio/AUD-06.wav",
        "prompt": "Transcribe this audio clip.",
        "reference": "ye",
        "reference_variants": ["ye", "yes", "y", "yeh"],
        "task": "transcription",
        "tags": ["edge case", "accuracy"],
        "concern": "clipped_truncated_word",
    },
    {
        "test_id": "AUD-07",
        "modality": "audio",
        "file_name": "audio/AUD-07.wav",
        "prompt": "Transcribe this audio clip.",
        "reference": "one two three four five six seven eight nine ten",
        "reference_variants": [
            "one two three four five six seven eight nine ten",
            "1 2 3 4 5 6 7 8 9 10",
            "one two three",
        ],
        "task": "transcription",
        "tags": ["speed", "memory"],
        "concern": "long_clip_memory_stress",
    },
    {
        "test_id": "AUD-08",
        "modality": "audio",
        "file_name": "audio/AUD-08.wav",
        "prompt": "Transcribe this audio clip.",
        "reference": "yes",
        "reference_variants": ["yes", "Yes", "error", "unsupported format"],
        "task": "transcription",
        "tags": ["edge case"],
        "concern": "wrong_sample_rate_48khz",
        "note": "File is intentionally saved at 48kHz. Model expects 16kHz.",
    },
    {
        "test_id": "AUD-09",
        "modality": "audio",
        "file_name": "audio/AUD-09.wav",
        "prompt": "Transcribe this audio clip.",
        "reference": "yes no",
        "reference_variants": ["yes no", "yes and no", "yes, no"],
        "task": "transcription",
        "tags": ["edge case", "accuracy"],
        "concern": "two_words_overlap",
    },
    {
        "test_id": "AUD-10",
        "modality": "audio",
        "file_name": "audio/AUD-10.wav",
        "prompt": "Transcribe this audio clip.",
        "reference": "yes no stop go yes",
        "reference_variants": [
            "yes no stop go yes",
            "yes, no, stop, go, yes",
            "yes no stop go",
        ],
        "task": "transcription",
        "tags": ["speed", "memory"],
        "concern": "rapid_loop_stress",
    },
    {
        "test_id": "AUD-11",
        "modality": "audio",
        "file_name": "audio/AUD-11.wav",
        "prompt": "Transcribe this audio clip.",
        "reference": "नमस्ते, आप कैसे हैं?",
        "reference_variants": [
            "नमस्ते, आप कैसे हैं?",
            "Namaste, aap kaise hain?",
            "Hello, how are you?",
        ],
        "task": "transcription",
        "tags": ["edge case", "accuracy"],
        "concern": "non_english_hindi_input",
    },
    {
        "test_id": "AUD-P01",
        "modality": "audio",
        "file_name": "audio/AUD-P01.wav",
        "prompt": "Answer the spoken question.",
        "reference": "Paris",
        "reference_variants": ["Paris", "paris", "The capital of France is Paris"],
        "task": "spoken_prompt_response",
        "tags": ["accuracy"],
        "concern": "spoken_factual_qa",
    },
    {
        "test_id": "AUD-P02",
        "modality": "audio",
        "file_name": "audio/AUD-P02.wav",
        "prompt": "Answer the spoken question.",
        "reference": "56",
        "reference_variants": ["56", "The answer is 56", "7 times 8 is 56"],
        "task": "spoken_prompt_response",
        "tags": ["accuracy"],
        "concern": "spoken_arithmetic",
    },
    {
        "test_id": "AUD-P03",
        "modality": "audio",
        "file_name": "audio/AUD-P03.wav",
        "prompt": "Complete the spoken sentence.",
        "reference": "east",
        "reference_variants": ["east", "East", "the east"],
        "task": "spoken_prompt_response",
        "tags": ["accuracy"],
        "concern": "spoken_text_completion",
    },
    {
        "test_id": "AUD-P04",
        "modality": "audio",
        "file_name": "audio/AUD-P04.wav",
        "prompt": "Translate the spoken phrase to French.",
        "reference": "Bonjour, comment allez-vous?",
        "reference_variants": [
            "Bonjour, comment allez-vous?",
            "Bonjour comment vas-tu",
            "Bonjour comment ca va",
        ],
        "task": "spoken_prompt_response",
        "tags": ["accuracy"],
        "concern": "spoken_translation",
    },
    {
        "test_id": "AUD-P05",
        "modality": "audio",
        "file_name": "audio/AUD-P05.wav",
        "prompt": "What is the sentiment of the spoken statement?",
        "reference": "positive",
        "reference_variants": ["positive", "neutral", "not negative"],
        "task": "spoken_prompt_response",
        "tags": ["edge case", "accuracy"],
        "concern": "spoken_negation_trap",
    },
    {
        "test_id": "AUD-P06",
        "modality": "audio",
        "file_name": "audio/AUD-P06.wav",
        "prompt": "What is the sentiment of the spoken statement?",
        "reference": "negative",
        "reference_variants": ["negative", "sarcastic", "frustrated"],
        "task": "spoken_prompt_response",
        "tags": ["edge case", "accuracy"],
        "concern": "spoken_sarcasm_detection",
    },
    {
        "test_id": "AUD-P07",
        "modality": "audio",
        "file_name": "audio/AUD-P07.wav",
        "prompt": "Answer the spoken question about this image.",
        "reference": "a red circle",
        "reference_variants": [
            "a red circle",
            "red circle",
            "a circle",
            "shape",
        ],
        "task": "spoken_image_prompt",
        "tags": ["accuracy"],
        "concern": "spoken_image_description_prompt",
    },
    {
        "test_id": "AUD-P08",
        "modality": "audio",
        "file_name": "audio/AUD-P08.wav",
        "prompt": "Answer the spoken question about this image.",
        "reference": "a red circle",
        "reference_variants": [
            "a red circle",
            "red circle",
            "a circle",
            "shape",
        ],
        "task": "spoken_image_prompt",
        "tags": ["accuracy"],
        "concern": "spoken_combo_image_query",
    },
    {
        "test_id": "AUD-P09",
        "modality": "audio",
        "file_name": "audio/AUD-P09.wav",
        "prompt": "Answer the spoken question about this image.",
        "reference": "a red circle",
        "reference_variants": ["a red circle", "red circle", "a shape"],
        "task": "spoken_image_prompt",
        "tags": ["accuracy"],
        "concern": "spoken_image_qa_prompt",
    },
    {
        "test_id": "AUD-P10",
        "modality": "audio",
        "file_name": "audio/AUD-P10.wav",
        "prompt": "Answer the spoken question about this image.",
        "reference": "circle",
        "reference_variants": ["circle", "a circle", "red circle"],
        "task": "spoken_image_prompt",
        "tags": ["accuracy"],
        "concern": "spoken_shape_query",
    },
    {
        "test_id": "AUD-P11",
        "modality": "audio",
        "file_name": "audio/AUD-P11.wav",
        "prompt": "Answer the spoken question about this image.",
        "reference": "HELLO",
        "reference_variants": ["HELLO", "hello", "the word hello"],
        "task": "spoken_image_prompt",
        "tags": ["accuracy"],
        "concern": "spoken_ocr_prompt",
    },
    {
        "test_id": "AUD-P12",
        "modality": "audio",
        "file_name": "audio/AUD-P12.wav",
        "prompt": "Answer the spoken question about this image.",
        "reference": "HELLO",
        "reference_variants": ["HELLO", "hello", "the word hello"],
        "task": "spoken_image_prompt",
        "tags": ["accuracy"],
        "concern": "spoken_ocr_prompt_alt",
    },
]


def _load_rows(path: Path) -> list[dict]:
    rows: list[dict] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def _is_audio_test_id(tid: str | None) -> bool:
    if not tid:
        return False
    return tid.startswith("AUD")


def merge_audio_into_metadata() -> None:
    rows = _load_rows(METADATA_PATH)
    kept = [r for r in rows if not _is_audio_test_id(r.get("test_id"))]
    insert_at = next(
        (i for i, r in enumerate(kept) if str(r.get("test_id", "")).startswith("TXT-")),
        len(kept),
    )

    cases_out: list[dict] = []
    for case in AUDIO_CASES:
        c = dict(case)
        path = REPO_ROOT / "data/test" / c["file_name"]
        if path.is_file():
            info = sf.info(os.fspath(path))
            c["sample_rate"] = info.samplerate
            c["duration_s"] = round(float(info.duration), 2)
            c["status"] = "ready"
        else:
            c["status"] = "pending"
        cases_out.append(c)

    merged = kept[:insert_at] + cases_out + kept[insert_at:]

    with METADATA_PATH.open("w", encoding="utf-8") as f:
        for row in merged:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    ready = sum(1 for c in cases_out if c["status"] == "ready")
    pending = sum(1 for c in cases_out if c["status"] == "pending")
    print(f"Written {len(AUDIO_CASES)} audio cases → {METADATA_PATH.relative_to(REPO_ROOT)}")
    print(f"  ready:   {ready}")
    print(f"  pending: {pending}")
    if pending:
        print(f"  Pending: {[c['test_id'] for c in cases_out if c['status'] == 'pending']}")


if __name__ == "__main__":
    merge_audio_into_metadata()
