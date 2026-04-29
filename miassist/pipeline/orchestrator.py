"""
Agent 编排器 — 消息总线驱动的多 Agent 流水线
流程：意图识别 → 知识检索 → 工单生成 → 回复合成
"""

import logging
from agents.intent_agent import recognize_intent
from agents.retrieval_agent import retrieve_knowledge
from agents.ticket_agent import create_ticket
from agents.reply_agent import synthesize_reply

logger = logging.getLogger(__name__)


def run_pipeline(user_input: str, session_history: list = None) -> dict:
    """
    主流水线入口
    :param user_input: 用户当前输入
    :param session_history: 会话历史（用于多轮对话）
    :return: 完整处理结果
    """
    history = session_history or []
    result = {
        "user_input": user_input,
        "status": "processing",
        "need_clarify": False,
        "clarify_question": None,
        "intent": None,
        "ticket": None,
        "reply": None,
    }

    # ① 意图识别
    logger.info("[Step 1] 意图识别")
    intent_result = recognize_intent(user_input, history=history)
    result["intent"] = intent_result.get("intent")

    # 置信度不足 → 追问用户
    if intent_result.get("need_clarify"):
        result["need_clarify"] = True
        result["clarify_question"] = intent_result["clarify_question"]
        result["status"] = "clarifying"
        return result

    # ② 知识检索
    logger.info("[Step 2] 知识检索")
    knowledge_result = retrieve_knowledge(
        query=user_input,
        intent=intent_result["intent"],
    )

    # ③ 工单生成
    logger.info("[Step 3] 工单生成")
    ticket = create_ticket(
        user_input=user_input,
        intent_result=intent_result,
        knowledge_result=knowledge_result,
    )
    result["ticket"] = ticket

    # ④ 回复合成 + 质检
    logger.info("[Step 4] 回复合成")
    reply_result = synthesize_reply(
        user_input=user_input,
        intent_result=intent_result,
        knowledge_result=knowledge_result,
        ticket=ticket,
    )
    result["reply"] = reply_result["reply"]
    result["passed_review"] = reply_result["passed_review"]
    result["status"] = "completed"

    logger.info(f"[Done] 工单 {ticket['ticket_id']} 处理完成")
    return result
