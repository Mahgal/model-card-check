#!/usr/bin/env python3
"""Audit a Hugging Face-style model card for completeness before you ship it.

Checks the things a downstream user actually needs before trusting a model:
a license, what the model is, how long its context is, what it is for, where
it fails, how it was evaluated, and what it was trained on. Scores the card
0-100 and lists every gap with a severity.

Stdlib only. Exit code 1 when a critical item (license) is missing or the
score falls below --min-score (default 60), else 0.
"""

import argparse
import re
import sys
from pathlib import Path

CHECKS = [
    # (id, label, weight, critical)
    ("license", "License stated", 20, True),
    ("architecture", "Architecture / model type stated", 10, False),
    ("context", "Context length stated", 10, False),
    ("intended_use", "Intended use section", 10, False),
    ("limitations", "Limitations section", 10, False),
    ("evaluation", "Evaluation results with numbers", 15, False),
    ("training_data", "Training data described", 10, False),
    ("languages", "Languages listed", 5, False),
    ("safety", "Safety / bias notes", 5, False),
    ("usage", "Usage example (code block)", 5, False),
]

LICENSE_WORDS = ("apache", "mit license", "bsd", "gpl", "cc-by", "cc by",
                 "creative commons", "llama community", "openrail", "mpl")
ARCH_WORDS = ("transformer", "decoder", "encoder", "moe", "mixture-of-experts",
              "mixture of experts", "dense", "architecture", "layers")
CONTEXT_RE = re.compile(r"(\d{1,3}(?:,\d{3})*|\d+)\s*(k|m)?\s*(token|tokens|context)", re.I)
EVAL_WORDS = ("benchmark", "mmlu", "accuracy", "score", "perplexity", "evaluation", "results")
DATA_WORDS = ("training data", "trained on", "dataset", "corpus", "tokens of")
SAFETY_WORDS = ("bias", "safety", "harm", "risk", "misuse", "red team", "red-team")


def split_frontmatter(text):
    """Return (frontmatter_dict, body). Frontmatter parser is deliberately
    small: top-level ``key: value`` pairs and inline ``[a, b]`` lists."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    raw = text[3:end]
    body = text[end + 4:]
    meta = {}
    for line in raw.splitlines():
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m:
            meta[m.group(1).lower()] = m.group(2).strip()
    return meta, body


def has_section(body, *names):
    lowered = body.lower()
    return any(re.search(r"^#{1,6}\s+.*" + re.escape(n), lowered, re.M) or n in lowered
               for n in names)


def check_card(text):
    meta, body = split_frontmatter(text)
    lowered = text.lower()
    results = {}

    license_meta = meta.get("license", "").strip(" '\"")
    results["license"] = bool(license_meta) or any(w in lowered for w in LICENSE_WORDS)
    results["architecture"] = any(w in lowered for w in ARCH_WORDS)
    results["context"] = bool(CONTEXT_RE.search(text))
    results["intended_use"] = has_section(body, "intended use", "use cases", "what it is for")
    results["limitations"] = has_section(body, "limitation", "out-of-scope", "out of scope")
    has_numbers = bool(re.search(r"\d+(\.\d+)?\s*%", text)) or bool(re.search(r"\|\s*\d", text))
    results["evaluation"] = any(w in lowered for w in EVAL_WORDS) and has_numbers
    results["training_data"] = any(w in lowered for w in DATA_WORDS)
    lang_meta = meta.get("language", "")
    results["languages"] = bool(lang_meta.strip("[] '\"")) or "languages" in lowered
    results["safety"] = any(w in lowered for w in SAFETY_WORDS)
    results["usage"] = "```" in body
    return results


def score(results):
    total = 0
    for cid, _label, weight, _crit in CHECKS:
        if results.get(cid):
            total += weight
    return total


def render(path_name, results, min_score):
    lines = [f"model card audit: {path_name}", ""]
    lines.append(f"{'check':<38} {'weight':>6}  status")
    lines.append("-" * 58)
    for cid, label, weight, critical in CHECKS:
        ok = results.get(cid, False)
        mark = "PASS" if ok else ("MISSING (critical)" if critical else "MISSING")
        lines.append(f"{label:<38} {weight:>6}  {mark}")
    lines.append("-" * 58)
    total = score(results)
    missing = [label for cid, label, _w, _c in CHECKS if not results.get(cid)]
    lines.append(f"score: {total}/100 (minimum {min_score})")
    if missing:
        lines.append("fix before publishing:")
        for label in missing:
            lines.append(f"  - {label}")
    critical_missing = any(crit and not results.get(cid) for cid, _l, _w, crit in CHECKS)
    passed = not critical_missing and total >= min_score
    lines.append("")
    lines.append(f"result: {'PASS' if passed else 'FAIL'}"
                 + (" (critical item missing)" if critical_missing else ""))
    return "\n".join(lines), passed


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit a model card for completeness.")
    parser.add_argument("path", help="model card markdown file")
    parser.add_argument("--min-score", type=int, default=60)
    args = parser.parse_args(argv)
    try:
        text = Path(args.path).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"cannot read {args.path}: {exc}", file=sys.stderr)
        return 2
    results = check_card(text)
    out, passed = render(Path(args.path).name, results, args.min_score)
    print(out)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
