import asyncio
from types import SimpleNamespace

from app.ai import rag_service


def test_answer_question_filters_retrieval_by_company(monkeypatch):
    query = {}

    class FakeQdrantClient:
        async def collection_exists(self, collection_name):
            return True

        async def query_points(self, **kwargs):
            query.update(kwargs)
            return SimpleNamespace(
                points=[
                    SimpleNamespace(
                        score=0.9,
                        payload={
                            "company_id": 42,
                            "document_id": 7,
                            "file_name": "leave-policy.pdf",
                            "page": 3,
                            "text": "Employees receive annual leave.",
                        },
                    )
                ]
            )

        async def close(self):
            return None

    async def fake_embed(texts, task_type):
        return [[0.1] * rag_service.settings.GEMINI_EMBEDDING_DIMENSION]

    async def fake_gemini_complete(prompt, temperature):
        return "Employees receive annual leave."

    monkeypatch.setattr(rag_service, "_qdrant_client", FakeQdrantClient)
    monkeypatch.setattr(rag_service, "_embed", fake_embed)
    monkeypatch.setattr(rag_service, "gemini_complete", fake_gemini_complete)
    monkeypatch.setattr(rag_service.settings, "ENABLE_RAG_ASSISTANT", True)

    result = asyncio.run(
        rag_service.answer_question("How much leave do we get?", company_id=42)
    )

    company_filter = query["query_filter"].must[0]
    assert company_filter.key == "company_id"
    assert company_filter.match.value == 42
    assert result["answer"] == "Employees receive annual leave."
    assert result["sources"] == [
        {
            "document_id": 7,
            "file_name": "leave-policy.pdf",
            "page": 3,
            "score": 0.9,
        }
    ]
