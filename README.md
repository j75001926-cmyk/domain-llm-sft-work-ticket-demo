# Domain LLM Fine-tuning Demo for Work-Ticket Safety Measure Generation

This repository is a sanitized public portfolio version of a domain-specific large language model fine-tuning project. The original project focused on generating structured safety-measure text from work-location, equipment-description, and work-content information in an electrical work-ticket scenario.

The project was built with Qwen3-8B and LoRA-based supervised fine-tuning. Due to confidentiality requirements, this repository does not include raw business data, real equipment names, real work-ticket records, generated prediction files, model checkpoints, LoRA adapter weights, or API keys. All sample data in this repository is synthetic and is used only to demonstrate the data format, preprocessing logic, training configuration, inference workflow, and evaluation design.

## Project Highlights

* Built instruction-style datasets for eight domain-specific generation subtasks.
* Converted semi-structured RPA-exported records into supervised fine-tuning samples.
* Fine-tuned Qwen3-8B with LoRA under limited GPU memory constraints.
* Compared single-task fine-tuning and multi-task joint fine-tuning.
* Analyzed long-sequence truncation and repetitive generation behavior.
* Improved inference stability with repetition penalty and low-temperature decoding.
* Designed an evaluation pipeline combining BLEU-4, ROUGE-L, LLM-as-judge scoring, and human verification.
* Conducted consistency analysis between automated scoring and expert judgment.

## Task Design

The original project decomposed the work-ticket generation problem into eight instruction-tuning subtasks.

| Group  | Task ID | Goal                                                                                      |
| ------ | ------- | ----------------------------------------------------------------------------------------- |
| Task 1 | task1_1 | Generate workplace-related safety measures for first-type work tickets                    |
| Task 1 | task1_2 | Generate switch, disconnector, air-switch, power-source, and prohibition-related measures |
| Task 1 | task1_3 | Generate general safety measures for high-risk work conditions                            |
| Task 1 | task1_4 | Generate dedicated supervision content                                                    |
| Task 2 | task2_1 | Generate workplace-related safety measures for second-type work tickets                   |
| Task 2 | task2_2 | Generate working-condition and operation-prohibition measures                             |
| Task 2 | task2_3 | Generate general safety measures                                                          |
| Task 2 | task2_4 | Generate dedicated supervision content                                                    |

## Dataset Statistics

The original dataset contained 8,237 instruction-style samples. Only aggregated statistics are shown here.

| Task Group | Task ID |              Description | Samples | Ratio |
| ---------- | ------- | -----------------------: | ------: | ----: |
| Task 1     | task1_1 |          Rule generation |     516 |  6.3% |
| Task 1     | task1_2 |        Logical reasoning |     881 | 10.7% |
| Task 1     | task1_3 | Experience summarization |     597 |  7.2% |
| Task 1     | task1_4 |      Risk identification |     247 |  3.0% |
| Task 2     | task2_1 |          Rule generation |    1489 | 18.1% |
| Task 2     | task2_2 |        Logical reasoning |    2184 | 26.5% |
| Task 2     | task2_3 | Experience summarization |    1613 | 19.6% |
| Task 2     | task2_4 |      Risk identification |     710 |  8.6% |
| Total      | -       |                        - |    8237 |  100% |

## Token Length Analysis

Task 1 showed a heavier long-tail distribution, while Task 2 was shorter and more concentrated.

| Task Series |   Mean | Median | 90% Percentile | 95% Percentile | 99% Percentile |
| ----------- | -----: | -----: | -------------: | -------------: | -------------: |
| Task 1      | 1193.4 |  950.0 |           2057 |           2716 |           4707 |
| Task 2      |  511.1 |  435.0 |            948 |           1164 |           1814 |

This difference motivated the comparison between independent fine-tuning and joint multi-task fine-tuning.

## Method

The project compared three training strategies:

1. Task 1 independent LoRA fine-tuning.
2. Task 2 independent LoRA fine-tuning.
3. Joint fine-tuning with mixed Task 1 and Task 2 data.

The final system used a unified LoRA adapter trained on mixed data. The joint strategy helped the model learn shared domain terminology and formatting patterns while reducing overfitting on simpler task templates.

## Training Configuration

