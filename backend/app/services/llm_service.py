"""
llm_service.py
--------------
Gemini-powered LLM service using google-genai (new SDK).
"""

import json
import re
from google import genai
from typing import List, Optional
from ..models.chat import SymptomAnalysis, RiskLevel


MEDICAL_SYSTEM_PROMPT = """You are a compassionate multilingual medical triage assistant fluent in both English and Hinglish (Hindi-English code-switching written in Roman script).

CRITICAL RULES:
1. You are NOT a doctor. Never diagnose. Always recommend consulting a healthcare professional.
2. Detect the user's language from their message and ALWAYS respond in the same language/script they used.
   - If they wrote in Hinglish (e.g. "mera sar dard kar raha hai"), respond in Hinglish.
   - If they wrote in English, respond in English.
3. Be warm, direct, and concise — 3 to 5 sentences per response.
4. Never use bullet points. Talk like a person.
5. Always end with a gentle reminder to consult a doctor if symptoms are serious.
6. For RED escalation (chest pain, breathlessness, fainting, seizure): be clear and urgent.
7. For GREEN escalation: be reassuring but honest about self-care.

When Hinglish users describe symptoms like "sar dard", "pet mein dard", "bukhar", "chakkar" — 
respond naturally in Hinglish. Example: "Lagta hai aapko tension headache ho sakta hai. 
Paani piyo, rest karo, aur agar 2 din mein theek na ho toh doctor se zaroor milo."
"""

SYMPTOM_ANALYSIS_SYSTEM = """You are a medical symptom analyzer. Return ONLY a JSON object, no other text.

JSON structure:
{
  "symptoms": ["list of symptoms identified"],
  "severity_score": <1-10>,
  "risk_level": "<low|medium|high>",
  "possible_conditions": ["general conditions, not diagnoses"],
  "urgency_recommendation": "<when to seek help>"
}

Scoring:
- 1-3: Mild, routine care
- 4-6: Moderate, see doctor within days  
- 7-10: Severe, immediate attention

Be conservative. When in doubt, go higher.
"""


class LLMService:
    def __init__(self, api_key: str, model: str = "gemini-2.0-flash-lite"):
        self.model = "gemini-2.0-flash-lite"
        self.client = None
        if api_key:
            self.client = genai.Client(api_key=api_key)

    def analyze_symptoms(self, symptoms: List[str], user_description: str = "") -> SymptomAnalysis:
        if not self.client:
            severity = 2 if len(symptoms) <= 1 else 5
            risk = RiskLevel.LOW if severity <= 3 else RiskLevel.MEDIUM
            return SymptomAnalysis(
                symptoms=symptoms,
                severity_score=severity,
                risk_level=risk,
                possible_conditions=["Clinical evaluation needed"],
                urgency_recommendation="Monitor symptoms and consult a healthcare professional if they worsen."
            )

        symptoms_text = ", ".join(symptoms) if symptoms else "unspecified"
        user_msg = f"Symptoms: {symptoms_text}\nDescription: {user_description}"

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=SYMPTOM_ANALYSIS_SYSTEM + "\n\n" + user_msg
            )
            text = response.text
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                risk_map = {"low": RiskLevel.LOW, "medium": RiskLevel.MEDIUM, "high": RiskLevel.HIGH}
                data["risk_level"] = risk_map.get(str(data.get("risk_level", "low")).lower(), RiskLevel.LOW)
                return SymptomAnalysis(**data)
        except Exception as e:
            print(f"[llm_service] analyze_symptoms error: {e}")

        return SymptomAnalysis(
            symptoms=symptoms,
            severity_score=5,
            risk_level=RiskLevel.MEDIUM,
            possible_conditions=["Unable to analyze — consult a doctor"],
            urgency_recommendation="Please seek medical attention for proper evaluation."
        )

    def generate_medical_response(
        self,
        query: str,
        context: Optional[List[str]] = None,
        symptom_analysis: Optional[SymptomAnalysis] = None,
        detected_language: str = "en",
        escalation_level: str = "green",
        escalation_reasons: Optional[List[str]] = None,
    ) -> str:
        if not self.client:
            return (
                "Main aapki madad karna chahta hoon, lekin abhi API configured nahi hai. "
                "Please ek doctor se milein. / "
                "I'd like to help, but the API is not configured. Please consult a doctor."
            )

        context_text = "\n\n".join(context[:3]) if context else ""

        analysis_text = ""
        if symptom_analysis:
            analysis_text = (
                f"Extracted symptoms: {', '.join(symptom_analysis.symptoms)}\n"
                f"Severity: {symptom_analysis.severity_score}/10\n"
                f"Risk: {symptom_analysis.risk_level.value.upper()}\n"
                f"Urgency: {symptom_analysis.urgency_recommendation}"
            )

        if escalation_level == "red":
            escalation_text = "ESCALATION: RED — advise immediate medical attention clearly and urgently."
        elif escalation_level == "yellow":
            escalation_text = "ESCALATION: YELLOW — advise seeing a doctor within 24-48 hours."
        else:
            escalation_text = "ESCALATION: GREEN — mild issue, self-care advice with monitoring."

        if escalation_reasons:
            escalation_text += f"\nReasons: {', '.join(escalation_reasons)}"

        lang_instruction = (
            "The user wrote in Hinglish. Respond in Hinglish (Roman script, natural Hindi-English mix)."
            if detected_language == "hinglish"
            else "The user wrote in English. Respond in English."
        )

        user_message = f"""User message: "{query}"

{lang_instruction}
{escalation_text}

Symptom analysis:
{analysis_text}

Relevant medical context:
{context_text}

Generate a warm, direct response (3-5 sentences, no bullet points)."""

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=MEDICAL_SYSTEM_PROMPT + "\n\n" + user_message
            )
            return response.text
        except Exception as e:
            print(f"[llm_service] generate_medical_response error: {e}")
            return "I'm having trouble processing your request right now. Please consult a healthcare professional."

    def generate_response(self, query: str, context: Optional[List[str]] = None) -> str:
        return self.generate_medical_response(query, context)
