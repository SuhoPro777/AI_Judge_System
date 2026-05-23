"""
AI Judge System — Law Database
Qonunlar va huquqiy me'yorlar bazasi
"""

import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class LawRecord:
    id:          str
    country:     str
    code_name:   str             # "Jinoyat Kodeksi", "Fuqarolik Kodeksi"
    article:     str
    title:       str
    full_text:   str
    category:    str             # criminal | civil | administrative | constitutional
    keywords:    List[str]       = field(default_factory=list)
    penalties:   List[str]       = field(default_factory=list)
    effective_date: Optional[str]= None
    language:    str             = "uz"
    updated_at:  float           = field(default_factory=time.time)


class LawDatabase:
    """
    Qonunlar bazasi.
    O'zbekiston va xalqaro huquq me'yorlarini saqlaydi.
    """

    def __init__(self):
        self._records: Dict[str, LawRecord] = {}
        self._keyword_index: Dict[str, List[str]] = {}
        self._load_sample_laws()

    def _load_sample_laws(self):
        sample_laws = [
            LawRecord("uz_jk_164", "UZ", "Jinoyat Kodeksi", "164",
                      "O'g'irlik", "Birovning mol-mulkini yashirincha o'g'irlash...",
                      "criminal", ["o'g'irlik", "mol-mulk", "yashirincha"],
                      ["jarima", "2 yilgacha ozodlikdan mahrum etish"]),
            LawRecord("uz_jk_168", "UZ", "Jinoyat Kodeksi", "168",
                      "Firibgarlik", "Boshqalarni aldash yoki ishonchini suiste'mol qilish orqali...",
                      "criminal", ["firibgarlik", "aldash", "ishonch"],
                      ["jarima", "5 yilgacha ozodlikdan mahrum etish"]),
            LawRecord("uz_jk_278", "UZ", "Jinoyat Kodeksi", "278",
                      "Kompyuter axborot tizimlariga noqonuniy kirish",
                      "Kompyuter tizimlariga ruxsatsiz kirish...",
                      "criminal", ["kompyuter", "ruxsatsiz", "hacking", "kiberjinoyat"],
                      ["jarima", "3 yilgacha"]),
            LawRecord("uz_jk_97", "UZ", "Jinoyat Kodeksi", "97",
                      "Qasddan odam o'ldirish", "Qasddan odam o'ldirish...",
                      "criminal", ["o'ldirish", "qotillik", "hayot"],
                      ["8-15 yil yoki umrbod"]),
            LawRecord("uz_fk_14", "UZ", "Fuqarolik Kodeksi", "14",
                      "Mulk huquqi", "Fuqarolar qonuniy yo'l bilan mulk egasi bo'lishlari mumkin...",
                      "civil", ["mulk", "egalik", "xususiy"],
                      ["kompensatsiya", "qaytarish"]),
            LawRecord("uz_const_26", "UZ", "Konstitutsiya", "26",
                      "Aybsizlik prezumpsiyasi", "Hech kim aybli deb topilmagunicha aybsiz hisoblanadi...",
                      "constitutional", ["aybsizlik", "prezumpsiya", "hukm"],
                      []),
        ]
        for law in sample_laws:
            self._records[law.id] = law
            for kw in law.keywords:
                self._keyword_index.setdefault(kw, []).append(law.id)

    def search(
        self,
        query:    str,
        category: str       = None,
        country:  str       = "UZ",
        limit:    int       = 10,
    ) -> List[LawRecord]:
        q_lower  = query.lower()
        results  = []
        seen_ids: set = set()

        # Kalit so'z qidirish
        for kw, ids in self._keyword_index.items():
            if kw in q_lower or q_lower in kw:
                for lid in ids:
                    if lid not in seen_ids:
                        seen_ids.add(lid)

        # To'g'ridan-to'g'ri matn qidirish
        for rec in self._records.values():
            if rec.id not in seen_ids:
                if q_lower in rec.title.lower() or q_lower in rec.full_text.lower():
                    seen_ids.add(rec.id)

        results = [self._records[i] for i in seen_ids if i in self._records]

        if category:
            results = [r for r in results if r.category == category]
        if country:
            results = [r for r in results if r.country == country]

        return results[:limit]

    def get_by_article(self, code: str, article: str) -> Optional[LawRecord]:
        for rec in self._records.values():
            if article in rec.article and code.lower() in rec.code_name.lower():
                return rec
        return None

    def add_law(self, **kwargs) -> LawRecord:
        rec = LawRecord(id=str(uuid.uuid4()), **kwargs)
        self._records[rec.id] = rec
        for kw in rec.keywords:
            self._keyword_index.setdefault(kw, []).append(rec.id)
        return rec

    def stats(self) -> dict:
        cats: Dict[str, int] = {}
        for r in self._records.values():
            cats[r.category] = cats.get(r.category, 0) + 1
        return {"total": len(self._records), "categories": cats}