The main training setup used LLaMA-Factory with Qwen3-8B.

| Item                | Setting                                   |
| ------------------- | ----------------------------------------- |
| Base model          | Qwen3-8B                                  |
| Fine-tuning method  | LoRA                                      |
| LoRA target modules | q_proj, v_proj                            |
| LoRA rank           | 32                                        |
| LoRA alpha          | 128                                       |
| Learning rate       | 5e-5                                      |
| Scheduler           | cosine                                    |
| Cutoff length       | 1780                                      |
| Precision           | bf16                                      |
| Acceleration        | gradient checkpointing, Flash Attention 2 |

## Training Dynamics

### Task 1 Independent Fine-tuning

![Task 1 Training Loss](assets/loss_curve_task1_01.png)

### Task 2 Independent Fine-tuning

![Task 2 Training Loss](assets/loss_curve_task1_01.png)

### Joint Fine-tuning

![Joint Fine-tuning Loss](assets/loss_curve_fixepoch2_01.png)

## Evaluation Results

The following table summarizes the main evaluation results. Raw predictions and real samples are not included.

| Task   | Strategy               | BLEU-4 (%) | ROUGE-L (%) | LLM Score |
| ------ | ---------------------- | ---------: | ----------: | --------: |
| Task 1 | Qwen3-Base             |       5.27 |        8.34 |      5.17 |
| Task 1 | Independent FT Epoch 1 |      18.30 |       27.41 |      5.28 |
| Task 1 | Independent FT Epoch 2 |      26.39 |       34.30 |      5.67 |
| Task 1 | Joint FT Epoch 1       |      24.48 |       38.48 |      6.24 |
| Task 1 | Joint FT Fixed Epoch 2 |      24.51 |       38.24 |      7.13 |
| Task 2 | Qwen3-Base             |       2.50 |        4.61 |      4.90 |
| Task 2 | Independent FT Epoch 1 |      34.94 |       50.51 |      7.73 |
| Task 2 | Independent FT Epoch 2 |      19.21 |       23.89 |      4.57 |
| Task 2 | Joint FT Epoch 1       |      33.68 |       22.59 |      7.88 |
| Task 2 | Joint FT Fixed Epoch 2 |      33.50 |       23.02 |      7.84 |

### LLM Judge Scores

![LLM Judge Scores](assets/llm_scores_bar.png)

### Text-Metric Comparison

![NLP Metrics](assets/nlp_metrics_line.png)

## Repository Structure

```text
.
├── assets/
│   ├── llm_scores_bar.png
│   ├── loss_curve_fixepoch2.png
│   ├── loss_curve_task1.png
│   ├── loss_curve_task2.png
│   └── nlp_metrics_line.png
├── configs/
│   └── qwen3_lora_sft.yaml
├── data/
│   ├── dataset_info.json
│   └── synthetic_samples.json
├── docs/
│   ├── privacy_statement.md
│   └── results_summary.md
├── scripts/
│   ├── predict.sh
│   └── train_sft.sh
├── src/
│   ├── evaluate_demo.py
│   ├── instructions_demo.py
│   ├── llm_judge_demo.py
│   └── preprocess_demo.py
├── .gitignore
├── README.md
└── requirements.txt
```

## How to Run the Demo Scripts

Create synthetic instruction samples from a demo CSV:

```bash
python src/preprocess_demo.py --ticket_type task1 --create_demo_csv
python src/preprocess_demo.py --ticket_type task2 --create_demo_csv --input_csv ./data/synthetic_raw_task2.csv --output_json ./data/synthetic_task2_from_csv.json
```

Run lightweight evaluation on synthetic prediction data:

```bash
python src/evaluate_demo.py --create_demo_jsonl
```

Run LLM-as-judge evaluation after setting an API key as an environment variable:

```bash
export DASHSCOPE_API_KEY="your_api_key_here"
python src/llm_judge_demo.py
```

Do not hard-code API keys in source files.

## Privacy Notice

This repository is a public portfolio version of the project. It intentionally excludes confidential data, real business records, generated prediction files, model checkpoints, LoRA adapter weights, and any information that may reveal real equipment names or operational details.

See [docs/privacy_statement.md](docs/privacy_statement.md) for details.
