import os
import json
import time
import traceback
import pandas as pd
from tqdm import tqdm
import dashscope
from dashscope import Generation

dashscope.api_key = os.getenv("DASHSCOPE_API_KEY")

if not dashscope.api_key:
    raise RuntimeError("DASHSCOPE_API_KEY is not set. Please configure it as an environment variable.")


def call_qwen_judge(instruction, input_text, label, predict):
    system_prompt = (
        "You are a domain expert. Score the model output against the reference answer. "
        "Return JSON only."
    )

    user_prompt = f"""
Please score the generated safety-measure text.

Scoring dimensions:
1. Entity_Score: entity accuracy, from 1 to 10.
2. Logic_Score: logical completeness, from 1 to 10.
3. Format_Score: format compliance, from 1 to 10.

Instruction:
{instruction}

Input:
{input_text}

Reference:
{label}

Prediction:
{predict}

Return JSON only with:
Entity_Score, Logic_Score, Format_Score, Total_Score, Reason
"""

    response = Generation.call(
        model="qwen-max",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        result_format="message",
        extra_body={"enable_thinking": False},
        timeout=30,
    )

    if response.status_code != 200:
        raise RuntimeError(f"API error: {response.code}, {response.message}")

    content = response.output.choices[0].message.content
    content = content.replace("```json", "").replace("```", "").strip()

    if "<think>" in content:
        content = content.split("</think>")[-1].strip()

    return json.loads(content)


def main():
    input_file = "./data/synthetic_predictions.jsonl"
    output_file = "./docs/demo_llm_judge_results.csv"

    results = []

    with open(input_file, "r", encoding="utf-8") as f:
        data = [json.loads(line) for line in f]

    for item in tqdm(data, desc="LLM judging"):
        try:
            result = call_qwen_judge(
                instruction=item.get("instruction", ""),
                input_text=item.get("input", ""),
                label=item.get("label", ""),
                predict=item.get("predict", ""),
            )
            item.update(result)
            results.append(item)
            time.sleep(1)
        except Exception:
            traceback.print_exc()

    if results:
        df = pd.DataFrame(results)
        df.to_csv(output_file, index=False, encoding="utf-8-sig")
        print(df[["Entity_Score", "Logic_Score", "Format_Score", "Total_Score"]].mean())


if __name__ == "__main__":
    main()