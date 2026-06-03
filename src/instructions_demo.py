"""
Public demo instructions for the work-ticket safety-measure generation project.

These prompts are sanitized and shortened for a public portfolio repository.
They preserve the eight-task structure of the original project, but do not
include real business records, real equipment names, or confidential examples.
"""

from __future__ import annotations


INSTRUCTIONS = {
    "task1_1": (
        "<task1_1>[第一种工作票]请根据工作地点及设备双重名称，"
        "编写与工作范围相关的安全措施文本。请综合判断室内外设备、"
        "围栏范围、出入口标识、工作标识、相邻运行设备提示、高处设备、"
        "构架作业及上下通道等要素。"
    ),

    "task1_2": (
        "<task1_2>[第一种工作票]请根据工作内容和应拉开开关刀闸，"
        "编写开关、刀闸、空开、电源、压板、把手及禁止操作类安全措施。"
        "请判断是否需要设置禁止合闸、禁止操作、退出或停用相关设备。"
    ),

    "task1_3": (
        "<task1_3>[第一种工作票]请根据工作内容，编写通用安全措施。"
        "请考虑高空作业、特种车辆、土建开挖、感应电、临近带电部位、"
        "通信通道中断、现场清理及其他通用风险控制要求。"
    ),

    "task1_4": (
        "<task1_4>[第一种工作票]请根据工作内容，充分考虑作业风险，"
        "按照不同作业区域或作业类型，列出较高风险的作业内容或地点，"
        "作为专责监护内容。"
    ),

    "task2_1": (
        "<task2_1>[第二种工作票]请根据工作地点及设备双重名称，"
        "编写与工作范围相关的安全措施文本。请判断工作设备和工作地点"
        "是否需要设置工作标识，并考虑室内屏柜、相邻运行屏柜、运行提示、"
        "红布幔或隔离提示等要求。"
    ),

    "task2_2": (
        "<task2_2>[第二种工作票]请根据工作内容，明确工作条件，"
        "并判断相关设备电源、控制空开、压板、把手或开关是否需要断开、"
        "退出、停用或设置禁止操作提示。"
    ),

    "task2_3": (
        "<task2_3>[第二种工作票]请根据工作内容，编写通用安全措施。"
        "请考虑特种车辆、高空作业、土建开挖、临近带电设备、重要通信通道、"
        "现场通道、误碰风险及其他通用安全要求。"
    ),

    "task2_4": (
        "<task2_4>[第二种工作票]请根据工作内容，充分考虑作业风险，"
        "按照不同作业区域或作业类型，列出较高风险的作业内容或地点，"
        "作为专责监护内容。"
    ),
}


TASK_GROUPS = {
    "task1": ["task1_1", "task1_2", "task1_3", "task1_4"],
    "task2": ["task2_1", "task2_2", "task2_3", "task2_4"],
}


VEHICLE_KEYWORDS = [
    "吊车",
    "高臂车",
    "升降平台",
    "斗臂车",
    "特种车辆",
    "脚手架",
    "叉车",
    "起重机",
    "作业车",
]


def get_instruction(task_id: str) -> str:
    """
    Return the prompt for a given task id.

    Example:
        get_instruction("task1_1")
    """
    if task_id not in INSTRUCTIONS:
        valid = ", ".join(sorted(INSTRUCTIONS.keys()))
        raise KeyError(f"Unknown task_id: {task_id}. Valid task ids: {valid}")

    return INSTRUCTIONS[task_id]


def list_tasks() -> list[str]:
    """Return all supported task ids."""
    return sorted(INSTRUCTIONS.keys())


if __name__ == "__main__":
    for task_id in list_tasks():
        print("=" * 80)
        print(task_id)
        print(INSTRUCTIONS[task_id])