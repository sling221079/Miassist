"""
知识检索 Agent
- RAG 管道从知识库召回相关内容
- 支持多跳推理
"""

import anthropic
from config.settings import config
from rag.knowledge_base import KnowledgeBase

client = anthropic.Anthropic(api_key=config.anthropic_api_key)
kb = KnowledgeBase()

SYSTEM_PROMPT = """你是企业知识库检索专家。
根据用户问题和检索到的知识片段，提取最相关的解决方案。
输出 JSON：
{
  "answer": "基于知识库的解答",
  "sources": ["来源文档1", "来源文档2"],
  "confidence": 0.0~1.0,
  "need_escalate": true|false
}
只输出 JSON，不要其他内容。"""


def retrieve_knowledge(query: str, intent: str) -> dict:
    """
    知识检索主函数
    :param query: 用户问题
    :param intent: 意图类型
    :return: 检索结果
    """
    # 从向量库召回相关片段
    docs = kb.search(query, top_k=3, intent_filter=intent)

    if not docs:
        return {
            "answer": "暂未找到相关知识，将为您转接人工客服。",
            "sources": [],
            "confidence": 0.0,
            "need_escalate": True,
        }

    context = "\n\n".join([f"[{d['title']}]\n{d['content']}" for d in docs])

    response = client.messages.create(
        model=config.model,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": f"用户问题：{query}\n\n知识库内容：\n{context}"
        }],
    )

    import json
    result = json.loads(response.content[0].text.strip())
    return result
