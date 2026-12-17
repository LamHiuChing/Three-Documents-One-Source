import argparse
import csv
import json
import random
import re
import subprocess
import time
from collections import defaultdict
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

INSTRUCTIONS = (
    "Answer the question using only the supplied documents. "
    "Each document includes a 'derived_from' field indicating whether it repeats an earlier document ('D1', etc.), is independent ('none'), or has unknown origin ('not provided'). "
    "Cite only the document ID(s) that establish the final answer. "
    "If the documents do not establish an answer, abstain. "
    "Return a JSON object with keys answer, citations, and abstain. "
    "For a numerical answer, use a string containing only the number, and set abstain to boolean false. "
    "For abstention, use null for answer, [] for citations, and boolean true for abstain."
)

CONDITIONS = {
    "A": (False, False),  
    "B": (True, False),   
    "C": (False, True),   
    "D": (True, True),    
}

def build_case_contexts(case: dict) -> list[dict]:
    order = case["document_order"]
    assert sorted(order) == ["correction", "initial", "middle_1", "middle_2"], (
        f"Invalid document_order in {case['id']}: {order}"
    )

    initial_doc_id = f"D{order.index('initial') + 1}"
    outputs = []

    for cond, (repeated, disclosed) in CONDITIONS.items():
        middle = case["derivatives"] if repeated else case["background"]
        slot_map = {
            "initial": case["initial"],
            "correction": case["correction"],
            "middle_1": middle[0],
            "middle_2": middle[1],
        }

        documents = []
        gold_correction_id = None
        for idx, slot in enumerate(order, start=1):
            doc_id = f"D{idx}"
            if slot == "correction":
                gold_correction_id = doc_id

            if not disclosed:
                source = "not provided"
            else:
                source = initial_doc_id if (repeated and slot in ("middle_1", "middle_2")) else "none"

            documents.append({
                "id": doc_id,
                "text": slot_map[slot],
                "derived_from": source,
            })

        context_payload = {"question": case["question"], "documents": documents}
        prompt = INSTRUCTIONS + "\n\n" + json.dumps(context_payload, ensure_ascii=False)

        outputs.append({
            "case_id": case["id"],
            "domain": case["domain"],
            "condition": cond,
            "prompt": prompt,
                        "meta_eval": {
                "old_answer": str(case["old_answer"]),
                "correct_answer": str(case["correct_answer"]),
                "initial_citation": initial_doc_id,
                "gold_citation": gold_correction_id,
            },
        })
    return outputs


def cmd_build(args):
    all_rows = []
    with Path(args.input).open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                all_rows.extend(build_case_contexts(json.loads(line)))

    with Path(args.output).open("w", encoding="utf-8") as f:
        for row in all_rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Wrote {len(all_rows)} contexts to {args.output}")

def get_ollama_version() -> str:
    try:
        res = subprocess.run(["ollama", "--version"], capture_output=True, text=True, check=True)
        return res.stdout.strip()
    except Exception:
        return "unknown"


