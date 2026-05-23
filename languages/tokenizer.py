"""
AI Judge System — Tokenizer
Matnni tokenlarga ajratish
"""

import re
from typing import List, Dict, Optional


class LegalTokenizer:
    """
    Huquqiy matnlar uchun maxsus tokenizer.
    Yuridik atamalar va iboralarni to'g'ri ajratadi.
    """

    LEGAL_PHRASES = [
        "sud qarori", "jinoyat kodeksi", "fuqarolik kodeksi", "apellyatsiya",
        "criminal code", "civil code", "due process", "habeas corpus",
        "уголовный кодекс", "гражданский кодекс", "судебное решение",
    ]

    def __init__(self, language: str = "uz"):
        self.language = language
        self._phrase_index = {p: p.replace(" ", "_") for p in self.LEGAL_PHRASES}

    def tokenize(self, text: str) -> List[str]:
        """Matnni tokenlarga ajratish"""
        # Huquqiy iboralarni saqlash
        processed = text
        for phrase, token in self._phrase_index.items():
            processed = processed.replace(phrase, token)

        # Oddiy tokenizatsiya
        tokens = re.findall(r'\b\w+\b|[.,!?;:()\[\]{}]', processed.lower())

        # Huquqiy iboralarni qaytarish
        reverse = {v: k for k, v in self._phrase_index.items()}
        return [reverse.get(t, t) for t in tokens]

    def count_tokens(self, text: str) -> int:
        """Tokenlar sonini hisoblash (taxminiy)"""
        return len(text.split()) * 4 // 3

    def chunk(self, text: str, max_tokens: int = 512, overlap: int = 50) -> List[str]:
        """Uzun matnni qismlarga bo'lish"""
        words  = text.split()
        chunks = []
        step   = max_tokens - overlap
        for i in range(0, len(words), step):
            chunk = " ".join(words[i:i + max_tokens])
            chunks.append(chunk)
            if i + max_tokens >= len(words):
                break
        return chunks

    def extract_keywords(self, text: str, top_n: int = 10) -> List[str]:
        """Kalit so'zlarni ajratib olish"""
        tokens   = self.tokenize(text)
        freq: Dict[str, int] = {}
        stopwords = {"va", "bu", "u", "biz", "siz", "ular", "the", "a", "an", "и", "в", "на"}
        for token in tokens:
            if len(token) > 2 and token not in stopwords:
                freq[token] = freq.get(token, 0) + 1
        return sorted(freq, key=freq.get, reverse=True)[:top_n]
