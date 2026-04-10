# AI Healthcare Chatbot — Hackaccino 4.0

Multilingual (English + Hinglish) medical triage assistant.
Built with FastAPI, Anthropic Claude, ChromaDB, and XLM-RoBERTa vocabulary layer.

## Stack
- **Backend**: FastAPI + Anthropic Claude (claude-sonnet-4-20250514)
- **NLP**: Custom Hinglish/English symptom vocab (60+ symptoms, 40+ body parts)
- **Vector DB**: ChromaDB with sentence-transformers embeddings
- **Languages**: English + Hinglish (Roman script Hindi-English code-switching)

## How it works
1. User sends a message in English or Hinglish
2. Language detected via Hinglish marker vocabulary
3. Symptoms, body part, duration, severity extracted via keyword NER
4. Rule-based triage assigns GREEN / YELLOW / RED escalation
5. ChromaDB retrieves relevant medical context
6. Claude generates a response in the SAME language as the user

## Quick Start

```bash
# 1. Set your Anthropic API key
cp backend/.env backend/.env.local
# edit backend/.env and add your ANTHROPIC_API_KEY

# 2. Install and run
pip install -r backend/requirements.txt
python scripts/ingest_data.py   # run ONCE to load YAML data into ChromaDB
cd backend && uvicorn app.main:app --reload

# 3. Test
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "bhai sar mein bahut dard hai 2 din se"}'
```

## API Endpoints
- `POST /api/v1/chat` — main chat endpoint
- `POST /api/v1/analyze-symptoms` — symptom analysis only
- `GET /api/v1/health` — health check
- `GET /api/v1/sessions/{id}` — conversation history

## Escalation Logic
| Level | Colour | Trigger |
|-------|--------|---------|
| Immediate emergency | 🔴 RED | Chest pain, breathlessness, fainting, seizure, 7+ day symptoms |
| See doctor soon | 🟡 YELLOW | Fever, dizziness, pain, 2+ day symptoms |
| Self care | 🟢 GREEN | Mild, short-duration symptoms |

## Project Structure
```
backend/
  app/
    api/chat.py                  ← API routes
    ai/translation_service.py   ← language detection
    services/
      llm_service.py             ← Anthropic integration
      medical_intelligence_service.py ← extraction + triage
      rag_service.py             ← vector retrieval
    medical_vocab.py             ← 60+ Hinglish/English symptom vocab
data/                            ← YAML training data (Hinglish + English)
scripts/ingest_data.py           ← loads YAML into ChromaDB
tests/test_core.py               ← runs without API keys
```