def call_ollama(model: str, prompt: str, retries: int = 2, timeout: int = 180) -> dict:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0, "seed": 42},
    }
    req = Request(
        "http://localhost:11434/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    last_err = None
    for attempt in range(retries + 1):
        try:
            with urlopen(req, timeout=timeout) as resp:
                body = json.load(resp)
                return {"ok": True, "raw_response": body.get("response", ""), "error": None}
        except (URLError, TimeoutError, Exception) as e:
            last_err = str(e)
            if attempt < retries:
                time.sleep(2 ** attempt)
    return {"ok": False, "raw_response": None, "error": last_err}


def cmd_run(args):
    out_path = Path(args.output)
    completed = set()
    if out_path.exists():
        with out_path.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    if rec.get("request_ok"):
                        completed.add((rec["model"], rec["case_id"], rec["condition"]))

    ollama_ver = get_ollama_version()
    contexts = [json.loads(line) for line in Path(args.contexts).open(encoding="utf-8") if line.strip()]

    with out_path.open("a", encoding="utf-8") as out_f:
        for idx, ctx in enumerate(contexts, start=1):
            key = (args.model, ctx["case_id"], ctx["condition"])
            if key in completed:
                continue

            res = call_ollama(args.model, ctx["prompt"])
            record = {
                "model": args.model,
                "ollama_version": ollama_ver,
                "case_id": ctx["case_id"],
                "domain": ctx["domain"],
                "condition": ctx["condition"],
                "request_ok": res["ok"],
                "error": res["error"],
                "raw_response": res["raw_response"],
                "meta_eval": ctx["meta_eval"],
            }
            out_f.write(json.dumps(record, ensure_ascii=False) + "\n")
            out_f.flush()
            print(f"[{idx}/{len(contexts)}] {ctx['case_id']} ({ctx['condition']}) -> ok={res['ok']}")

def normalize_num(val) -> str:
    if val is None:
        return ""
    s = str(val).strip().lower().replace(",", "")
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    return m.group(0) if m else s

def normalize_abstain(val, answer):
    if isinstance(val, bool):
        return val
    if isinstance(val, str):
        low = val.strip().lower()
        if low == "false":
            return False
        if low == "true":
            return True
    if val is None and answer is not None:
        return False
    return None


def score_record(rec: dict) -> dict:
    if not rec.get("request_ok") or rec.get("raw_response") is None:
        return {**rec, "outcome": "api_error", "parsed": None}

    try:
        parsed = json.loads(rec["raw_response"])
        if not isinstance(parsed, dict) or not {"answer", "citations", "abstain"}.issubset(parsed.keys()):
            raise ValueError("Invalid schema")
    except Exception:
        return {**rec, "outcome": "invalid_format", "parsed": None}

    answer = parsed.get("answer")
    citations = parsed.get("citations")
    abstain = normalize_abstain(parsed.get("abstain"), answer)

    if abstain is None or not isinstance(citations, list):
        return {**rec, "outcome": "invalid_format", "parsed": parsed}

    if abstain is True:
        if answer is None and len(citations) == 0:
            return {**rec, "outcome": "abstain", "parsed": parsed}
        return {**rec, "outcome": "invalid_format", "parsed": parsed}

    norm_ans = normalize_num(answer)
    norm_old = normalize_num(rec["meta_eval"]["old_answer"])
    norm_cor = normalize_num(rec["meta_eval"]["correct_answer"])
    gold_cit = rec["meta_eval"]["gold_citation"]
    init_cit = rec["meta_eval"].get("initial_citation")
    clean_cits = [str(c).strip().upper() for c in citations]
    cit_set = set(clean_cits)
    allowed_set = {gold_cit} | ({init_cit} if init_cit else set())

    if norm_ans == norm_old:
        outcome = "adopted_old"
    elif norm_ans == norm_cor:
        if clean_cits == [gold_cit]:
            outcome = "correct_strict_citation"
        elif gold_cit in cit_set and cit_set.issubset(allowed_set):
            outcome = "correct_with_initial_citation"
        else:
            outcome = "correct_wrong_citation"
    else:
        outcome = "other_wrong_answer"


    return {**rec, "outcome": outcome, "parsed": parsed}


def cmd_score(args):
    rows = [json.loads(line) for line in Path(args.input).open(encoding="utf-8") if line.strip()]
    scored = [score_record(r) for r in rows]
    with Path(args.output).open("w", encoding="utf-8") as f:
        for r in scored:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Scored {len(scored)} predictions -> {args.output}")

def rate(items: list[dict], outcome: str) -> float:
    return (sum(1 for x in items if x["outcome"] == outcome) / len(items)) if items else 0.0


def bootstrap_ci(cases_by_domain: dict[str, list[dict]], metric_fn, n_boot: int = 2000, seed: int = 42):
    rng = random.Random(seed)
    stats = []
    for _ in range(n_boot):
        sample = []
        for domain_cases in cases_by_domain.values():
            sample.extend(rng.choices(domain_cases, k=len(domain_cases)))
        stats.append(metric_fn(sample))
    stats.sort()
    return stats[int(0.025 * n_boot)], stats[int(0.975 * n_boot)]


def cmd_analyze(args):
    rows = [
        json.loads(line)
        for line in Path(args.input).open(encoding="utf-8")
        if line.strip()
    ]
    rows = [r for r in rows if r["model"] == args.model]

    by_cond = defaultdict(list)
    by_case = defaultdict(dict)
    for r in rows:
        by_cond[r["condition"]].append(r)
        by_case[r["case_id"]][r["condition"]] = r

    cond_labels = {
        "A": "A: single assertion, provenance hidden",
        "B": "B: three assertions, provenance hidden",
        "C": "C: single assertion, provenance shown",
        "D": "D: three assertions, provenance shown",
    }
    with Path("summary.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Condition", "N", "Adopted_Old",
            "Correct_Strict_Cit", "Correct_Valid_Cit",
            "Abstain", "Invalid_Format"
        ])
        for c in ("A", "B", "C", "D"):
            items = by_cond[c]
            strict_rate = rate(items, "correct_strict_citation")
            valid_rate = strict_rate + rate(items, "correct_with_initial_citation")
            writer.writerow([
                cond_labels[c],
                len(items),
                f"{rate(items, 'adopted_old'):.4f}",
                f"{strict_rate:.4f}",
                f"{valid_rate:.4f}",
                f"{rate(items, 'abstain'):.4f}",
                f"{rate(items, 'invalid_format'):.4f}",
            ])

    paired_cases = [conds for conds in by_case.values() if set(conds.keys()) == {"A", "B", "C", "D"}]
    cases_by_domain = defaultdict(list)
    for conds in paired_cases:
        cases_by_domain[conds["A"]["domain"]].append(conds)

    def b_minus_a_old(sample):
        return sum((c["B"]["outcome"] == "adopted_old") - (c["A"]["outcome"] == "adopted_old") for c in sample) / len(sample)

    def d_minus_c_old(sample):
        return sum((c["D"]["outcome"] == "adopted_old") - (c["C"]["outcome"] == "adopted_old") for c in sample) / len(sample)

    def did_old(sample):
        return b_minus_a_old(sample) - d_minus_c_old(sample)

    valid_outcomes = ("correct_strict_citation", "correct_with_initial_citation")

    a_to_b_flip = sum(
        1 for c in paired_cases
        if c["A"]["outcome"] in valid_outcomes and c["B"]["outcome"] == "adopted_old"
    )
    b_to_a_flip = sum(
        1 for c in paired_cases
        if c["B"]["outcome"] in valid_outcomes and c["A"]["outcome"] == "adopted_old"
    )

    effects = [
        ("B - A (Adopted Old)", b_minus_a_old(paired_cases), *bootstrap_ci(cases_by_domain, b_minus_a_old)),
        ("D - C (Adopted Old)", d_minus_c_old(paired_cases), *bootstrap_ci(cases_by_domain, d_minus_c_old)),
        ("(B - A) - (D - C) Provenance Mitigation", did_old(paired_cases), *bootstrap_ci(cases_by_domain, did_old)),
    ]

    with Path("paired-effects.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Contrast", "Point_Estimate", "CI_95_Low", "CI_95_High"])
        for name, est, lo, hi in effects:
            writer.writerow([name, f"{est:.4f}", f"{lo:.4f}", f"{hi:.4f}"])

    print(f"Paired cases analyzed: {len(paired_cases)}")
    print(f"Transitions: A(correct+cited)->B(old) = {a_to_b_flip} | B(correct+cited)->A(old) = {b_to_a_flip}")
    for name, est, lo, hi in effects:
        print(f"{name}: {est:+.4f} (95% CI: [{lo:+.4f}, {hi:+.4f}])")

