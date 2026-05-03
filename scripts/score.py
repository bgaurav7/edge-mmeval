import json, os, sys
from pathlib import Path
from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction
from rouge_score import rouge_scorer

# ── Config ────────────────────────────────────────────────────────────────
METADATA_PATH = "data/test/metadata.jsonl"
RESULTS_PATH  = "results.json"
REPORT_PATH   = "report.json"
PASS_BLEU     = 0.5
PASS_ROUGE    = 0.4
ROUGE_TASKS   = {"summarization", "summarize"}

# ── Scoring functions ─────────────────────────────────────────────────────
def bleu1(hyp, refs):
    h = hyp.lower().strip().split()
    r = [ref.lower().strip().split() for ref in refs if ref.strip()]
    if not h or not r:
        return 0.0
    return sentence_bleu(r, h, weights=(1, 0, 0, 0),
                         smoothing_function=SmoothingFunction().method1)

def rougeL(hyp, refs):
    if not hyp.strip():
        return 0.0
    sc = rouge_scorer.RougeScorer(["rougeL"], use_stemmer=True)
    return max(sc.score(ref, hyp)["rougeL"].fmeasure for ref in refs if ref.strip())

# ── Demo results (used when results.json not found) ───────────────────────
DEMO_RESULTS = {
    # Images
    "IMG-01": "red circle",       "IMG-02": "blue square",
    "IMG-03": "green triangle",   "IMG-04": "two shapes",
    "IMG-05": "HELLO",            "IMG-06": "a photograph",
    "IMG-07": "a small shape",    "IMG-08": "Settings",
    "IMG-09": "blank white",      "IMG-10": "a mountain scene",
    "IMG-11": "a fish",           "IMG-12": "a church building",
    "IMG-13": "a parachute",      "IMG-14": "a golf ball",
    "IMG-15": "a garbage truck",
    # Audio
    "AUD-01": "yes",              "AUD-02": "yes",
    "AUD-03": "yes",              "AUD-04": "no",
    "AUD-05": "",                 "AUD-06": "ye",
    "AUD-07": "one two three four five six seven eight nine ten",
    "AUD-08": "yes",              "AUD-09": "yes no",
    "AUD-10": "yes no stop go yes", "AUD-11": "नमस्ते, आप कैसे हैं?",
    # Audio prompt cases
    "AUD-P01": "Paris",           "AUD-P02": "56",
    "AUD-P03": "east",            "AUD-P04": "Bonjour, comment allez-vous?",
    "AUD-P05": "positive",        "AUD-P06": "negative",
    "AUD-P07": "a red circle",    "AUD-P08": "a red circle",
    "AUD-P09": "a red circle",    "AUD-P10": "circle",
    "AUD-P11": "HELLO",           "AUD-P12": "HELLO",
    # Text
    "TXT-01": "Tokyo",            "TXT-02": "56",
    "TXT-03": "east",             "TXT-04": "Bonjour, comment allez-vous?",
    "TXT-05": "Water boils at 100 degrees at sea level and the boiling point drops at altitude.",
    "TXT-06": "positive",         "TXT-07": "negative",
    "TXT-08": "error",            "TXT-09": "What is it?",
    "TXT-10": "Paris",            "TXT-11": "Hello, how are you?",
    "TXT-12": "affirmative",      "TXT-13": "quiet or private environment",
    "TXT-14": "HELLO WORLD",      "TXT-15": "no",
    # Multi-turn (eval turn only)
    "MT-01": "red",               "MT-02": "yes",
    "MT-03": "no",                "MT-04": "4",
    "MT-05": "Paris",             "MT-06": "Alex",
    "MT-07": "HELLO",             "MT-08": "ye",
    "MT-09": "Paris",             "MT-10": "6",
    "MT-11": "France",            "MT-12": "Hindi",
    "MT-13": "10",                "MT-14": "the second",
    # Combination (eval turn only)
    "CMB-01": "yes",              "CMB-02": "yes",
    "CMB-03": "there is no dog",  "CMB-04": "yes",
    "CMB-05": "a red circle and the word yes",
    "CMB-06": "yes",              "CMB-07": "artificial intelligence",
    "CMB-08": "4",                "CMB-09": "blue square",
    "CMB-10": "no",               "CMB-11": "circle",
    "CMB-12": "HELLO",            "CMB-13": "red circle",
    "CMB-14": "the second",
}

