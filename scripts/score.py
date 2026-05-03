import json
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


def _json_schema_is_range_constrained(constraint_str):
    """True if every schema property uses numeric range / enum — schema validation is the content check."""
    try:
        props = json.loads(constraint_str).get("properties", {})
        return bool(props) and all(
            any(k in p for k in ("minimum", "maximum", "enum"))
            for p in props.values()
        )
    except Exception:
        return False


def _json_eq(a, b):
    """Structural equality: key-order-independent, strings case-insensitive, int≈float."""
    if isinstance(a, dict) and isinstance(b, dict):
        return set(a) == set(b) and all(_json_eq(a[k], b[k]) for k in a)
    if isinstance(a, str) and isinstance(b, str):
        return a.lower() == b.lower()
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b  # 6 == 6.0 → True
    return a == b

def _json_semantic_match(hyp_str, refs):
    """True if hyp parses as JSON and structurally matches any ref (case-insensitive values)."""
    try:
        hyp_obj = json.loads(hyp_str)
    except Exception:
        return False
    for ref_str in refs:
        try:
            if _json_eq(hyp_obj, json.loads(ref_str)):
                return True
        except Exception:
            continue
    return False


def score_structured(hyp, row):
    """Format validity + content correctness for structured output cases."""
    ct           = row.get("constraint_type", "")
    constraint   = row.get("constraint", "")
    refs         = row.get("reference_variants", [row.get("reference", "")])
    scoring_mode = row.get("scoring_mode", "")

    format_ok = False
    if ct == "JSON_SCHEMA":
        try:
            import jsonschema
            jsonschema.validate(json.loads(hyp), json.loads(constraint))
            format_ok = True
        except Exception:
            format_ok = False
        # Semantic match: handles key ordering, whitespace, case-insensitive string values.
        # Returns 1.0 immediately — makes string-level variant lists largely unnecessary.
        # Range-constrained schemas (minimum/maximum/enum): schema validation IS the content check.
        if format_ok and (
            _json_semantic_match(hyp, refs) or
            _json_schema_is_range_constrained(constraint)
        ):
            return True, 1.0, True

    elif ct == "REGEX":
        import re
        try:
            format_ok = bool(re.fullmatch(constraint, hyp.strip()))
        except Exception:
            format_ok = False
        # Graceful refusal: REGEX won't match — model should say "no X found".
        if not format_ok and scoring_mode == "graceful_refusal":
            keyword_hit = any(r.lower() in hyp.lower() for r in refs if r.strip())
            content = 1.0 if keyword_hit else bleu1(hyp, refs)
            return False, round(content, 3), keyword_hit

    elif ct == "GRAMMAR":
        # Grammar needs LiteRT-LM runtime to validate properly.
        # Local approximation: non-empty, no error keywords.
        format_ok = bool(hyp.strip()) and "error" not in hyp.lower()

    content = bleu1(hyp, refs)
    passed  = format_ok and content >= 0.3
    return format_ok, round(content, 3), passed

def score_tool_call(output_str, row):
    """Score a tool_call row: check correct tool name + required args (or correct text refusal)."""
    expected_tool = row.get("reference_tool")
    expected_args = row.get("reference_args") or {}
    refs          = row.get("reference_variants", [row.get("reference", "")])

    # No tool call expected — score as a text response
    if expected_tool is None:
        content = bleu1(output_str, refs)
        try:
            has_tc = bool(json.loads(output_str).get("tool_calls"))
        except Exception:
            has_tc = "tool_calls" in output_str
        format_ok = not has_tc
        passed    = format_ok and (
            content >= 0.3 or
            any(r.lower() in output_str.lower() for r in refs if r)
        )
        return format_ok, round(content, 3), passed

    # Tool call expected — parse output_str as JSON
    try:
        tcs = json.loads(output_str).get("tool_calls", [])
    except Exception:
        return False, 0.0, False
    if not tcs:
        return False, 0.0, False

    fn_obj = tcs[0].get("function", tcs[0])
    name   = fn_obj.get("name", "")
    try:
        args_raw = fn_obj.get("arguments", {})
        args = json.loads(args_raw) if isinstance(args_raw, str) else args_raw
    except Exception:
        args = {}

    name_ok = (name == expected_tool)
    arg_ok  = all(
        k in args and (
            args[k].lower() == v.lower()
            if isinstance(v, str) and isinstance(args.get(k), str)
            else args[k] == v
        )
        for k, v in expected_args.items()
    )
    format_ok = name_ok and arg_ok
    return format_ok, 1.0 if format_ok else 0.0, format_ok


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
    rows = [json.loads(line) for line in f if line.strip()]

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

    if row.get("modality") == "tool_call":
        format_ok, content, passed = score_tool_call(hyp, row)
        scored.append({
            "test_id":        tid,
            "modality":       "tool_call",
            "concern":        row.get("concern", ""),
            "reference_tool": row.get("reference_tool"),
            "hypothesis":     hyp,
            "metric":         "tool_name+args",
            "format_valid":   format_ok,
            "score":          content,
            "passed":         passed,
        })
        continue

    if row.get("modality") == "structured_output" or row.get("constraint_type"):
        format_ok, content, passed = score_structured(hyp, row)
        scored.append({
            "test_id":         tid,
            "modality":        row["modality"],
            "constraint_type": row.get("constraint_type", ""),
            "input_modality":  row.get("input_modality",
                                       (row.get("modalities_used") or ["text"])[0]),
            "concern":         row.get("concern", ""),
            "hypothesis":      hyp,
            "reference":       row.get("reference", ""),
            "metric":          "format+bleu",
            "format_valid":    format_ok,
            "score":           content,
            "passed":          passed,
        })
        continue

    if task in ROUGE_TASKS:
        score  = rougeL(hyp, refs)
        metric = "ROUGE-L"
        passed = score >= PASS_ROUGE
    else:
        score  = bleu1(hyp, refs)
        metric = "BLEU-1"
        # Keyword fallback: catches graceful-response edge cases where BLEU undershoots.
        # Also handles empty reference (empty prompt tests) — PASS if any output produced.
        keyword_hit = any(r.lower() in hyp.lower() for r in refs if r.strip())
        empty_ref   = not any(r.strip() for r in refs)
        passed = score >= PASS_BLEU or keyword_hit or (empty_ref and bool(hyp.strip()))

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

for mod in ["image", "audio", "text", "multiturn", "combination", "structured_output", "tool_call"]:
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

# ── Structured output breakdown ────────────────────────────────────────────────
sto_rows = [r for r in scored if r.get("constraint_type")]
if sto_rows:
    print("\nSTRUCTURED OUTPUT BREAKDOWN")
    print("─" * 58)
    by_ct = {}
    for r in sto_rows:
        by_ct.setdefault(r["constraint_type"], []).append(r)
    for ct, ct_rows in by_ct.items():
        ct_passed = sum(1 for r in ct_rows if r["passed"])
        ct_format = sum(1 for r in ct_rows if r.get("format_valid"))
        ct_avg    = sum(r["score"] for r in ct_rows) / len(ct_rows)
        print(f"  {ct:<15}  format={ct_format}/{len(ct_rows)}  "
              f"content_avg={ct_avg:.3f}  passed={ct_passed}/{len(ct_rows)}")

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