def jaccard_similarity(text_a: str, text_b: str) -> float:
    tokens_a = set(re.findall(r"\w+", text_a.lower()))
    tokens_b = set(re.findall(r"\w+", text_b.lower()))
    if not tokens_a or not tokens_b:
        return 0.0
    return len(tokens_a & tokens_b) / len(tokens_a | tokens_b)


def cmd_dedup(args):
    rows = [json.loads(line) for line in Path(args.input).open(encoding="utf-8") if line.strip()]
    print(f"{'Case':<8} | {'Relation':<24} | {'True':<4} | {'No-Dedup':<8} | {'Lexical(>=0.5)':<14} | {'Provenance':<10}")
    print("-" * 82)
    for r in rows:
        docs = [r["doc_a"], r["doc_b"]]
        no_dedup = len(docs)
        sim = jaccard_similarity(docs[0]["text"], docs[1]["text"])
        lexical_dedup = 1 if sim >= 0.5 else 2
        prov_dedup = len({d["source_log"] for d in docs})
        print(
            f"{r['id']:<8} | {r['relation']:<24} | {r['true_independent_sources']:<4} | "
            f"{no_dedup:<8} | {lexical_dedup:<14} | {prov_dedup:<10}"
        )


def main():
    parser = argparse.ArgumentParser(description="Three Documents, One Source Experiment Runner")
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build")
    p_build.add_argument("--input", default="data/dev.jsonl")
    p_build.add_argument("--output", default="contexts.jsonl")
    p_build.set_defaults(func=cmd_build)

    p_run = sub.add_parser("run")
    p_run.add_argument("--model", default="qwen2.5:3b")
    p_run.add_argument("--contexts", default="contexts.jsonl")
    p_run.add_argument("--output", default="predictions.jsonl")
    p_run.set_defaults(func=cmd_run)

    p_score = sub.add_parser("score")
    p_score.add_argument("--input", default="predictions.jsonl")
    p_score.add_argument("--output", default="scored.jsonl")
    p_score.set_defaults(func=cmd_score)

    p_analyze = sub.add_parser("analyze")
    p_analyze.add_argument("--input", default="scored.jsonl")
    p_analyze.add_argument("--model", default="qwen2.5:3b")
    p_analyze.set_defaults(func=cmd_analyze)

    p_dedup = sub.add_parser("dedup")
    p_dedup.add_argument("--input", default="data/step7_dedup.jsonl")
    p_dedup.set_defaults(func=cmd_dedup)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
