"""
AI Judge System — O'zbekiston Jinoyat Kodeksi
Asosiy moddalar va ularning tavsifi
"""
from typing import Dict, List, Optional

ARTICLES: Dict[str, dict] = {
    "97":  {"title": "Qasddan odam o'ldirish", "section": "Hayotga qarshi", "min_years": 8, "max_years": 99, "category": "og'ir"},
    "104": {"title": "Qasddan og'ir tan jarohati", "section": "Sog'liqqa qarshi", "min_years": 2, "max_years": 8, "category": "o'rtacha"},
    "112": {"title": "Zo'rlash", "section": "Jinsiy erkinlikka qarshi", "min_years": 3, "max_years": 15, "category": "og'ir"},
    "164": {"title": "O'g'irlik", "section": "Mulkka qarshi", "min_years": 0, "max_years": 3, "category": "yengil"},
    "165": {"title": "Qaroqchilik", "section": "Mulkka qarshi", "min_years": 3, "max_years": 15, "category": "og'ir"},
    "168": {"title": "Firibgarlik", "section": "Mulkka qarshi", "min_years": 0, "max_years": 5, "category": "o'rtacha"},
    "178": {"title": "Tovlamachilik", "section": "Mulkka qarshi", "min_years": 3, "max_years": 10, "category": "og'ir"},
    "243": {"title": "Pul yuvish", "section": "Iqtisodiyotga qarshi", "min_years": 5, "max_years": 12, "category": "og'ir"},
    "244": {"title": "Kontrabanda", "section": "Iqtisodiyotga qarshi", "min_years": 3, "max_years": 10, "category": "o'rtacha"},
    "278": {"title": "Kompyuter tizimlariga noqonuniy kirish", "section": "Axborotga qarshi", "min_years": 0, "max_years": 5, "category": "o'rtacha"},
    "279": {"title": "Zararli dastur tarqatish", "section": "Axborotga qarshi", "min_years": 2, "max_years": 8, "category": "og'ir"},
    "282": {"title": "Poraxo'rlik", "section": "Davlatga qarshi", "min_years": 5, "max_years": 15, "category": "og'ir"},
    "283": {"title": "Pora berish", "section": "Davlatga qarshi", "min_years": 3, "max_years": 10, "category": "o'rtacha"},
}

def get_article(num: str) -> Optional[dict]:
    return ARTICLES.get(str(num))

def search_articles(query: str) -> List[dict]:
    q = query.lower()
    results = []
    for num, art in ARTICLES.items():
        if q in art["title"].lower() or q in art["section"].lower():
            results.append({"number": num, **art})
    return results

def get_penalty_range(article_num: str) -> Optional[Dict]:
    art = get_article(article_num)
    if not art:
        return None
    return {
        "article": article_num,
        "title":   art["title"],
        "min_years": art["min_years"],
        "max_years": art["max_years"],
        "category":  art["category"],
    }
