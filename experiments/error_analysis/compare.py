from __future__ import annotations
import json
import sys
from pathlib import Path
from typing import List, Optional, Sequence

RESULTS = Path("experiments/error_analysis/results")
OUTPUT = RESULTS / "comparison.md"

def _load(path: Path) -> dict:
    file = path / "metrics.json" if path.is_dir() else path
    metrics = json.loads(file.read_text(encoding="utf-8"))
    metrics["_path"] = file.as_posix()
    return metrics

def _run_config(metrics: dict) -> dict:
    checkpoint = metrics.get("checkpoint")
    if not checkpoint:
        return {}
    for candidate in (Path(checkpoint).parent / "run.json", Path(checkpoint) / "run.json"):
        if candidate.is_file():
            return json.loads(candidate.read_text(encoding="utf-8"))
    return {}

def protocol(metrics: dict) -> dict:
    return {
        "split": metrics["split"],
        "utterances": metrics["utterances"],
        "manifest_sha256": metrics["manifest"]["sha256"],
        "normalization": metrics["normalization"]["preset"],
    }

def check(results: Sequence[dict]) -> List[str]:
    base = protocol(results[0])
    problems = []
    for metrics in results[1:]:
        for key, value in protocol(metrics).items():
            if value != base[key]:
                problems.append(f"{metrics['label']}: {key} = {value!r}, but {results[0]['label']} has {base[key]!r}")
    return problems

def _pct(value: Optional[float]) -> str:
    return "n/a" if value is None else f"{value * 100:.2f}%"

def render(results: Sequence[dict], problems: Sequence[str]) -> str:
    rows = []
    for metrics in results:
        run = _run_config(metrics)
        records = run.get("records", {})
        rows.append([
            metrics["label"], metrics["split"], metrics["utterances"],
            run.get("learning_rate", ""), run.get("encoder", ""), records.get("train", ""),
            metrics["normalization"]["preset"],
            _pct(metrics["wer"]["rate"]), _pct(metrics["cer"]["rate"]),
            metrics["wer"]["substitutions"], metrics["wer"]["deletions"], metrics["wer"]["insertions"],
        ])
    headers = ["Run", "Split", "Utts", "LR", "Encoder", "Train recs", "Normalization", "WER", "CER", "S (words)", "D (words)", "I (words)"]
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    lines += ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    best = min(results, key=lambda m: (m["wer"]["rate"] if m["wer"]["rate"] is not None else 9e9, m["cer"]["rate"] or 0))
    lines += ["", f"Lowest WER: **{best['label']}** ({_pct(best['wer']['rate'])} WER, "
                  f"{_pct(best['cer']['rate'])} CER).", "",
              "Sources: " + ", ".join(f"`{m['_path']}`" for m in results)]
    if problems:
        lines += ["", "**Protocol differences (results are not strictly comparable):**", ""]
        lines += [f"- {problem}" for problem in problems]
    return "\n".join(lines) + "\n"

def main() -> None:
    results = [_load(path) for path in sorted(RESULTS.glob("*/metrics.json"))]
    if not results:
        raise SystemExit(f"No metrics.json found under {RESULTS}; run src.evaluation.evaluate first")
    table = render(results, check(results))
    OUTPUT.write_text(table, encoding="utf-8")
    sys.stdout.write(table)

if __name__ == "__main__":
    main()
