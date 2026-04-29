"""
回复合成 Agent
- 综合前三个 Agent 输出
- 生成符合企业话术规范的最终回复
- 审核校验
"""

import anthropic
from config.settings import config

client = anthropic.Anthropic(api_key=config.anthropic_api_key)

SYSTEM_PROMPT = """你是小米企业客服回复专家。
根据用户问题、知识库答案和工单信息，生成专业、友好的客服回复。
要求：
1. 语气亲切、专业
2. 先感谢用户反馈
3. 给出明确的解答或后续处理步骤
4. 告知工单编号和预计处理时间
5. 结尾表达服务意愿
输出纯文本回复内容，不要 JSON 格式。"""

REVIEW_PROMPT = """你是质检专家，检查客服回复是否合规。
检查项：1.是否有不当承诺 2.是否泄露内部信息 3.语气是否得体
输出 JSON：{"pass": true|false, "issues": ["问题1"]}"""


def synthesize_reply(
    user_input: str,
    intent_result: dict,
    knowledge_result: dict,
    ticket: dict,
) -> dict:
    """
    回复合成主函数
    :return: {"reply": "最终回复", "passed_review": bool, "ticket_id": str}
    """
    # 合成回复
    response = client.messages.create(
        model=config.model,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": (
                f"用户问题：{user_input}\n"
                f"解答内容：{knowledge_result.get('answer', '正在处理中')}\n"
                f"工单编号：{ticket['ticket_id']}\n"
                f"预计处理时间：{ticket.get('estimated_resolve_hours', 24)} 小时\n"
                f"负责团队：{ticket.get('assignee', '客服团队')}"
            )
        }],
    )
    reply = response.content[0].text.strip()

    # 质检审核
    review_response = client.messages.create(
        model=config.model,
        max_tokens=256,
        system=REVIEW_PROMPT,
        messages=[{"role": "user", "content": f"待审核回复：\n{reply}"}],
    )

    import json
    review = json.loads(review_response.content[0].text.strip())

    return {
        "reply": reply,
        "passed_review": review.get("pass", True),
        "review_issues": review.get("issues", []),
        "ticket_id": ticket["ticket_id"],
    }
