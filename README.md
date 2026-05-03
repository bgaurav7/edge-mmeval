---
license: cc-by-4.0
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
pressure across image, audio, and text modalities.

## Dataset summary

| Modality    | Samples | Tasks                              |
|-------------|---------|-------------------------------------|
| Image       | 15      | VQA, OCR, description              |
| Audio       | 10      | Transcription, keyword spotting    |
| Text        | 10      | QA, translation, summarization     |
| Multi-turn  | 10      | Context retention, KV cache stress |
| Combination | 10      | Cross-modal alignment              |
| **Total**   | **55**  |                                     |

## Usage

```python
from datasets import load_dataset

ds = load_dataset("CortexSwarm/EdgeMMEval", split="test")
print(ds[0])
```

## Scoring

Each sample includes a `reference` field and `reference_variants` list
for BLEU-1 / ROUGE-L scoring. See the companion scorer at
github.com/CortexSwarm/EdgeMMEval.

## License

CC BY 4.0 — free to use with attribution.
