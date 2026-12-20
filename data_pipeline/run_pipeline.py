"""End-to-end data pipeline orchestrator (clean -> normalize -> filter -> split)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from data_pipeline.clean import filter_parallel_pairs
from data_pipeline.normalize_corpus import normalize_corpus_records
from data_pipeline.sources import validate_sources
from data_pipeline.split import leak_free_split


def run_corpus_pipeline(
    input_jsonl: str | Path,
    output_dir: str | Path,
    *,
    target_script: str = "devanagari",
    seed: int = 42,
) -> dict[str, int]:
    """Run clean -> normalize -> quality filter -> leak-free split on a JSONL corpus."""
    in_path = Path(input_jsonl)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    raw_records = [
        json.loads(line)
        for line in in_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    cleaned = filter_parallel_pairs(raw_records)
    normalized = normalize_corpus_records(cleaned, target_script=target_script)
    splits = leak_free_split(normalized, seed=seed)

    counts: dict[str, int] = {}
    for split_name, items in splits.items():
        target = out_dir / f"{split_name}.jsonl"
        with target.open("w", encoding="utf-8") as handle:
            for item in items:
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")
        counts[split_name] = len(items)
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Rongpo data pipeline CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("validate-sources", help="Validate SOURCES.csv")

    p_run = sub.add_parser("process", help="Clean, normalize, filter, and split a JSONL corpus")
    p_run.add_argument("input_jsonl", help="Path to input JSONL with source_text & target_text")
    p_run.add_argument("output_dir", help="Directory to write train/dev/test JSONL files")
    p_run.add_argument("--script", default="devanagari")
    p_run.add_argument("--seed", type=int, default=42)

    args = parser.parse_args()
    if args.command == "validate-sources":
        errs = validate_sources()
        if errs:
            for err in errs:
                print(f"ERROR: {err}")
            raise SystemExit(1)
        print("SOURCES.csv is valid.")
    elif args.command == "process":
        counts = run_corpus_pipeline(args.input_jsonl, args.output_dir, target_script=args.script, seed=args.seed)
        print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
