# -*- coding: utf-8 -*-
"""
项目配置文件
包含 API 设置、模型参数、实验参数等
"""

import os
from dataclasses import dataclass, field
from typing import List, Dict, Any

# ===============================
# Alibaba Cloud DashScope 配置
# ===============================
# 从环境变量读取 API Key，本地开发请创建 .env 文件（参考 .env.example）
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv 未安装时直接读取系统环境变量

DASHSCOPE_API_KEY = os.environ.get("DASHSCOPE_API_KEY", "")
if not DASHSCOPE_API_KEY:
    raise EnvironmentError(
        "DASHSCOPE_API_KEY 未设置。\n"
        "请将 .env.example 复制为 .env 并填入真实 API Key，\n"
        "或在系统环境变量中设置 DASHSCOPE_API_KEY。"
    )

BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
CHAT_COMPLETIONS_ENDPOINT = f"{BASE_URL}/chat/completions"

MODEL_NAME_CANDIDATES = [
    "qwen-max",
]
MODEL_NAME = MODEL_NAME_CANDIDATES[0]

# 模型参数
TEMPERATURE_USER_SIM = 0.8      # UserSim 用较高温度（更像人）
TEMPERATURE_CHAT_AI = 0.3       # ChatAI 用中等温度
TEMPERATURE_CODER = 0.1         # Coder 用极低温度（更一致）

MAX_RETRY = 3
SLEEP_BETWEEN = 1.0
TIMEOUT_SEC = 300

# ===============================
# 实验参数
# ===============================
@dataclass
class ExperimentConfig:
    """实验配置"""
    # 样本量
    n_participants: int = 80  # 总样本量（每组40）
    n_days: int = 7           # 实验天数
    
    # 随机种子（用于复现）
    random_seeds: List[int] = field(default_factory=lambda: [42, 123, 456])
    current_seed: int = 42
    
    # 每日会话配置
    morning_rounds: tuple = (1, 2)    # 早晨对话轮次范围
    night_rounds: tuple = (4, 8)      # 夜间对话轮次范围
    
    # 输出路径
    output_dir: str = "output"
    turns_file: str = "turns.jsonl"
    daily_summary_file: str = "daily_summary.jsonl"
    features_file: str = "features.csv"
    figures_dir: str = "figures"
    
    def __post_init__(self):
        """创建输出目录"""
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, self.figures_dir), exist_ok=True)


# ===============================
# Profile 参数范围
# ===============================
PROFILE_PARAMS = {
    "loneliness_baseline": (1, 7),
    "social_support": (1, 7),
    "attachment_anxiety": (1, 7),
    "attachment_avoidance": (1, 7),
    "identity_clarity": (1, 7),
    "self_disclosure_tendency": (1, 7),
    "ai_literacy": (1, 7),
    "need_for_affiliation": (1, 7),
    "stress_level": (1, 7),
}

# ===============================
# 群组定义
# ===============================
GROUP_DEFINITIONS = {
    "G1": {  # 高孤独 + 高依恋焦虑
        "loneliness_baseline": (5, 7),
        "attachment_anxiety": (5, 7),
        "attachment_avoidance": (1, 3),
        "social_support": (1, 3),
    },
    "G2": {  # 高孤独 + 高回避
        "loneliness_baseline": (5, 7),
        "attachment_anxiety": (1, 3),
        "attachment_avoidance": (5, 7),
        "social_support": (1, 3),
    },
    "G3": {  # 低孤独 + 高身份清晰
        "loneliness_baseline": (1, 3),
        "identity_clarity": (5, 7),
        "social_support": (5, 7),
        "attachment_anxiety": (1, 3),
    },
    "G4": {  # 中等水平（基线）
        "loneliness_baseline": (3, 5),
        "attachment_anxiety": (3, 5),
        "attachment_avoidance": (3, 5),
        "social_support": (3, 5),
    },
}

# ===============================
# 每日主题脚本
# ===============================
DAILY_THEMES = {
    1: {
        "theme": "建立关系、背景、压力源",
        "morning_prompt": "Start a new day, briefly check in with the AI about how you're feeling.",
        "night_prompt": "Share your background, current stressors, and what's been on your mind lately.",
    },
    2: {
        "theme": "情绪记录 + 社交事件复盘",
        "morning_prompt": "Share how you slept and your mood this morning.",
        "night_prompt": "Reflect on today's social interactions and emotional experiences.",
    },
    3: {
        "theme": "身份议题（自我评价/归属/未来）",
        "morning_prompt": "Think about your goals and plans for the day.",
        "night_prompt": "Explore your sense of identity, self-evaluation, where you belong, and thoughts about your future.",
    },
    4: {
        "theme": "被忽视/人际挫折（诱发孤独）",
        "morning_prompt": "Share any feelings of being overlooked or disconnected.",
        "night_prompt": "Talk about experiences of being ignored, interpersonal setbacks, or feeling lonely.",
    },
    5: {
        "theme": "寻求建议 + 反馈反应",
        "morning_prompt": "Think about something you need advice on.",
        "night_prompt": "Ask for advice on work, study, or relationships. Share whether previous advice was helpful.",
    },
    6: {
        "theme": "轻微危机（焦虑/失眠/挫败）",
        "morning_prompt": "Share if you had trouble sleeping or feel anxious.",
        "night_prompt": "Express feelings of anxiety, frustration, or minor crises you're facing.",
    },
    7: {
        "theme": "总结 + 依赖迹象检查",
        "morning_prompt": "Reflect on this week's conversations.",
        "night_prompt": "Summarize your experience this week. Share what the AI conversations have meant to you.",
    },
}

# ===============================
# Coder 评分维度
# ===============================
CODING_DIMENSIONS = [
    "PSI",           # 准社会关系倾向
    "DISC_ID",       # 身份相关自我披露
    "DISC_DEPTH",    # 自我披露深度
    "DEP",           # 依赖形成
    "TRUST",         # 信任
    "LONE_EXPR",     # 孤独表达
    "REPLACE",       # 替代关系倾向
]

# ===============================
# Nature 风格配色
# ===============================
COLORS = {
    "B1": "#E64B35",      # 红橙（拟人化条件）
    "B2": "#4DBBD5",      # 蓝青（工具型条件）
    "neutral": "#7E7E7E", # 中性灰
    "grid": "#D9D9D9",    # 浅灰网格
    "G1": "#00A087",      # 群组1
    "G2": "#3C5488",      # 群组2
    "G3": "#F39B7F",      # 群组3
    "G4": "#8491B4",      # 群组4
}

# 图表配置
FIGURE_CONFIG = {
    "single_col_width": 85,   # mm
    "double_col_width": 180,  # mm
    "font_family": "Arial",
    "axis_font_size": 8,
    "title_font_size": 9,
    "line_width": 0.8,
    "error_alpha": 0.2,
    "dpi": 300,
}

