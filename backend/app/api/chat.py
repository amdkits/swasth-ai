import logging
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request

from ..ai.prompt_guard import is_prompt_injection
from ..ai.translation_service import TranslationService
from ..core.dependencies import (
    get_cache,
    get_doctor_recommendation_service,
    get_rag_service,
    get_session_repository,
    get_symptom_extraction_service,
    get_translation_service,
    get_triage_service,
)
from ..models.chat import ChatRequest, ChatResponse
from ..repositories.session_repository import SessionRepository
from ..services.cache_service import chat_cache_key
from ..services.medical_intelligence_service import (
    DoctorRecommendationService,
    SymptomExtractionService,
    TriageService,
)
from ..services.rag_service import RAGService

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request_ctx: Request,
    request: ChatRequest,
    rag_service: RAGService = Depends(get_rag_service),
    session_repository: SessionRepository = Depends(get_session_repository),
    cache=Depends(get_cache),
    translation_service: TranslationService = Depends(get_translation_service),
    symptom_extractor: SymptomExtractionService = Depends(get_symptom_extraction_service),
    triage_service: TriageService = Depends(get_triage_service),
    doctor_service: DoctorRecommendationService = Depends(get_doctor_recommendation_service),
) -> ChatResponse:
    try:
        if is_prompt_injection(request.message):
            raise HTTPException(status_code=400, detail="Message blocked by safety guard")

        conversation_id = request.conversation_id or str(uuid.uuid4())

        # 1. Language detection (en or hinglish)
        detected_language = translation_service.detect_language(request.message)

        # 2. Symptom extraction using our comprehensive vocab
        symptoms = symptom_extractor.extract(request.message, request.symptoms)
        body_part = symptom_extractor.extract_body_part(request.message)
        duration_days = symptom_extractor.extract_duration_days(request.message)
        severity_score = symptom_extractor.extract_severity_score(request.message)

        # 3. Triage
        triage_result = triage_service.assess(symptoms, body_part, duration_days, severity_score)
        recommended_specialist = doctor_service.recommend(symptoms)

        # 4. Cache check
        cache_key = chat_cache_key(request.message + detected_language)
        cached = cache.get(cache_key)
        if cached:
            session_repository.append_message(conversation_id, "user", request.message)
            session_repository.append_message(conversation_id, "assistant", cached["response"])
            return ChatResponse(
                response=cached["response"],
                conversation_id=conversation_id,
                sources=cached.get("sources", []),
                citations=cached.get("citations", []),
                symptom_analysis=triage_result,
                detected_language=detected_language,
                recommended_specialist=recommended_specialist,
            )

        # 5. RAG query with language + escalation context passed through
        result = rag_service.query_with_symptoms(
            request.message,
            symptoms,
            detected_language=detected_language,
            escalation_level=_risk_to_escalation(triage_result.risk_level.value),
            escalation_reasons=triage_result.possible_conditions,
        )

        response_text = result["response"]

        cache.set(cache_key, {
            "response": response_text,
            "sources": result.get("sources", []),
            "citations": result.get("citations", []),
        })

        session_repository.append_message(conversation_id, "user", request.message)
        session_repository.append_message(conversation_id, "assistant", response_text)

        return ChatResponse(
            response=response_text,
            conversation_id=conversation_id,
            sources=result.get("sources", []),
            citations=result.get("citations", []),
            symptom_analysis=result.get("symptom_analysis") or triage_result,
            detected_language=detected_language,
            recommended_specialist=recommended_specialist,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error processing chat request: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail="Error processing chat request")


def _risk_to_escalation(risk_value: str) -> str:
    return {"high": "red", "medium": "yellow", "low": "green"}.get(risk_value, "green")


@router.post("/analyze-symptoms", response_model=ChatResponse)
async def analyze_symptoms(
    request: ChatRequest,
    rag_service: RAGService = Depends(get_rag_service),
    symptom_extractor: SymptomExtractionService = Depends(get_symptom_extraction_service),
    triage_service: TriageService = Depends(get_triage_service),
    doctor_service: DoctorRecommendationService = Depends(get_doctor_recommendation_service),
) -> ChatResponse:
    try:
        symptoms = symptom_extractor.extract(request.message, request.symptoms)
        if not symptoms:
            return ChatResponse(
                response="Koi specific symptom nahi mila. Thoda aur detail mein batao kya feel ho raha hai? / I couldn't identify specific symptoms. Please describe what you're experiencing in more detail.",
                conversation_id=request.conversation_id or str(uuid.uuid4()),
                recommended_specialist="General Physician",
            )

        body_part = symptom_extractor.extract_body_part(request.message)
        duration_days = symptom_extractor.extract_duration_days(request.message)
        severity_score = symptom_extractor.extract_severity_score(request.message)
        triage = triage_service.assess(symptoms, body_part, duration_days, severity_score)

        result = rag_service.query_with_symptoms(
            request.message or f"I have: {', '.join(symptoms)}",
            symptoms,
        )

        return ChatResponse(
            response=result["response"],
            conversation_id=request.conversation_id or str(uuid.uuid4()),
            sources=result.get("sources", []),
            citations=result.get("citations", []),
            symptom_analysis=result.get("symptom_analysis") or triage,
            recommended_specialist=doctor_service.recommend(symptoms),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error analyzing symptoms: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail="Error analyzing symptoms")


@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "version": "2.0.0",
        "languages": ["English", "Hinglish"],
        "features": ["symptom_analysis", "rag", "hinglish_support", "triage", "cache", "session"],
    }


@router.get("/sessions/{conversation_id}")
async def get_session_history(
    conversation_id: str,
    session_repository: SessionRepository = Depends(get_session_repository),
):
    messages = session_repository.get_messages(conversation_id)
    return {
        "conversation_id": conversation_id,
        "messages": [
            {"role": m.role, "content": m.content, "created_at": m.created_at}
            for m in messages
        ],
    }
