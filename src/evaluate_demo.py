"""
Lightweight evaluation demo for generated text.

Input JSONL format:
{"label": "...", "predict": "..."}

This script computes:
- corpus BLEU-4
- average ROUGE-L F1

The implementation is intentionally lightweight for portfolio demonstration.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from pathlib import Path


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def tokenize(text: str) -> list[str]:
    """
    Character-level tokenization works reasonably for a simple Chinese demo.
    Spaces and line breaks are removed.
    """
    return [ch for ch in text if not ch.isspace()]


def ngrams(tokens: list[str], n: int) -> Counter:
    return Counter(tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1))


def corpus_bleu_4(references: list[str], predictions: list[str]) -> float:
    clipped_counts = [0, 0, 0, 0]
    total_counts = [0, 0, 0, 0]

    ref_len = 0
    pred_len = 0

    for ref, pred in zip(references, predictions):
        ref_tokens = tokenize(ref)
        pred_tokens = tokenize(pred)

        ref_len += len(ref_tokens)
        pred_len += len(pred_tokens)

        for n in range(1, 5):
            ref_ngrams = ngrams(ref_tokens, n)
            pred_ngrams = ngrams(pred_tokens, n)

            clipped = 0
            for gram, count in pred_ngrams.items():
                clipped += min(count, ref_ngrams.get(gram, 0))

            clipped_counts[n - 1] += clipped
            total_counts[n - 1] += max(sum(pred_ngrams.values()), 1)

    precisions = []
    for clipped, total in zip(clipped_counts, total_counts):
        # Smoothing avoids log(0) for tiny demo files.
        precisions.append((clipped + 1) / (total + 1))

    if pred_len == 0:
        return 0.0

    brevity_penalty = 1.0 if pred_len > ref_len else math.exp(1 - ref_len / max(pred_len, 1))
    bleu = brevity_penalty * math.exp(sum(math.log(p) for p in precisions) / 4)
    return bleu * 100


def lcs_length(a: list[str], b: list[str]) -> int:
    dp = [0] * (len(b) + 1)

    for token_a in a:
        prev = 0
        for j, token_b in enumerate(b, start=1):
            temp = dp[j]
            if token_a == token_b:
                dp[j] = prev + 1
            else:
                dp[j] = max(dp[j], dp[j - 1])
            prev = temp

    return dp[-1]


def rouge_l_f1(reference: str, prediction: str) -> float:
    ref_tokens = tokenize(reference)
    pred_tokens = tokenize(prediction)

    if not ref_tokens or not pred_tokens:
        return 0.0

    lcs = lcs_length(ref_tokens, pred_tokens)
    precision = lcs / len(pred_tokens)
    recall = lcs / len(ref_tokens)

    if precision + recall == 0:
        return 0.0

    return 2 * precision * recall / (precision + recall) * 100


def create_demo_predictions(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    rows = [
        {
            "label": "1、在室外区域A设置安全隔离范围，并悬挂警示标识；",
            "predict": "1、在室外区域A设置安全围栏，并悬挂警示标识；",
        },
        {
            "label": "1、在室内区域C的设备Z测控屏处设置工作标识；",
            "predict": "1、在室内区域C的设备Z测控屏设置工作标识；",
        },
    ]

    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_jsonl", type=str, default="./data/synthetic_predictions.jsonl")
    parser.add_argument("--create_demo_jsonl", action="store_true")
    args = parser.parse_args()

    input_path = Path(args.input_jsonl)

    if args.create_demo_jsonl or not input_path.exists():
        create_demo_predictions(input_path)
        print(f"Created demo predictions: {input_path}")

    rows = load_jsonl(input_path)

    references = [row.get("label", "") for row in rows]
    predictions = [row.get("predict", "") for row in rows]

    bleu = corpus_bleu_4(references, predictions)
    rouge_l = sum(rouge_l_f1(ref, pred) for ref, pred in zip(references, predictions)) / max(len(rows), 1)

    print("Evaluation summary")
    print(f"Samples: {len(rows)}")
    print(f"BLEU-4: {bleu:.2f}")
    print(f"ROUGE-L: {rouge_l:.2f}")


if __name__ == "__main__":
    main()