"""AI Judge System — Validation Utils"""
import re
from typing import Any, Dict, List, Optional, Tuple

def validate_confidence(value: float, name: str = "confidence") -> Tuple[bool, str]:
    if not isinstance(value, (int, float)):
        return False, f"{name} raqam bo'lishi kerak"
    if not 0.0 <= value <= 1.0:
        return False, f"{name} 0.0 va 1.0 oralig'ida bo'lishi kerak"
    return True, ""

def validate_case_type(case_type: str) -> bool:
    allowed = {"criminal", "civil", "administrative", "cyber", "financial", "general"}
    return case_type in allowed

def validate_language(lang_code: str) -> bool:
    allowed = {"uz", "ru", "en", "ar", "zh", "fr", "de", "es", "tr", "kk", "tj", "ky"}
    return lang_code in allowed

def sanitize_string(s: str, max_len: int = 10000) -> str:
    if not isinstance(s, str):
        return ""
    s = s.strip()[:max_len]
    s = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', s)
    return s

def validate_required(data: dict, fields: List[str]) -> Tuple[bool, List[str]]:
    missing = [f for f in fields if not data.get(f)]
    return len(missing) == 0, missing

def is_valid_ip(ip: str) -> bool:
    pattern = r'^(?:\d{1,3}\.){3}\d{1,3}$'
    if not re.match(pattern, ip):
        return False
    return all(0 <= int(p) <= 255 for p in ip.split('.'))

def is_valid_email(email: str) -> bool:
    return bool(re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email))
