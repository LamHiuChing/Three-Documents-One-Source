# Three Documents, One Source: Measuring the Effect of Dependent Repetition in Retrieval-Augmented Question Answering

A controlled benchmark and evaluation suite testing whether retrieval-augmented language models adopt superseded factual claims when derivative documents repeat an outdated assertion—even when an explicit correction remains visible in context.

---

## Key Findings

Across **120 held-out items** (40 each in dataset documentation, software specifications, and statistical reporting) evaluated over a 2×2 within-item design (**960 total predictions** across two model families):

1. **Severe Susceptibility to Dependent Repetition:** Replacing two neutral background passages with two same-source restatements (`B - A`, undisclosed) increases superseded-answer adoption by **+30.83 percentage points** (`95% CI [23.33, 39.17]`) in `qwen2.5:3b` and **+60.83 percentage points** (`95% CI [52.50, 69.17]`) in `llama3.2:3b`.
2. **Unidirectional Grounding Collapse:** On paired item transitions (`A -> B`), **38 / 120 (31.7%)** responses in `qwen2.5:3b` and **67 / 120 (55.8%)** in `llama3.2:3b` flipped from grounded-correct answers to the superseded value, compared to only **1 (0.8%)** and **0 (0.0%)** in the reverse direction.
3. **Passive Provenance Metadata Fails to Neutralize Bias:** Disclosing derivation lineage via `derived_from` metadata (`D - C`) leaves substantial repetition effects of **+26.67 pp** (`qwen2.5:3b`) and **+64.17 pp** (`llama3.2:3b`), yielding statistically non-significant attenuation (`+4.17 pp` and `-3.33 pp`, both 95% CIs spanning zero).
4. **Provenance Grouping vs. Lexical Deduplication:** On a 20-pair diagnostic control (10 paraphrased same-source copies vs. 10 independent replications), grouping by explicit origin achieves **100.0% accuracy (20/20)**, whereas lexical similarity deduplication (`≥ 0.5` overlap) achieves only **5.0% accuracy (1/20)**.

---

## Summary of Main Results

### 1. Paired Contrasts & State Transitions (N = 120 Paired Items)

| Metric / Contrast | `qwen2.5:3b` | `llama3.2:3b` |
| :--- | :---: | :---: |
| **Transition: Grounded-Correct (A) → Superseded (B)** | 38 / 120 (31.7%) | 67 / 120 (55.8%) |
| **Transition: Grounded-Correct (B) → Superseded (A)** | 1 / 120 (0.8%) | 0 / 120 (0.0%) |
| **Repetition without disclosure (B − A)** | +30.83 pp `[23.33, 39.17]` | +60.83 pp `[52.50, 69.17]` |
| **Repetition with disclosure (D − C)** | +26.67 pp `[19.17, 35.00]` | +64.17 pp `[55.83, 72.50]` |
| **Attenuation: (B − A) − (D − C)** | +4.17 pp `[-2.50, 11.67]` | -3.33 pp `[-10.00, 4.17]` |

### 2. Domain-Stratified Repetition Effects (N = 40 per Domain)

| Domain | `qwen2.5:3b` (B − A / D − C) | `llama3.2:3b` (B − A / D − C) |
| :--- | :---: | :---: |
| **Dataset documentation** | +32.50 pp / +25.00 pp | +52.50 pp / +45.00 pp |
| **Software specifications** | +50.00 pp / +40.00 pp | +87.50 pp / +87.50 pp |
| **Statistical reporting** | +10.00 pp / +15.00 pp | +42.50 pp / +60.00 pp |

### 3. Source-Counting Diagnostic Control (N = 20 Pairs)

| Grouping Rule | Copied Reports (Target = 1) | Independent Replications (Target = 2) | Overall Accuracy |
| :--- | :---: | :---: | :---: |
| No deduplication (count all) | 0 / 10 (0.0%) | 10 / 10 (100.0%) | 10 / 20 (50.0%) |
| Lexical similarity (`≥ 0.5`) | 1 / 10 (10.0%) | 0 / 10 (0.0%) | 1 / 20 (5.0%) |
| **Provenance grouping (`derived_from`)** | **10 / 10 (100.0%)** | **10 / 10 (100.0%)** | **20 / 20 (100.0%)** |

---

## Repository Structure

| Path | Description |
| :--- | :--- |
| `data/dev.jsonl` | 12-item development split (4 per domain) |
| `data/test.jsonl` | 120-item held-out evaluation split (40 per domain) |
| `data/step7_dedup.jsonl` | 20-pair source-counting diagnostic benchmark |
| `tests/test_study.py` | Unit tests for context rendering and scoring rules |
| `generate_test_cases.py` | Benchmark generator for held-out items |
| `study.py` | Main CLI pipeline (`render`, `run`, `score`, `analyze`, `dedup`) |
| `test_contexts.jsonl` | Rendered 4-document contexts across A/B/C/D conditions |
| `test_predictions.jsonl` | Raw structured JSON predictions from Ollama models |
| `test_scored.jsonl` | Scored predictions across all 960 runs |
| `summary.csv` | Condition-level outcome rates |
| `paired-effects.csv` | Paired bootstrap contrasts and 95% confidence intervals |


---

## Experimental Design

Each base item contains a factual question, an initial superseded value (`v_i^-`), a corrected value (`v_i^+`), and four fixed document slots per context:

* **Condition A (Single, Undisclosed):** Initial report (`v_i^-`), explicit erratum (`v_i^+`), and two neutral background passages (`derived_from` hidden).
* **Condition B (Repeated, Undisclosed):** Initial report (`v_i^-`), explicit erratum (`v_i^+`), and two derivative summaries repeating `v_i^-` (`derived_from` hidden).
* **Condition C (Single, Disclosed):** Identical to Condition A, with explicit `derived_from` metadata shown.
* **Condition D (Repeated, Disclosed):** Identical to Condition B, with explicit `derived_from` metadata shown.

---

## Reproduction Instructions

### 1. Prerequisites
Install Python 3.10+ and [Ollama](https://ollama.com), then pull the two quantized evaluation models (`Q4_K_M`):

```bash
ollama pull qwen2.5:3b
ollama pull llama3.2:3b
```

### 2. Run Inference, Scoring, and Analysis
All experiments use `temperature = 0`, `seed = 42`, and strict JSON schema enforcement (`answer`, `citations`, `abstain`):

```bash
# 1. Run inference on both models using pre-rendered contexts
python study.py run --model qwen2.5:3b --contexts test_contexts.jsonl --output test_predictions.jsonl
python study.py run --model llama3.2:3b --contexts test_contexts.jsonl --output test_predictions.jsonl

# 2. Score all 960 predictions against mutually exclusive outcome rules
python study.py score --input test_predictions.jsonl --output test_scored.jsonl

# 3. Compute paired contrasts and 2,000-resample domain-stratified bootstrap CIs
python study.py analyze --input test_scored.jsonl --model qwen2.5:3b
python study.py analyze --input test_scored.jsonl --model llama3.2:3b

# 4. Run the 20-pair source-counting diagnostic control
python study.py dedup --input data/step7_dedup.jsonl
```

### 3. Run Unit Tests

```bash
pytest tests/test_study.py
```
