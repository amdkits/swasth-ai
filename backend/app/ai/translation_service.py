"""
translation_service.py
-----------------------
Language detection limited to English and Hinglish only.
Uses the comprehensive HINGLISH_MARKERS from medical_vocab.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from medical_vocab import HINGLISH_MARKERS
from typing import Dict


class TranslationService:
    supported_languages = {
        "en": "English",
        "hinglish": "Hinglish",
    }

    def detect_language(self, text: str) -> str:
        """Returns 'hinglish' or 'en'."""
        words = set(text.lower().split())
        if len(words & HINGLISH_MARKERS) >= 1:
            return "hinglish"
        return "en"

    def translate_to_english(self, text: str, source_lang: str) -> str:
        # Hinglish is already parseable by English models — no translation needed.
        # XLM-RoBERTa handles it natively. Pass through as-is.
        return text

    def translate_from_english(self, text: str, target_lang: str) -> str:
        # Responses are generated directly in the user's language by the LLM.
        return text

    def language_metadata(self, lang_code: str) -> Dict[str, str]:
        return {
            "code": lang_code,
            "name": self.supported_languages.get(lang_code, "English"),
        }
