# Experimental Results Summary

This document summarizes the aggregated evaluation results of the original project. Raw data, generated predictions, and confidential samples are not included.

## Dataset Statistics

The original dataset contained 8,237 instruction-style samples across two major task groups.

| Task Group | Task ID | Description | Samples | Ratio |
|---|---|---:|---:|---:|
| Task 1 | task1_1 | Rule generation | 516 | 6.3% |
| Task 1 | task1_2 | Logical reasoning | 881 | 10.7% |
| Task 1 | task1_3 | Experience summarization | 597 | 7.2% |
| Task 1 | task1_4 | Risk identification | 247 | 3.0% |
| Task 2 | task2_1 | Rule generation | 1489 | 18.1% |
| Task 2 | task2_2 | Logical reasoning | 2184 | 26.5% |
| Task 2 | task2_3 | Experience summarization | 1613 | 19.6% |
| Task 2 | task2_4 | Risk identification | 710 | 8.6% |
| Total | - | - | 8237 | 100% |

## Token Length Statistics

| Task Series | Mean | Median | 90% Percentile | 95% Percentile | 99% Percentile |
|---|---:|---:|---:|---:|---:|
| Task 1 | 1193.4 | 950.0 | 2057 | 2716 | 4707 |
| Task 2 | 511.1 | 435.0 | 948 | 1164 | 1814 |

Task 1 showed a heavier long-tail distribution, while Task 2 was more concentrated and easier to fit.

## Main Evaluation Results

| Task | Strategy | BLEU-4 (%) | ROUGE-L (%) | LLM Score |
|---|---|---:|---:|---:|
| Task 1 | Qwen3-Base | 5.27 | 8.34 | 5.17 |
| Task 1 | Independent FT Epoch 1 | 18.30 | 27.41 | 5.28 |
| Task 1 | Independent FT Epoch 2 | 26.39 | 34.30 | 5.67 |
| Task 1 | Joint FT Epoch 1 | 24.48 | 38.48 | 6.24 |
| Task 1 | Joint FT Fixed Epoch 2 | 24.51 | 38.24 | 7.13 |
| Task 2 | Qwen3-Base | 2.50 | 4.61 | 4.90 |
| Task 2 | Independent FT Epoch 1 | 34.94 | 50.51 | 7.73 |
| Task 2 | Independent FT Epoch 2 | 19.21 | 23.89 | 4.57 |
| Task 2 | Joint FT Epoch 1 | 33.68 | 22.59 | 7.88 |
| Task 2 | Joint FT Fixed Epoch 2 | 33.50 | 23.02 | 7.84 |

## Human Verification and LLM Judge Consistency

A sample-level consistency check was conducted on the Joint Fixed-Epoch 2 model. The machine score used 8 as the usability threshold.

### Task 1 Confusion Matrix, N = 29

|  | Expert Usable | Expert Not Usable |
|---|---:|---:|
| Machine Usable, score >= 8 | 16 | 4 |
| Machine Not Usable, score < 8 | 2 | 7 |

### Task 2 Confusion Matrix, N = 30

|  | Expert Usable | Expert Not Usable |
|---|---:|---:|
| Machine Usable, score >= 8 | 22 | 3 |
| Machine Not Usable, score < 8 | 1 | 4 |

## Observations

1. Fine-tuning significantly improved both Task 1 and Task 2 compared with the base model.
2. Independent Task 2 fine-tuning showed strong Epoch 1 performance but degraded at Epoch 2, suggesting overfitting or template-style degeneration.
3. Joint fine-tuning produced more stable LLM-judge scores across both task groups.
4. Task 1 benefited from joint training because Task 2 provided shared domain terminology and formatting patterns.
5. Repetition penalty and low-temperature decoding helped reduce repetitive generation in long-sequence or truncated-input cases.