# ── Load ──────────────────────────────────────────────────────────────────
with open(METADATA_PATH, encoding="utf-8") as f:
    rows = [json.loads(l) for l in f if l.strip()]

rows = [r for r in rows if r.get("status") == "ready"]

if Path(RESULTS_PATH).exists():
    with open(RESULTS_PATH, encoding="utf-8") as f:
        results = json.load(f)
    print(f"Loaded results from {RESULTS_PATH}\n")
else:
    results = DEMO_RESULTS
    print("⚠  results.json not found — running with DEMO outputs\n")
    print("   To score real outputs, create results.json:")
    print('   { "IMG-01": "<your model output>", "AUD-01": "...", ... }\n')

# ── Score ─────────────────────────────────────────────────────────────────
scored  = []
skipped = []

for row in rows:
    tid  = row["test_id"]
    task = row.get("task", "")
    refs = row.get("reference_variants", [row.get("reference", "")])
    hyp  = results.get(tid)

    if hyp is None:
        skipped.append(tid)
        continue

    if task in ROUGE_TASKS:
        score  = rougeL(hyp, refs)
        metric = "ROUGE-L"
        passed = score >= PASS_ROUGE
    else:
        score  = bleu1(hyp, refs)
        metric = "BLEU-1"
        passed = score >= PASS_BLEU

    scored.append({
        "test_id":    tid,
        "modality":   row["modality"],
        "task":       task,
        "concern":    row.get("concern", ""),
        "hypothesis": hyp,
        "reference":  row.get("reference", ""),
        "metric":     metric,
        "score":      round(score, 3),
        "passed":     passed,
    })

# ── Print report ──────────────────────────────────────────────────────────
print(f"{'ID':<12} {'Modality':<12} {'Metric':<8} {'Score':<7} {'Result'}")
print("─" * 58)

by_mod = {}
for r in scored:
    mod = r["modality"]
    by_mod.setdefault(mod, []).append(r)
    icon = "✓" if r["passed"] else "✗"
    print(f"{r['test_id']:<12} {mod:<12} {r['metric']:<8} {r['score']:<7.3f} "
          f"{icon} {'PASS' if r['passed'] else 'FAIL'}")

# ── Summary ───────────────────────────────────────────────────────────────
print("─" * 58)
print("\nSUMMARY BY MODALITY")
print("─" * 58)

all_scores   = []
total_passed = 0

for mod in ["image", "audio", "text", "multiturn", "combination"]:
    if mod not in by_mod:
        continue
    mod_scores = [r["score"] for r in by_mod[mod]]
    mod_passed = sum(1 for r in by_mod[mod] if r["passed"])
    avg        = sum(mod_scores) / len(mod_scores)
    all_scores.extend(mod_scores)
    total_passed += mod_passed
    bar = "█" * mod_passed + "░" * (len(mod_scores) - mod_passed)
    print(f"  {mod:<14}  avg={avg:.3f}  {mod_passed}/{len(mod_scores)}  {bar}")

overall = sum(all_scores) / len(all_scores) if all_scores else 0
pct     = 100 * total_passed // len(scored) if scored else 0
verdict = "✓ INFERENCE WORKING" if pct >= 80 else "✗ ISSUES DETECTED"

print("─" * 58)
print(f"  OVERALL  avg={overall:.3f}  {total_passed}/{len(scored)} passed ({pct}%)")
print(f"\n  Verdict: {verdict}")

if skipped:
    print(f"\n  ⚠ Skipped {len(skipped)} rows (no result found): {', '.join(skipped[:5])}")

# ── Save report ───────────────────────────────────────────────────────────
report = {
    "summary": {
        "total_scored":  len(scored),
        "total_passed":  total_passed,
        "overall_avg":   round(overall, 3),
        "pass_rate_pct": pct,
        "verdict":       verdict,
        "skipped":       skipped,
    },
    "by_modality": {
        mod: {
            "avg_score": round(sum(r["score"] for r in rs_) / len(rs_), 3),
            "passed":    sum(1 for r in rs_ if r["passed"]),
            "total":     len(rs_),
        }
        for mod, rs_ in by_mod.items()
    },
    "samples": scored,
}
Path(REPORT_PATH).write_text(json.dumps(report, indent=2, ensure_ascii=False))
print(f"\n  Full report saved → {REPORT_PATH}")
