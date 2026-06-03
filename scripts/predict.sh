#!/bin/bash

# Sanitized prediction script.
# Replace model_name_or_path and adapter_name_or_path with your own local paths.

llamafactory-cli train \
  --stage sft \
  --do_predict \
  --model_name_or_path /path/to/Qwen3-8B \
  --adapter_name_or_path ./saves/Qwen3-8B/lora/demo_sft/checkpoint-200 \
  --dataset synthetic_work_ticket \
  --dataset_dir ./data \
  --template qwen \
  --finetuning_type lora \
  --cutoff_len 1780 \
  --max_new_tokens 1024 \
  --per_device_eval_batch_size 1 \
  --predict_with_generate \
  --repetition_penalty 1.2 \
  --temperature 0.2 \
  --val_size 0.99 \
  --bf16 \
  --output_dir ./eval_results/demo_prediction