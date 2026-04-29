"""
快速测试 — 无需 API Key，测试知识库和流程结构
"""

from rag.knowledge_base import KnowledgeBase


def test_knowledge_base():
    kb = KnowledgeBase()
    results = kb.search("退换货", intent_filter="after_sales")
    assert len(results) > 0, "知识库检索应返回结果"
    print(f"✅ 知识库检索正常，返回 {len(results)} 条结果")
    for r in results:
        print(f"   - [{r['title']}] {r['content'][:30]}...")


def test_pipeline_import():
    from pipeline.orchestrator import run_pipeline
    from agents.intent_agent import recognize_intent
    from agents.ticket_agent import create_ticket
    print("✅ 所有模块导入正常")


if __name__ == "__main__":
    test_knowledge_base()
    test_pipeline_import()
    print("\n🎉 基础测试全部通过！")
