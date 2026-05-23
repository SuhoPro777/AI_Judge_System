"""
AI Judge System — O'zbekiston Fuqarolik Kodeksi
Asosiy moddalar
"""
from typing import Dict, List, Optional

ARTICLES: Dict[str, dict] = {
    "1":   {"title": "Fuqarolik qonunchiligi", "section": "Umumiy qoidalar"},
    "14":  {"title": "Mulk huquqi", "section": "Mulkiy huquqlar"},
    "327": {"title": "Shartnoma erkinligi", "section": "Shartnomalar"},
    "330": {"title": "Shartnoma majburiyati", "section": "Shartnomalar"},
    "380": {"title": "Zarar qoplash", "section": "Javobgarlik"},
    "456": {"title": "Meros huquqi", "section": "Meros"},
    "477": {"title": "Nikoh shartnomasi", "section": "Oila huquqi"},
    "500": {"title": "Intellektual mulk", "section": "Intellektual huquq"},
}

def get_article(num: str) -> Optional[dict]:
    return ARTICLES.get(str(num))

def search_articles(query: str) -> List[dict]:
    q = query.lower()
    return [{"number": k, **v} for k, v in ARTICLES.items()
            if q in v["title"].lower() or q in v["section"].lower()]
