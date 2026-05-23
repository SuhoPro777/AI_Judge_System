"""
AI Judge System — Privacy Guard
Shaxsiy ma'lumotlarni himoya qilish (GDPR/mahalliy qonunlar)
"""
import hashlib, re
from dataclasses import dataclass, field
from typing import Dict, List

@dataclass
class RedactionResult:
    original_length: int
    redacted_text: str
    items_redacted: int
    categories: List[str]

class PrivacyGuard:
    """Shaxsiy ma'lumotlarni aniqlash va yashirish"""

    PII_PATTERNS = {
        "phone":    (r'\b[\+]?[\d\s\-\(\)]{9,15}\b', "***-***-****"),
        "email":    (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z]{2,}\b', "***@***.***"),
        "passport": (r'\b[A-Z]{2}\d{7}\b', "**PASSPORT**"),
        "ssn":      (r'\b\d{3}-\d{2}-\d{4}\b', "***-**-****"),
        "iban":     (r'\b[A-Z]{2}\d{2}[A-Z0-9]{4}\d{7,19}\b', "**IBAN**"),
        "ip":       (r'\b(?:\d{1,3}\.){3}\d{1,3}\b', "***.***.***.***"),
        "name_uz":  (r'\b[A-Z][a-z]+\s[A-Z][a-z]+\s[A-Z][a-z]+ovich\b', "[SHAXS]"),
    }

    def redact(self, text: str, categories: List[str] = None) -> RedactionResult:
        result = text
        redacted = 0
        cats_used = []
        patterns = {k: v for k, v in self.PII_PATTERNS.items()
                    if not categories or k in categories}
        for cat, (pattern, replacement) in patterns.items():
            new = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
            if new != result:
                redacted += len(re.findall(pattern, result, re.IGNORECASE))
                cats_used.append(cat)
            result = new
        return RedactionResult(len(text), result, redacted, cats_used)

    def hash_pii(self, value: str) -> str:
        """Shaxsiy ma'lumotni bir tomonlama hash qilish"""
        return hashlib.sha256(value.encode()).hexdigest()[:16]

    def anonymize(self, data: dict) -> dict:
        """Dict'dagi shaxsiy ma'lumotlarni anonimlashtirish"""
        sensitive = {"name", "full_name", "email", "phone", "address", "passport"}
        result = {}
        for k, v in data.items():
            if k.lower() in sensitive and isinstance(v, str):
                result[k] = self.hash_pii(v)
            else:
                result[k] = v
        return result
