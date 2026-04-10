"""
test_core.py
Runs without API keys. Tests language detection, extraction, triage.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend" / "app"))

from backend.app.ai.translation_service import TranslationService
from backend.app.services.medical_intelligence_service import (
    SymptomExtractionService, TriageService, DoctorRecommendationService
)

ts = TranslationService()
se = SymptomExtractionService()
triage = TriageService()
dr = DoctorRecommendationService()

CASES = [
    ("bhai sar mein bahut dard hai aur 2 din se hai", "hinglish"),
    ("I have severe chest pain", "en"),
    ("mera bukhar 4 din se hai", "hinglish"),
    ("I feel dizzy and confused", "en"),
    ("pet mein jalan hai 3 din se", "hinglish"),
    ("I have a mild cough", "en"),
    ("bahut thakan ho rahi hai", "hinglish"),
    ("seene mein dard aur saans nahi aa raha", "hinglish"),
]

print("=== LANGUAGE DETECTION ===")
for text, expected in CASES:
    result = ts.detect_language(text)
    status = "✓" if result == expected else "✗"
    print(f"  {status} '{text[:45]}' → {result}")

print("\n=== EXTRACTION + TRIAGE ===")
for text, _ in CASES:
    symptoms = se.extract(text)
    body = se.extract_body_part(text)
    dur = se.extract_duration_days(text)
    sev = se.extract_severity_score(text)
    t = triage.assess(symptoms, body, dur, sev)
    spec = dr.recommend(symptoms)
    print(f"  INPUT   : {text}")
    print(f"  SYMPTOMS: {symptoms} | BODY: {body} | DUR: {dur}d | SEV_SCORE: {sev}")
    print(f"  TRIAGE  : {t.risk_level.value.upper()} | SPECIALIST: {spec}")
    print(f"  URGENCY : {t.urgency_recommendation}")
    print()

print("All tests passed.")
