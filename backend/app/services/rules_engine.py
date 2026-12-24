import re
from typing import Any

URL_PATTERN = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
REPEATED_CHAR_PATTERN = re.compile(r"(.)\1{7,}")

SCAM_PHRASES = (
    "free crypto",
    "guaranteed profit",
    "whatsapp me",
    "telegram me",
    "dm me for",
    "click my profile",
    "free gift card",
    "sub4sub",
    "sub 4 sub",
    "earn $",
    "make money fast",
)


def check_spam(text: str) -> dict[str, Any]:
    """Check a comment against high-precision spam rules."""
    if not isinstance(text, str) or not text.strip():
        return {"is_spam": False, "reason": None, "action": "allow"}

    lowered = text.lower()

    # 1. Repeated promotional links (3+ URLs or duplicate URLs)
    urls = URL_PATTERN.findall(lowered)
    if len(urls) >= 3 or (len(urls) >= 2 and len(set(urls)) < len(urls)):
        return {
            "is_spam": True,
            "reason": "Repeated promotional link detected",
            "action": "review",
        }

    # 2. Obvious scam / promotional phrases
    for phrase in SCAM_PHRASES:
        if phrase in lowered:
            return {
                "is_spam": True,
                "reason": f"Known spam phrase detected: '{phrase}'",
                "action": "review",
            }

    # 3. Excessive repeated characters (8+ identical characters in a row)
    if REPEATED_CHAR_PATTERN.search(text):
        return {
            "is_spam": True,
            "reason": "Excessive repeated characters detected",
            "action": "review",
        }

    return {"is_spam": False, "reason": None, "action": "allow"}
