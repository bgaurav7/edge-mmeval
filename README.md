---
license: other
language:
  - en
task_categories:
  - visual-question-answering
  - automatic-speech-recognition
  - text-generation
tags:
  - evaluation
  - benchmark
  - multimodal
  - edge-inference
  - on-device
  - litert-lm
  - image
  - audio
  - text
  - multi-turn
size_categories:
  - n<1K
configs:
  - config_name: default
    data_files:
      - split: test
        path: data/test/metadata.jsonl
pretty_name: EdgeMMEval
---

# EdgeMMEval

Minimal multimodal evaluation dataset for on-device inference testing.
Covers functional correctness, accuracy, latency stress, and memory
pressure across image, audio, text, multi-turn, combination, structured
output, and tool-calling cases.

## Dataset summary

The test split is defined in `data/test/metadata.jsonl` (**200** rows). Each
row has a `test_id` (for example `IMG-001`, `STO-020`) and a `modality`.

| Modality             | Samples | Focus |
|----------------------|--------:|--------|
| Image                | 34      | VQA, OCR, description, classification, resolution / loop stress |
| Audio                | 33      | Transcription, spoken QA, translation, noise and edge cases |
| Text                 | 39      | QA, translation, summarization, reasoning-style prompts |
| Multi-turn           | 24      | Context retention, KV-cache stress |
| Combination          | 28      | Cross-modal alignment |
| Structured output    | 30      | JSON schema, regex, grammar-style constraints (`constraint_type`) |
| Tool call            | 12      | Correct tool name, arguments, or valid refusal text |
| **Total**            | **200** | |

## Usage

```python
from datasets import load_dataset

ds = load_dataset("CortexSwarm/EdgeMMEval", split="test")
print(ds[0])
```

## Scoring

Each sample includes a `reference` field and usually `reference_variants` for
automatic scoring. The scorer lives in this repo at `scripts/score.py`.

**Pipeline**

1. Run your model on each `test_id` and collect the model’s output string.
2. Write a JSON object to **`results.json`** at the repo root: keys are
   `test_id` values, values are the raw model outputs (strings).
3. Run `python scripts/score.py`. It reads `data/test/metadata.jsonl` and
   `results.json`, then writes **`report.json`**.

**Metrics and pass rules** (see constants at the top of `score.py`)

- Most tasks: **BLEU-1** vs `reference_variants`; pass if score **≥ 0.5**.
- Summarization-style tasks (`task` in `summarization` / `summarize`): **ROUGE-L**;
  pass if **≥ 0.4**.
- **Structured output**: format check (JSON Schema, regex, or grammar-style
  heuristic) plus content BLEU; pass if format is valid and BLEU **≥ 0.3**.
- **Tool call**: compares expected tool/args or valid text-only refusal;
  separate logic in `score_tool_call`.

**`report.json` shape**

- `summary`: `total_scored`, `total_passed`, `overall_avg`, `pass_rate_pct`,
  `verdict` (`✓ INFERENCE WORKING` if pass rate ≥ 80%, else
  `✗ ISSUES DETECTED`), and `skipped` (test IDs with **no** entry in
  `results.json`).
- `by_modality`: average score and pass counts per modality (empty if nothing
  was scored).
- `samples`: per-test rows with scores, metrics, and pass/fail.

If **`total_scored` is 0**, every test ID was skipped—typically **`results.json`
is missing or does not map test IDs to outputs**. Fix the results file and
re-run the scorer.

## License

This release combines **two** license regimes. When in doubt, satisfy **both**
the [Unsplash License](https://unsplash.com/license) for Unsplash-derived pixels
and **CC BY 4.0** for everything else.

### CC BY 4.0 (metadata, text tasks, original media, tooling)

The following are licensed under **Creative Commons Attribution 4.0**
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)):

- `data/test/metadata.jsonl` (prompts, references, labels, structure).
- All **text**, **multi-turn**, **combination**, **structured output**, and
  **tool call** samples that have no separate media file, or only reference
  strings.
- **Audio** clips produced from project `samples/` recordings (see
  `scripts/collect_all_audio.sh`).
- **Images** generated entirely in-repo without using Unsplash downloads as a
  base—e.g. synthetic drawings, charts, QR/fallback patterns, blank canvases, and
  sequential frames **except** where noted below as Unsplash-derived.
- Scripts and scorer logic in this repository (`scripts/`, `upload.py`), unless
  another file states otherwise.

Reuse requires **attribution** to this dataset (and to upstream creators where
the CC BY section applies). Typical citation: name **EdgeMMEval** / dataset
repo and a link to this Hugging Face dataset or source repository.

### Unsplash License (specific image files and derivatives)

Several files under `data/test/images/` come from
[Unsplash](https://unsplash.com/) (download URLs are listed in
`scripts/collect_all_images.py`). Those photographs remain under the
**[Unsplash License](https://unsplash.com/license)**:

- You may use, modify, and distribute them subject to that license (including
  **no permission or photographer attribution required** by Unsplash—though
  crediting photographers is encouraged).
- You **must not** compile Unsplash content to replicate a similar or competing
  service to Unsplash, or sell unmodified copies as a product—see Unsplash’s
  license text for full conditions.

**Direct Unsplash downloads** (same script):  
`IMG-001.jpg`, `IMG-002.jpg`, `IMG-003.jpg`, `IMG-006.jpg` (when the 4K download
succeeds), `IMG-010.jpg`, `IMG-011.jpg`, `IMG-012.jpg`, `IMG-013.jpg`,
`IMG-014.jpg`, `IMG-015.jpg`, `IMG-025.jpg`, `IMG-034.jpg`.

**Obvious derivatives** still governed by Unsplash terms for the underlying
photo(s)—e.g. crops, rotations, blur, JPEG-crush, brightness/watermark overlays,
meme bars, collages that include Unsplash tiles, and thumbnails resized from
those downloads (e.g. `IMG-007.jpg` from `IMG-011.jpg`, `IMG-016`–`IMG-019`,
`IMG-021`, `IMG-029`–`IMG-031`, `IMG-033`).

If `IMG-006.jpg` was produced by the script’s **fallback** (generated gradient),
treat it as **CC BY 4.0** like other synthetic images.

### Other image note

`IMG-020` is built from `samples/v2/real-receipt.webp` (author-provided). It is
released under **CC BY 4.0** with the rest of the curated originals above.

### Summary

| Part | License |
|------|---------|
| Metadata JSONL, text tasks, scripts, author audio/receipt | **CC BY 4.0** |
| Unsplash-sourced and derived images listed above | **[Unsplash License](https://unsplash.com/license)** |
| Purely synthetic images from `collect_all_images.py` (no Unsplash base) | **CC BY 4.0** |
