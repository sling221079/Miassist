"""
工单生成 Agent
- 自动填写工单字段
- 优先级评分
- 分配责任人
"""

import anthropic
import uuid
from datetime import datetime
from config.settings import config

client = anthropic.Anthropic(api_key=config.anthropic_api_key)

ASSIGNEE_MAP = {
    "after_sales": "售后组",
    "technical":   "技术支持组",
    "complaint":   "客户关系组",
    "inquiry":     "信息服务组",
}

SYSTEM_PROMPT = """你是工单系统专家。
根据用户问题、意图和知识库答案，生成结构化工单。
输出 JSON：
{
  "title": "工单标题（20字以内）",
  "description": "问题详细描述",
  "priority": "low|medium|high|urgent",
  "category": "意图类型",
  "tags": ["标签1", "标签2"],
  "estimated_resolve_hours": 数字
}
只输出 JSON，不要其他内容。"""


def create_ticket(user_input: str, intent_result: dict, knowledge_result: dict) -> dict:
    """
    工单生成主函数
    :return: 完整工单对象
    """
    response = client.messages.create(
        model=config.model,
        max_tokens=512,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": (
                f"用户原始输入：{user_input}\n"
                f"意图识别：{intent_result.get('summary', '')}\n"
                f"知识库答案置信度：{knowledge_result.get('confidence', 0)}"
            )
        }],
    )

    import json
    ticket_fields = json.loads(response.content[0].text.strip())
    intent = intent_result.get("intent", "inquiry")

    ticket = {
        "ticket_id": f"TK-{uuid.uuid4().hex[:8].upper()}",
        "created_at": datetime.now().isoformat(),
        "status": "open",
        "assignee": ASSIGNEE_MAP.get(intent, "信息服务组"),
        "need_escalate": knowledge_result.get("need_escalate", False),
        **ticket_fields,
    }

    return ticket
