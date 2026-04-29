"""
意图识别 Agent
- 接收用户自然语言输入
- 长链推理判断咨询类型
- 置信度低时触发追问
"""

import anthropic
from config.settings import config

client = anthropic.Anthropic(api_key=config.anthropic_api_key)

INTENT_TYPES = {
    "after_sales": "售后服务",
    "technical":   "技术支持",
    "complaint":   "投诉建议",
    "inquiry":     "信息查询",
    "unknown":     "未知",
}

SYSTEM_PROMPT = """你是一个企业客服意图识别专家。
分析用户输入，判断其意图类型，输出 JSON：
{
  "intent": "after_sales|technical|complaint|inquiry|unknown",
  "confidence": 0.0~1.0,
  "summary": "一句话总结用户诉求",
  "need_clarify": true|false,
  "clarify_question": "追问问题（need_clarify=true时填写）"
}
只输出 JSON，不要其他内容。"""


def recognize_intent(user_input: str, history: list = None) -> dict:
    """
    意图识别主函数
    :param user_input: 用户输入
    :param history: 历史对话 [{"role": "user/assistant", "content": "..."}]
    :return: 意图识别结果
    """
    messages = history or []
    messages.append({"role": "user", "content": user_input})

    response = client.messages.create(
        model=config.model,
        max_tokens=512,
        system=SYSTEM_PROMPT,
        messages=messages,
    )

    import json
    text = response.content[0].text.strip()
    result = json.loads(text)

    # 置信度低于阈值，强制追问
    if result.get("confidence", 1.0) < config.confidence_threshold:
        result["need_clarify"] = True
        if not result.get("clarify_question"):
            result["clarify_question"] = "请您进一步描述问题，以便我们更好地为您服务。"

    return result
