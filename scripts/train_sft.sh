#!/bin/bash

llamafactory-cli train \
  --stage sft \
  --do_train \
  --model_name_or_path /path/to/Qwen3-8B \
  --dataset synthetic_work_ticket \
  --dataset_dir ./data \
  --template qwen \
  --finetuning_type lora \
  --lora_target q_proj,v_proj \
  --lora_rank 32 \
  --lora_alpha 128 \
  --output_dir ./saves/Qwen3-8B/lora/demo_sft \
  --cutoff_len 1780 \
  --preprocessing_num_workers 8 \
  --dataloader_num_workers 4 \
  --per_device_train_batch_size 2 \
  --gradient_accumulation_steps 8 \
  --lr_scheduler_type cosine \
  --logging_steps 5 \
  --warmup_steps 20 \
  --save_steps 100 \
  --learning_rate 5e-5 \
  --num_train_epochs 1.0 \
  --plot_loss \
  --bf16 \
  --gradient_checkpointing \
  --flash_attn fa2 \
  --overwrite_output_dir