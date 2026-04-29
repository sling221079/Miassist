"""
配置管理
"""

import os
from dataclasses import dataclass


@dataclass
class Config:
    # Anthropic API
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    model: str = "claude-sonnet-4-20250514"
    max_tokens: int = 2048

    # 系统配置
    confidence_threshold: float = 0.7   # 意图置信度阈值
    max_clarify_rounds: int = 2          # 最大追问轮次
    log_level: str = "INFO"


config = Config()
