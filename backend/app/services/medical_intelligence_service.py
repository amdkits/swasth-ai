"""
medical_intelligence_service.py
--------------------------------
Symptom extraction and triage using our comprehensive Hinglish/English vocab.
Replaces the original 9-keyword English-only implementation.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from dataclasses import dataclass
from typing import List
import re

from medical_vocab import (
    SYMPTOM_MAP, BODY_PART_MAP,
    SEVERITY_AMPLIFIERS, SEVERITY_REDUCERS,
    DURATION_UNITS_TO_DAYS,
    RED_FLAG_SYMPTOMS, RED_FLAG_COMBOS,
    YELLOW_FLAG_SYMPTOMS,
    DURATION_YELLOW_THRESHOLD, DURATION_RED_THRESHOLD,
)
from ..models.chat import RiskLevel, SymptomAnalysis

DURATION_PATTERN = re.compile(
    r"(\d+(?:\.\d+)?)\s*(" + "|".join(DURATION_UNITS_TO_DAYS.keys()) + r")",
    re.IGNORECASE,
)


@dataclass
class SymptomExtractionService:
    def extract(self, text: str, explicit_symptoms: List[str] | None = None) -> List[str]:
        if explicit_symptoms:
            return explicit_symptoms

        text_lower = text.lower()
        tokens = text_lower.split()
        found = set()

        # longest match first
        for phrase_len in range(4, 0, -1):
            for i in range(len(tokens) - phrase_len + 1):
                phrase = " ".join(tokens[i:i+phrase_len])
                if phrase in SYMPTOM_MAP:
                    found.add(SYMPTOM_MAP[phrase])

        return list(found)

    def extract_body_part(self, text: str) -> str | None:
        text_lower = text.lower()
        tokens = text_lower.split()
        for phrase_len in range(4, 0, -1):
            for i in range(len(tokens) - phrase_len + 1):
                phrase = " ".join(tokens[i:i+phrase_len])
                if phrase in BODY_PART_MAP:
                    return BODY_PART_MAP[phrase]
        return None

    def extract_duration_days(self, text: str) -> float | None:
        match = DURATION_PATTERN.search(text.lower())
        if match:
            value = float(match.group(1))
            unit = match.group(2).lower()
            return round(value * DURATION_UNITS_TO_DAYS.get(unit, 1), 2)
        return None

    def extract_severity_score(self, text: str) -> float:
        text_lower = text.lower()
        score = 1.0
        for word, multiplier in SEVERITY_AMPLIFIERS.items():
            if word in text_lower:
                score *= multiplier
        for word, multiplier in SEVERITY_REDUCERS.items():
            if word in text_lower:
                score *= multiplier
        return round(min(score, 3.0), 2)


@dataclass
class TriageService:
    def assess(self, symptoms: List[str], body_part: str | None = None, duration_days: float | None = None, severity_score: float = 1.0) -> SymptomAnalysis:
        reasons = []
        level = "green"

        symptom_set = set(symptoms)

        # red flags
        for s in symptom_set:
            if s in RED_FLAG_SYMPTOMS:
                reasons.append(f"{s} is a high-risk symptom")
                level = "red"

        for (s, b) in RED_FLAG_COMBOS:
            if s in symptom_set and body_part == b:
                reasons.append(f"{s} in {b} is a potential emergency")
                level = "red"

        # yellow flags
        if level != "red":
            for s in symptom_set:
                if s in YELLOW_FLAG_SYMPTOMS:
                    reasons.append(f"{s} requires monitoring")
                    level = "yellow"

            if severity_score >= 2.0 and level != "red":
                reasons.append(f"high symptom intensity described (score {severity_score})")
                level = "yellow"

        # duration bump
        if duration_days is not None:
            if duration_days >= DURATION_RED_THRESHOLD and level != "red":
                reasons.append(f"symptom persisting {duration_days} days")
                level = "red"
            elif duration_days >= DURATION_YELLOW_THRESHOLD and level == "green":
                reasons.append(f"symptom persisting {duration_days} days")
                level = "yellow"

        # map to SymptomAnalysis model
        if level == "red":
            severity_int = 8
            risk = RiskLevel.HIGH
            urgency = "Seek immediate medical attention or go to the nearest emergency."
        elif level == "yellow":
            severity_int = 5
            risk = RiskLevel.MEDIUM
            urgency = "See a doctor within 24-48 hours. Monitor for worsening."
        else:
            severity_int = 2
            risk = RiskLevel.LOW
            urgency = "Rest, stay hydrated, monitor symptoms. Consult a doctor if it worsens."

        return SymptomAnalysis(
            symptoms=list(symptom_set) or ["unspecified"],
            severity_score=severity_int,
            risk_level=risk,
            possible_conditions=reasons if reasons else ["General symptom — monitor and consult if persistent"],
            urgency_recommendation=urgency,
        )


@dataclass
class DoctorRecommendationService:
    SPECIALIST_MAP = {
        frozenset(["chest pain", "chest tightness", "palpitations"]): "Cardiologist",
        frozenset(["breathlessness", "cough", "wheezing", "productive cough", "dry cough"]): "Pulmonologist",
        frozenset(["dizziness", "vertigo", "numbness", "tingling", "confusion", "seizure"]): "Neurologist",
        frozenset(["rash", "itching", "redness", "acne"]): "Dermatologist",
        frozenset(["vomiting", "diarrhea", "constipation", "bloating", "acidity", "acid reflux"]): "Gastroenterologist",
        frozenset(["burning urination", "frequent urination", "hematuria"]): "Urologist",
        frozenset(["joint pain", "muscle pain", "stiffness"]): "Orthopedist",
        frozenset(["red eyes", "blurred vision", "watery eyes"]): "Ophthalmologist",
        frozenset(["ear pain", "ear discharge", "nasal congestion", "runny nose"]): "ENT Specialist",
        frozenset(["anxiety", "depression", "insomnia", "panic"]): "Psychiatrist / Counselor",
    }

    def recommend(self, symptoms: List[str]) -> str:
        symptom_set = set(symptoms)
        for specialist_symptoms, specialist in self.SPECIALIST_MAP.items():
            if symptom_set & specialist_symptoms:
                return specialist
        return "General Physician"
