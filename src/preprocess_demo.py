"""
Sanitized preprocessing demo for domain-specific LLM fine-tuning.

This file is a public portfolio version of the original preprocessing pipeline.
It demonstrates:
1. fallback CSV encoding detection
2. RPA artifact cleaning
3. numbered text splitting
4. work-location/work-content pairing
5. task-specific instruction sample construction
6. Task 2 safety-measure semantic splitting

No real business data, real equipment names, or internal paths are included.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import pandas as pd
from instructions_demo import INSTRUCTIONS, VEHICLE_KEYWORDS


ENCODINGS = ["utf-8-sig", "utf-8", "gb18030", "gbk", "gb2312"]




def read_csv_with_fallback(path: Path) -> pd.DataFrame:
    last_error = None
    for encoding in ENCODINGS:
        try:
            df = pd.read_csv(path, encoding=encoding, dtype=str)
            print(f"Loaded CSV with encoding: {encoding}, rows: {len(df)}")
            return df
        except Exception as exc:
            last_error = exc
    raise RuntimeError(f"Failed to read CSV: {path}. Last error: {last_error}")


def clean_text(text: object) -> str:
    if pd.isna(text):
        return ""

    text = str(text)
    text = text.replace("_x000D_", "\n")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{2,}", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def find_column(df: pd.DataFrame, candidates: list[str]) -> str | None:
    for col in df.columns:
        for candidate in candidates:
            if candidate in col:
                return col
    return None


def split_numbered_items(text: str) -> list[str]:
    text = clean_text(text)
    if not text:
        return []

    # Split only when newline is followed by numbered items such as "1、" or "2."
    parts = re.split(r"\n(?=\d+[、\.])", text)
    return [part.strip() for part in parts if part.strip()]


def strip_leading_number(text: str) -> str:
    return re.sub(r"^\d+[、\.]\s*", "", clean_text(text))


def pair_work_content(location_text: str, content_text: str) -> str:
    locations = split_numbered_items(location_text)
    contents = split_numbered_items(content_text)

    max_len = max(len(locations), len(contents), 1)
    paired = []

    for idx in range(max_len):
        loc = strip_leading_number(locations[idx]) if idx < len(locations) else ""
        content = strip_leading_number(contents[idx]) if idx < len(contents) else ""

        if loc and content:
            paired.append(f"{idx + 1}、{loc}|{content}")
        elif loc:
            paired.append(f"{idx + 1}、{loc}")
        elif content:
            paired.append(f"{idx + 1}、{content}")

    return "\n".join(paired)


def get_special_vehicle(*texts: str) -> str:
    combined = "\n".join(clean_text(t) for t in texts)
    found = sorted({kw for kw in VEHICLE_KEYWORDS if kw in combined})
    return "、".join(found) if found else "无"


def split_task2_safety(mixed_text: str) -> tuple[str, str, str]:
    """
    Split mixed second-ticket safety measures into:
    - task2_1: workplace signs / screens / cabinets
    - task2_2: power source / air switch / pressing plate / operation prohibition
    - task2_3: general safety measures

    This is a sanitized version of the original rule-based semantic splitting logic.
    """
    mixed_text = clean_text(mixed_text)
    if not mixed_text:
        return "", "", ""

    t2_1_lines = []
    t2_2_lines = []
    t2_3_lines = []

    blocks = re.split(r"(?=\d+[、\.])", mixed_text)

    for block in blocks:
        block = block.strip()
        if not block:
            continue

        is_t2_2 = any(
            kw in block
            for kw in ["空开", "电源", "压板", "禁止操作", "禁止合闸", "退出", "停用", "把手"]
        )

        if is_t2_2:
            t2_2_lines.append(block)
            continue

        is_t2_1 = any(
            kw in block
            for kw in ["在此工作", "红布幔", "正在运行", "运行设备", "标示牌", "红色胶带"]
        )

        if is_t2_1:
            t2_1_lines.append(block)
            continue

        t2_3_lines.append(block)

    return "\n".join(t2_1_lines), "\n".join(t2_2_lines), "\n".join(t2_3_lines)


def build_task1_samples(row: pd.Series, df: pd.DataFrame) -> list[dict]:
    col_location = find_column(df, ["工作地点及设备双重名称", "工作地点或地段"])
    col_content = find_column(df, ["工作内容"])
    col_switch = find_column(df, ["应拉断路器", "应拉开关", "隔离开关", "刀闸"])
    col_fence_sign = find_column(df, ["应设遮栏", "应挂标示牌", "防止二次回路误碰"])
    col_live_part = find_column(df, ["保留带电部分", "注意事项"])
    col_supplement = find_column(df, ["补充工作地点", "补充安全措施"])
    col_personnel = find_column(df, ["工作班人员", "工作人员"])

    location = clean_text(row.get(col_location, "")) if col_location else ""
    content = clean_text(row.get(col_content, "")) if col_content else ""
    switches = clean_text(row.get(col_switch, "")) if col_switch else ""
    fence_sign = clean_text(row.get(col_fence_sign, "")) if col_fence_sign else ""
    live_part = clean_text(row.get(col_live_part, "")) if col_live_part else ""
    supplement = clean_text(row.get(col_supplement, "")) if col_supplement else ""
    personnel = clean_text(row.get(col_personnel, "")) if col_personnel else ""

    work_content_paired = pair_work_content(location, content)
    vehicle = get_special_vehicle(personnel, content, live_part, supplement)

    samples = [
        {
            "instruction": INSTRUCTIONS["task1_1"],
            "input": f"###工作地点及设备双重名称###\n{location}".strip(),
            "output": fence_sign,
        },
        {
            "instruction": INSTRUCTIONS["task1_2"],
            "input": (
                f"###工作内容###\n{work_content_paired}\n"
                f"###应拉开开关刀闸###\n{switches}"
            ).strip(),
            "output": fence_sign,
        },
        {
            "instruction": INSTRUCTIONS["task1_3"],
            "input": (
                f"###工作内容###\n{work_content_paired}\n"
                f"###特种车辆###\n{vehicle}"
            ).strip(),
            "output": f"{live_part}\n{supplement}".strip(),
        },
        {
            "instruction": INSTRUCTIONS["task1_4"],
            "input": (
                f"###工作内容###\n{work_content_paired}\n"
                f"###特种车辆###\n{vehicle}"
            ).strip(),
            "output": "需要设置专责监护" if vehicle != "无" else "无",
        },
    ]

    return [sample for sample in samples if sample["input"].strip() and sample["output"].strip()]


def build_task2_samples(row: pd.Series, df: pd.DataFrame) -> list[dict]:
    col_location = find_column(df, ["工作地点及设备双重名称", "工作地点或地段"])
    col_content = find_column(df, ["工作内容"])
    col_condition = find_column(df, ["工作条件"])
    col_safety = find_column(df, ["注意事项", "安全措施"])
    col_supervisor = find_column(df, ["专责监护内容", "专责监护"])

    location = clean_text(row.get(col_location, "")) if col_location else ""
    content = clean_text(row.get(col_content, "")) if col_content else ""
    condition = clean_text(row.get(col_condition, "")) if col_condition else "不停电"
    safety = clean_text(row.get(col_safety, "")) if col_safety else ""
    supervisor = clean_text(row.get(col_supervisor, "")) if col_supervisor else ""

    work_content_paired = pair_work_content(location, content)
    out_t2_1, out_t2_2, out_t2_3 = split_task2_safety(safety)

    if not out_t2_2:
        out_t2_2 = "无"

    formatted_t2_2 = (
        f"###工作条件###\n{condition or '不停电'}\n"
        f"###安全措施###\n{out_t2_2}"
    )

    if not out_t2_3:
        out_t2_3 = "无"

    if not supervisor:
        supervisor = "无"

    samples = []

    if out_t2_1:
        samples.append(
            {
                "instruction": INSTRUCTIONS["task2_1"],
                "input": f"###工作地点及设备双重名称###\n{location}".strip(),
                "output": out_t2_1,
            }
        )

    samples.extend(
        [
            {
                "instruction": INSTRUCTIONS["task2_2"],
                "input": f"###工作内容###\n{work_content_paired}".strip(),
                "output": formatted_t2_2,
            },
            {
                "instruction": INSTRUCTIONS["task2_3"],
                "input": (
                    f"###工作内容###\n{work_content_paired}\n"
                    f"###特种车辆###\n无\n"
                    f"###安全措施###"
                ).strip(),
                "output": out_t2_3,
            },
            {
                "instruction": INSTRUCTIONS["task2_4"],
                "input": (
                    f"###工作内容###\n{work_content_paired}\n"
                    f"###特种车辆###\n无\n"
                    f"###专责监护###"
                ).strip(),
                "output": supervisor,
            },
        ]
    )

    return [sample for sample in samples if sample["input"].strip() and sample["output"].strip()]


def create_demo_csv(path: Path, ticket_type: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    if ticket_type == "task1":
        rows = [
            {
                "工作地点及设备双重名称": "1、室外区域A：设备X连接部件\n2、室内区域B：设备Y控制柜",
                "工作内容": "1、检查设备X连接状态\n2、核对设备Y柜内标识",
                "应拉开关刀闸": "设备X关联开关、设备Y控制空开",
                "应设遮栏应挂标示牌": "1、在室外区域A设置安全隔离范围，并悬挂警示标识；\n2、在设备Y控制柜处设置工作标识。",
                "保留带电部分注意事项": "工作过程中应与相邻运行设备保持安全距离。",
                "补充安全措施": "涉及高处检查时，应采取防坠落措施。",
                "工作班人员": "无特种车辆",
            }
        ]
    else:
        rows = [
            {
                "工作地点或地段": "1、室内区域C：设备Z测控屏",
                "工作内容": "1、进行设备Z信号核验",
                "工作条件": "不停电",
                "注意事项安全措施": (
                    "1、在设备Z测控屏处设置在此工作标示牌；\n"
                    "2、断开相关测试电源空开，并粘贴工作期间禁止操作标签；\n"
                    "3、工作中应防止误碰相邻运行设备。"
                ),
                "专责监护内容": "涉及运行屏柜附近作业，需加强监护。",
            }
        ]

    pd.DataFrame(rows).to_csv(path, index=False, encoding="utf-8-sig")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticket_type", choices=["task1", "task2"], default="task1")
    parser.add_argument("--input_csv", type=str, default="./data/synthetic_raw.csv")
    parser.add_argument("--output_json", type=str, default="./data/synthetic_samples_from_csv.json")
    parser.add_argument("--create_demo_csv", action="store_true")
    args = parser.parse_args()

    input_csv = Path(args.input_csv)
    output_json = Path(args.output_json)

    if args.create_demo_csv or not input_csv.exists():
        create_demo_csv(input_csv, args.ticket_type)
        print(f"Created demo CSV: {input_csv}")

    df = read_csv_with_fallback(input_csv)
    df.columns = df.columns.str.strip()
    df = df.fillna("")

    dataset = []

    for _, row in df.iterrows():
        if args.ticket_type == "task1":
            dataset.extend(build_task1_samples(row, df))
        else:
            dataset.extend(build_task2_samples(row, df))

    output_json.parent.mkdir(parents=True, exist_ok=True)

    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(dataset)} samples to {output_json}")


if __name__ == "__main__":
    main()