from ..repositories.vector_db import VectorDatabase
from .llm_service import LLMService
from typing import List, Dict, Any, Optional
import re


def _keyword_overlap_score(query: str, content: str) -> float:
    query_terms = {t for t in re.findall(r"\w+", query.lower()) if len(t) > 2}
    doc_terms = {t for t in re.findall(r"\w+", content.lower()) if len(t) > 2}
    if not query_terms or not doc_terms:
        return 0.0
    return len(query_terms & doc_terms) / max(len(query_terms), 1)


class RAGService:
    def __init__(self, vector_db: VectorDatabase, llm_service: LLMService):
        self.vector_db = vector_db
        self.llm_service = llm_service

    def query_with_symptoms(
        self,
        question: str,
        explicit_symptoms: Optional[List[str]] = None,
        detected_language: str = "en",
        escalation_level: str = "green",
        escalation_reasons: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        symptoms = explicit_symptoms or []

        # Symptom analysis for LLM context
        symptom_analysis = self.llm_service.analyze_symptoms(symptoms, question)

        # Vector retrieval
        search_results = self.vector_db.search(question, n_results=8)

        candidates: List[Dict[str, Any]] = []
        if search_results.get("documents"):
            for idx, (doc, metadata) in enumerate(
                zip(search_results["documents"][0], search_results["metadatas"][0])
            ):
                candidates.append({
                    "rank": idx,
                    "content": doc,
                    "metadata": metadata or {},
                    "keyword_score": _keyword_overlap_score(question, doc),
                })

        reranked = sorted(candidates, key=lambda x: x["keyword_score"], reverse=True)[:5]

        contexts: List[str] = []
        sources: List[str] = []
        citations: List[Dict[str, str]] = []

        for item in reranked:
            source = item["metadata"].get("source", "unknown")
            chunks = self._chunk_text(item["content"], max_words=80)[:2]
            for i, chunk in enumerate(chunks):
                contexts.append(chunk)
                citation_id = f"{source}#chunk-{i+1}"
                citations.append({"id": citation_id, "source": source, "excerpt": chunk[:220]})
            sources.append(source)

        response = self.llm_service.generate_medical_response(
            question,
            contexts,
            symptom_analysis,
            detected_language=detected_language,
            escalation_level=escalation_level,
            escalation_reasons=escalation_reasons or [],
        )

        return {
            "response": response,
            "sources": sources,
            "contexts": contexts,
            "symptom_analysis": symptom_analysis,
            "citations": citations,
        }

    def query(self, question: str, n_results: int = 3) -> Dict[str, Any]:
        return self.query_with_symptoms(question)

    def add_documents(self, documents: List[Dict[str, Any]]) -> None:
        expanded_docs: List[Dict[str, Any]] = []
        for doc in documents:
            content = doc.get("content", "")
            metadata = doc.get("metadata", {})
            chunks = self._chunk_text(content)
            for idx, chunk in enumerate(chunks):
                expanded_docs.append({
                    "content": chunk,
                    "metadata": {**metadata, "chunk_index": idx, "chunk_total": len(chunks)},
                })
        self.vector_db.add_documents(expanded_docs)

    def clear_documents(self) -> None:
        self.vector_db.clear_collection()

    def _chunk_text(self, text: str, max_words: int = 120) -> List[str]:
        words = text.split()
        if len(words) <= max_words:
            return [text]
        chunks = []
        start = 0
        while start < len(words):
            chunks.append(" ".join(words[start:start+max_words]))
            start += max_words // 2
        return chunks
