"""AI Judge System — Constitution Parser"""
import re
from typing import Dict, Optional

class ConstitutionParser:
    """Konstitutsiya matnini tahlil qilish"""
    def parse_article(self, text: str, article_num: str) -> Optional[str]:
        pattern = rf'(?:modda|Article|Статья)\s*{re.escape(article_num)}[.\s](.+?)(?=\n\n|\Z)'
        m = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        return m.group(1).strip() if m else None

    def extract_rights(self, text: str) -> Dict[str, str]:
        rights = {}
        for m in re.finditer(r'(\d+)-modda[.\s]+(.+?)(?=\d+-modda|\Z)', text, re.DOTALL):
            rights[m.group(1)] = m.group(2).strip()[:200]
        return rights
