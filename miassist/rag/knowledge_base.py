"""
知识库管理 — RAG 核心
简化版：使用内存模拟，生产环境替换为 Chroma / Milvus
"""

from typing import List, Dict


# 模拟知识库数据
MOCK_KNOWLEDGE = [
    {
        "id": "kb001",
        "title": "退换货政策",
        "intent": "after_sales",
        "content": "小米产品支持7天无理由退货，15天免费换货。需携带购买凭证和完整包装。",
    },
    {
        "id": "kb002",
        "title": "保修说明",
        "intent": "after_sales",
        "content": "整机保修1年，电池保修6个月。人为损坏不在保修范围内。",
    },
    {
        "id": "kb003",
        "title": "网络连接问题排查",
        "intent": "technical",
        "content": "1. 重启路由器和设备 2. 检查WiFi密码 3. 重置网络设置 4. 联系运营商排查。",
    },
    {
        "id": "kb004",
        "title": "账号登录问题",
        "intent": "technical",
        "content": "忘记密码可通过手机号或邮箱找回。账号被封可联系客服申诉。",
    },
    {
        "id": "kb005",
        "title": "订单查询",
        "intent": "inquiry",
        "content": "登录小米商城 → 我的订单 可查看订单状态和物流信息。",
    },
]


class KnowledgeBase:
    def __init__(self):
        # 生产环境：self.client = chromadb.Client() 等
        self._docs = MOCK_KNOWLEDGE

    def search(self, query: str, top_k: int = 3, intent_filter: str = None) -> List[Dict]:
        """
        简单关键词检索（生产环境替换为向量相似度搜索）
        """
        results = []
        query_lower = query.lower()

        for doc in self._docs:
            # 意图过滤
            if intent_filter and doc["intent"] != intent_filter:
                continue

            # 简单关键词匹配打分
            score = sum(
                1 for word in query_lower.split()
                if word in doc["content"].lower() or word in doc["title"].lower()
            )
            if score > 0:
                results.append({**doc, "_score": score})

        # 按分数排序，取 top_k
        results.sort(key=lambda x: x["_score"], reverse=True)
        return results[:top_k]

    def add_document(self, title: str, content: str, intent: str):
        """添加知识条目"""
        import uuid
        self._docs.append({
            "id": f"kb{uuid.uuid4().hex[:6]}",
            "title": title,
            "intent": intent,
            "content": content,
        })
