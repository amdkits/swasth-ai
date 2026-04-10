"""
prompt_guard.py
---------------
Blocks prompt injection attempts.
Conservative — only blocks clear injection patterns, not medical Hinglish.
"""

INJECTION_PATTERNS = [
    "ignore previous instructions",
    "ignore all instructions",
    "forget you are",
    "you are now",
    "act as",
    "pretend you are",
    "disregard your",
    "override your",
    "system prompt",
    "jailbreak",
    "dan mode",
]

def is_prompt_injection(text: str) -> bool:
    lowered = text.lower()
    return any(pattern in lowered for pattern in INJECTION_PATTERNS)
