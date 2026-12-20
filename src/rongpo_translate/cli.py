"""Command-line interface for ``rongpo_translate``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rongpo_translate.api import (
    detect_language,
    get_default_translator,
    supported_languages,
    translate,
    translate_batch,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rongpo-translate",
        description="Transparent, dictionary-first MT CLI for Rongpo (rnp).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_tr = sub.add_parser("translate", help="Translate a single string")
    p_tr.add_argument("text", help="Input text to translate")
    p_tr.add_argument("--source", default="auto", help="Source language code (default: auto)")
    p_tr.add_argument("--target", default="rongpo", help="Target language code (default: rongpo)")
    p_tr.add_argument("--script", default="devanagari", choices=["devanagari", "latin", "ipa"])
    p_tr.add_argument(
        "--dialect",
        default="marchha",
        choices=["marchha", "tolchha", "darma", "byansi", "chaudangsi"],
    )
    p_tr.add_argument("--json", action="store_true", help="Emit full JSON TranslationResult")

    p_batch = sub.add_parser("batch", help="Translate a text file line-by-line")
    p_batch.add_argument("input_file", help="Path to UTF-8 text file")
    p_batch.add_argument("--source", default="auto")
    p_batch.add_argument("--target", default="rongpo")
    p_batch.add_argument("--script", default="devanagari", choices=["devanagari", "latin", "ipa"])
    p_batch.add_argument(
        "--dialect",
        default="marchha",
        choices=["marchha", "tolchha", "darma", "byansi", "chaudangsi"],
    )

    p_det = sub.add_parser("detect", help="Detect language of text")
    p_det.add_argument("text")

    sub.add_parser("languages", help="List supported languages and dialects")
    sub.add_parser("stats", help="Show honest lexicon coverage & verification statistics")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "translate":
        res = translate(
            args.text,
            source=args.source,
            target=args.target,
            script=args.script,
            dialect=args.dialect,
        )
        if args.json:
            print(json.dumps(res.to_dict(), ensure_ascii=False, indent=2))
        else:
            print(res.text)
            print(f"[confidence={res.confidence:.2f}, coverage={res.coverage:.2f}, engine={res.engine}]", file=sys.stderr)
            for w in res.warnings:
                print(f"WARNING: {w}", file=sys.stderr)
        return 0

    if args.command == "batch":
        lines = [
            line.strip()
            for line in Path(args.input_file).read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        results = translate_batch(
            lines,
            source=args.source,
            target=args.target,
            script=args.script,
            dialect=args.dialect,
        )
        for res in results:
            print(json.dumps(res.to_dict(), ensure_ascii=False))
        return 0

    if args.command == "detect":
        print(detect_language(args.text))
        return 0

    if args.command == "languages":
        for lang in supported_languages():
            print(f"{lang.code:12s} | ISO={lang.iso_639_3 or '-':4s} | {lang.name}")
        return 0

    if args.command == "stats":
        stats = get_default_translator().lexicon.stats()
        print(json.dumps(stats, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
