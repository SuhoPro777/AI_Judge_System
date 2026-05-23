"""
AI Judge System — Local Chat Engine
API siz, to'liq lokal ishlaydigan huquqiy suhbat tizimi.
Qoida asosidagi NLU + bilim bazasi orqali ishlaydi.
"""

import re
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple


# ─── Ma'lumot modeli ──────────────────────────────────────────────────────────

@dataclass
class ChatResponse:
    text: str
    confidence: float = 0.9
    sources: List[str] = field(default_factory=list)
    intent: str = "general"


# ─── Bilim bazasi ─────────────────────────────────────────────────────────────

LEGAL_KB = {
    # Asosiy huquqiy tushunchalar
    "aybsizlik_prezumpsiyasi": {
        "keywords": ["aybsizlik", "prezumpsiya", "aybsiz hisoblanadi", "presumption"],
        "answer": (
            "Aybsizlik prezumpsiyasi — O'zbekiston Konstitutsiyasining 26-moddasida "
            "mustahkamlangan asosiy huquqiy tamoyil.\n\n"
            "Mazmuni: Hech kim sudning qonuniy kuchga kirgan hukmi bilan aybdor deb "
            "topilmaguncha, u aybsiz deb hisoblanadi.\n\n"
            "Amaliy ahamiyati:\n"
            "  • Aybni isbotlash majburiyati prokuror (davlat) zimmasida\n"
            "  • Ayblanuvchi o'z aybsizligini isbotlashga majbur emas\n"
            "  • Shubhali holat ayblanuvchi foydasiga talqin etiladi\n"
            "  • Dalillar yetarli bo'lmasa, berk qilish hukmi chiqariladi\n\n"
            "Manbalar: O'zbekiston Konstitutsiyasi 26-modda, JPK 23-modda."
        ),
        "sources": ["Konstitutsiya 26-modda", "JPK 23-modda"]
    },

    "dalillar": {
        "keywords": ["dalil", "dalillar", "isbotlash", "evidence", "proof", "ko'rsatma"],
        "answer": (
            "Huquqiy jarayonda dalillar turlari:\n\n"
            "1. Moddiy dalillar (0.85-0.95 ishonch)\n"
            "   • Jismoniy buyumlar, qurollar, hujjatlar\n"
            "   • Sud-tibbiy ekspertiza natijalari\n\n"
            "2. Raqamli dalillar (0.80-0.95 ishonch)\n"
            "   • Server loglari, IP manzillar\n"
            "   • Elektron xabarlar, qo'ng'iroq yozuvlari\n"
            "   • Kamera yozuvlari, metadata\n\n"
            "3. Guvoh ko'rsatmalari (0.60-0.80 ishonch)\n"
            "   • Ko'zi bilan ko'rgan shaxslar\n"
            "   • Ekspert xulosalari\n\n"
            "4. Hujjatli dalillar (0.75-0.90 ishonch)\n"
            "   • Rasmiy hujjatlar, shartnomalar\n"
            "   • Bank ko'chirmasi, soliq ma'lumotlari\n\n"
            "Muhim: Dalillar qonuniy yo'l bilan to'plangan bo'lishi shart. "
            "Noqonuniy to'plangan dalil sudda qabul qilinmaydi (JPK 88-modda)."
        ),
        "sources": ["JPK 88-modda", "JPK 81-90-moddalar"]
    },

    "kiberjinoyat": {
        "keywords": ["kiber", "hacking", "kompyuter", "ruxsatsiz kirish", "server", "ddos",
                     "virus", "zararli dastur", "ma'lumot o'g'irlash", "hack"],
        "answer": (
            "O'zbekiston Jinoyat Kodeksida kiberjinoyatlar:\n\n"
            "📌 278-modda — Kompyuter tizimlariga noqonuniy kirish\n"
            "   Jazo: jarima yoki 5 yilgacha ozodlikdan mahrum etish\n"
            "   Og'irlashtiruvchi holat: guruh bo'lib, katta zarar bilan — 8 yilgacha\n\n"
            "📌 279-modda — Zararli dastur yaratish va tarqatish\n"
            "   Jazo: 2 yildan 8 yilgacha\n\n"
            "📌 280-modda — Kompyuter ma'lumotlarini o'zgartirish\n"
            "   Jazo: jarima yoki 3 yilgacha\n\n"
            "Isbotlash uchun kerakli dalillar:\n"
            "  ✓ Server log fayllari (kirish vaqti, IP manzil)\n"
            "  ✓ Tarmoq trafik tahlili\n"
            "  ✓ Forensik ekspertiza xulosasi\n"
            "  ✓ ISP ma'lumotlari (IP egasini aniqlash)\n"
            "  ✓ Zarar miqdori hisob-kitobi"
        ),
        "sources": ["JK 278-modda", "JK 279-modda", "JK 280-modda"]
    },

    "ogirlik": {
        "keywords": ["o'g'irlik", "o'g'ri", "o'marilgan", "yashirincha oldi", "mol-mulk oldi"],
        "answer": (
            "O'g'irlik — JK 164-modda\n\n"
            "Ta'rif: Birovning mol-mulkini yashirincha o'g'irlash.\n\n"
            "Jarolar:\n"
            "  • Oddiy holat: jarima yoki 3 yilgacha\n"
            "  • Takroran yoki guruh bo'lib: 5 yilgacha\n"
            "  • Katta miqdorda (10+ MLY so'm): 7 yilgacha\n"
            "  • O'ta katta miqdorda: 10 yilgacha\n\n"
            "Jinoyat tarkibi (4 element):\n"
            "  1. Ob'ekt: boshqa shaxsning mulki\n"
            "  2. Ob'ektiv tomon: yashirincha harakatlar\n"
            "  3. Sub'ekt: 14 yoshdan yuqori shaxs\n"
            "  4. Sub'ektiv tomon: to'g'ridan-to'g'ri maqsad (qasd)"
        ),
        "sources": ["JK 164-modda", "JK 165-modda (qaroqchilik)"]
    },

    "firibgarlik": {
        "keywords": ["firibgarlik", "aldash", "aldadi", "ishonchini suiste'mol", "scam"],
        "answer": (
            "Firibgarlik — JK 168-modda\n\n"
            "Ta'rif: Aldash yoki ishonchni suiste'mol qilish yo'li bilan mol-mulk egallash.\n\n"
            "Farqi o'g'irlikdan: O'g'irlikda jabrlanuvchi bilmaydi, "
            "firibgarlikda o'zi beradi (aldanib).\n\n"
            "Jazo:\n"
            "  • Asosiy holat: jarima yoki 5 yilgacha\n"
            "  • Takroran: 8 yilgacha\n"
            "  • Tashkiliy guruh: 12 yilgacha\n\n"
            "Isbotlash uchun: muloqot yozuvlari, pul o'tkazmalari, shohidlar."
        ),
        "sources": ["JK 168-modda"]
    },

    "qotillik": {
        "keywords": ["qotillik", "o'ldirish", "hayotdan mahrum", "jinoyat", "97"],
        "answer": (
            "Qasddan odam o'ldirish — JK 97-modda\n\n"
            "Bu eng og'ir jinoyat toifasiga kiradi.\n\n"
            "Jazo:\n"
            "  • Oddiy holat: 8-15 yil\n"
            "  • Og'irlashtiruvchi holatlar (oldindan rejalashtirish, guruh, "
            "foyda uchun): 15-20 yil yoki umrbod\n\n"
            "Ehtiyotsizlik bilan odam o'limi (JK 101): 5 yilgacha\n\n"
            "Zarur dalillar: sud-tibbiy ekspertiza, ko'riklar bayonnomasi, "
            "guvoh ko'rsatmalari, forensik tahlil."
        ),
        "sources": ["JK 97-modda", "JK 101-modda"]
    },

    "pora": {
        "keywords": ["pora", "poraxo'rlik", "pora oldi", "pora berdi", "korrupsiya", "282", "283"],
        "answer": (
            "Poraxo'rlik jinoyatlari:\n\n"
            "📌 282-modda — Pora olish\n"
            "   Mansabdor shaxs o'z vakolatidan foydalanib pora qabul qilishi\n"
            "   Jazo: 5-15 yil + mulk musodirasi\n\n"
            "📌 283-modda — Pora berish\n"
            "   Mansabdor shaxsga pora taklif qilish/berish\n"
            "   Jazo: 3-10 yil\n\n"
            "Muhim: Pora bergan shaxs, pora berish talab qilingan bo'lsa "
            "yoki bu haqda darhol xabar bersa — javobgarlikdan ozod etilishi mumkin.\n\n"
            "Isbotlash: bank o'tkazmalari, yashirin kamera/audio, guvohlar."
        ),
        "sources": ["JK 282-modda", "JK 283-modda", "Korrupsiyaga qarshi kurash to'g'risida qonun"]
    },

    "jarima": {
        "keywords": ["jarima", "jazo", "hukm", "qancha yil", "jazolash", "ceza"],
        "answer": (
            "Jazolar tizimi (O'zbekiston JK):\n\n"
            "1. Jarima (pul) — yengil jinoyatlar\n"
            "2. Majburiy mehnat — 6 oygacha\n"
            "3. Erkinlikni cheklash — 5 yilgacha\n"
            "4. Ozodlikdan mahrum etish — belgilangan muddat\n"
            "5. Umrbod ozodlikdan mahrum etish — eng og'ir jinoyatlar\n\n"
            "Jazoni yumshatuvchi holat: birinchi marta, o'zi xabar berish, zarar qoplash\n"
            "Jazoni og'irlashtiruvchi: takroran, guruh, katta zarar, bolalarga nisbatan\n\n"
            "Jazo muddatini aniqlash uchun aniq jinoyat moddasini aytishingiz kerak."
        ),
        "sources": ["JK 43-76-moddalar (Jazolar tizimi)"]
    },

    "guvoh": {
        "keywords": ["guvoh", "ko'rsatma", "shohid", "witness", "guvohlik"],
        "answer": (
            "Guvohlik ko'rsatmalari (JPK):\n\n"
            "Guvoh huquqlari:\n"
            "  • Til bilmaslik — tarjimon talab qilish huquqi\n"
            "  • Yaqin qarindoshlari aleyhiga ko'rsatma bermaslik (Konstitutsiya 28-modda)\n"
            "  • Advokat yordamidan foydalanish\n\n"
            "Guvoh majburiyatlari:\n"
            "  • To'g'ri ko'rsatma berish\n"
            "  • Yolg'on ko'rsatma berish — JK 238-modda bo'yicha javobgarlik\n\n"
            "Ko'rsatma kuchi:\n"
            "  • Bevosita ko'rgan — yuqori\n"
            "  • Eshitgan — o'rta\n"
            "  • Ikkinchi qo'ldan eshitgan — past\n\n"
            "Ko'rsatma yozib olinadi, imzolattiriladi, sudda qayta o'qib eshittiriladi."
        ),
        "sources": ["JPK 70-78-moddalar", "Konstitutsiya 28-modda"]
    },

    "advokat": {
        "keywords": ["advokat", "himoyachi", "huquqiy yordam", "lawyer", "attorney"],
        "answer": (
            "Advokat (himoyachi) huquqlari:\n\n"
            "  • Ish materiallarini ko'rib chiqish\n"
            "  • Mijoz bilan maxfiy uchrashish\n"
            "  • Dalillar to'plash va taqdim etish\n"
            "  • Sud majlisida qatnashish\n"
            "  • Apellyatsiya berish\n\n"
            "Qachon kerak:\n"
            "  • Hibsga olinganda — darhol (24 soat ichida)\n"
            "  • Tergov harakatlari boshlanishidan oldin\n"
            "  • Ayblov qo'yilgandan keyin\n\n"
            "Bepul advokat:\n"
            "  Moddiy ahvoli yomon bo'lsa, davlat hisobidan advokat taqdim etiladi "
            "(JPK 49-modda). Bu konstitutsiyaviy huquq (Konstitutsiya 116-modda)."
        ),
        "sources": ["Konstitutsiya 116-modda", "JPK 49-modda", "Advokatlik faoliyati to'g'risida qonun"]
    },

    "hibsga_olish": {
        "keywords": ["hibsga olish", "tutib olish", "qamoq", "arrest", "ushlamoq", "qamash"],
        "answer": (
            "Hibsga olish tartibi (JPK 221-modda):\n\n"
            "Asoslar:\n"
            "  1. Jinoyat ustida qo'lga tushirilgan\n"
            "  2. Guvohlar ko'rsatgan\n"
            "  3. Jinoyat izlari topilgan\n"
            "  4. Qochib ketish xavfi bor\n\n"
            "Muddatlar:\n"
            "  • Dastlabki ushlab turish: 48 soat\n"
            "  • Sudya sanksiyasi bilan: 72 soatgacha\n"
            "  • Sudya qarori bilan qo'shimcha: 10 sutkagacha\n\n"
            "Hibsga olingan shaxs huquqlari:\n"
            "  ✓ Darhol advokat talab qilish\n"
            "  ✓ Oiласига xabar berishni talab qilish\n"
            "  ✓ Surishtiruvchi savollariga javob bermaslik (Konstitutsiya 26-modda)\n"
            "  ✓ Tibbiy ko'rikdan o'tish"
        ),
        "sources": ["JPK 221-225-moddalar", "Konstitutsiya 25-modda"]
    },

    "fuqarolik": {
        "keywords": ["fuqarolik", "shartnoma", "zarar", "kompensatsiya", "mulk", "meros", "nikoh"],
        "answer": (
            "Fuqarolik huquqi asoslari (O'zbekiston FK):\n\n"
            "Asosiy institutlar:\n"
            "  • Mulk huquqi (FK 14-modda) — ega bo'lish, foydalanish, tasarruf etish\n"
            "  • Shartnoma huquqi (FK 327) — erkin tuzish, majburiylik\n"
            "  • Zarar qoplash (FK 380) — to'liq qoplash tamoyili\n"
            "  • Meros (FK 456) — qonuniy va vasiyatnomaviy\n\n"
            "Fuqarolik da'vosi uchun:\n"
            "  1. Zarar bo'lishi\n"
            "  2. Qonunga zid harakat\n"
            "  3. Sabab-natija bog'liqligi\n"
            "  4. Aybdorlik\n\n"
            "Murojaat muddati (davlat ta'qib muddati): 3 yil (umumiy holat)."
        ),
        "sources": ["O'zbekiston Fuqarolik Kodeksi", "FK 380-modda"]
    },

    "apellyatsiya": {
        "keywords": ["apellyatsiya", "shikoyat", "hukm ustidan", "qarorga norozilik", "cassation"],
        "answer": (
            "Apellyatsiya va kassatsiya:\n\n"
            "Apellyatsiya (birinchi daraja):\n"
            "  • Muddati: hukm e'lon qilinganidan 10 kun ichida\n"
            "  • Yuqori instansiya: viloyat sudi\n"
            "  • Ko'rib chiqish muddati: 1 oy\n\n"
            "Kassatsiya (ikkinchi daraja):\n"
            "  • Muddati: apellyatsiya qaroridan 6 oy\n"
            "  • Instansiya: Oliy sud\n\n"
            "Shikoyat asoslari:\n"
            "  ✓ Qonun buzilishi\n"
            "  ✓ Yangi dalillar paydo bo'lishi\n"
            "  ✓ Protsessual xatolar\n"
            "  ✓ Jazo o'lchamining noto'g'riligi\n\n"
            "Shikoyat yozma shaklda, asoslar ko'rsatilgan holda beriladi."
        ),
        "sources": ["JPK 400-430-moddalar"]
    },

    "qonuniy_muddat": {
        "keywords": ["muddat", "qachon", "ta'qib muddati", "prescripciya", "eskirish"],
        "answer": (
            "Jinoyat ta'qibining eskirish muddatlari (JK 64-modda):\n\n"
            "  • Yengil jinoyat (5 yilgacha jazo): 3 yil\n"
            "  • O'rtacha og'ir (10 yilgacha): 7 yil\n"
            "  • Og'ir (10 yildan ortiq): 15 yil\n"
            "  • O'ta og'ir (umrbod): eskirish yo'q\n\n"
            "Fuqarolik da'vosi uchun:\n"
            "  • Umumiy muddat: 3 yil\n"
            "  • Qisqartirilgan: 1 yil (ba'zi holatlarda)\n"
            "  • Uzaytirilgan: 10 yil (mulk huquqlari)\n\n"
            "Muddat hisobi: jinoyat qilingan (yoki ma'lum bo'lgan) kundan boshlanadi."
        ),
        "sources": ["JK 64-modda", "FK 150-163-moddalar"]
    },

    "ish_holati": {
        "keywords": ["ish holati", "hozirgi ish", "tahlil", "verdict", "hukm nima", "natija"],
        "answer": None,  # dinamik javob — ish kontekstidan
        "sources": []
    },

    "salom": {
        "keywords": ["salom", "assalomu alaykum", "siz kimSiz", "nima qilasiz",
                     "tanishing", "yordam", "help", "hi", "hello"],
        "answer": (
            "Assalomu alaykum! Men AI Judge System — huquqiy ish tahlil qiluvchi "
            "intellektual tizimman.\n\n"
            "Men sizga quyidagilarda yordam bera olaman:\n\n"
            "⚖  Huquqiy savollar — qonun moddalari, jazo miqdori\n"
            "📋  Dalillarni baholash — qaysi dalil qanchalik kuchli\n"
            "🔍  Ish tahlili — hozirgi ish bo'yicha xulosa\n"
            "📚  Huquqiy tushunchalar — aybsizlik prezumpsiyasi va h.k.\n\n"
            "Savol bering, javob beraman!"
        ),
        "sources": []
    },

    "rahmat": {
        "keywords": ["rahmat", "tashakkur", "yaxshi", "zo'r", "barakalla", "thanks"],
        "answer": "Iltimos! Yana savollaringiz bo'lsa, bemalol so'rang. Yordam berishga tayyorman.",
        "sources": []
    }
}

# Ish holati uchun dinamik javoblar
CASE_VERDICT_LABELS = {
    "guilty":       "AYBDOR",
    "not_guilty":   "AYBSIZ",
    "insufficient": "DALIL YETARLI EMAS",
    "suspended":    "KO'RIB CHIQILMOQDA",
    "dismissed":    "BEK QIL'INDI",
    "referred":     "YO'NALTIRILDI",
}

# Savol turlari uchun fallback javoblar
FALLBACK_RESPONSES = [
    "Bu savol bo'yicha aniq ma'lumot bazamda yo'q. Quyidagi mavzularda yordam bera olaman:\n"
    "  • Aybsizlik prezumpsiyasi\n"
    "  • Dalillar turlari va kuchi\n"
    "  • Kiberjinoyat moddalari (JK 278-280)\n"
    "  • O'g'irlik, firibgarlik, pora\n"
    "  • Hibsga olish tartibi\n"
    "  • Advokat huquqlari\n"
    "  • Apellyatsiya qilish\n\n"
    "Aniqroq savol bersangiz, to'liqroq javob beraman.",
]


# ─── Asosiy chat engine ───────────────────────────────────────────────────────

class LocalChatEngine:
    """
    API siz, to'liq lokal ishlaydi.
    Qoida + kalit so'z + kontekst asosida javob beradi.
    """

    def __init__(self):
        self._kb = LEGAL_KB
        # Pre-index: barcha kalit so'zlarni tekshirish uchun
        self._index: Dict[str, str] = {}
        for topic, data in self._kb.items():
            for kw in data["keywords"]:
                self._index[kw.lower()] = topic

    def respond(
        self,
        message: str,
        case=None,          # Case ob'ekti (ixtiyoriy)
        verdict: dict = None,
    ) -> ChatResponse:
        """
        Foydalanuvchi xabariga lokal javob qaytarish.

        :param message:  Foydalanuvchi xabari
        :param case:     Joriy Case ob'ekti (ish ma'lumotlari)
        :param verdict:  So'nggi tahlil natijalari
        """
        msg_lower = message.lower().strip()

        # 1. Ish haqida so'ralyaptimi?
        case_question = self._is_case_question(msg_lower)
        if case_question and case:
            return self._case_context_response(message, case, verdict)

        # 2. Kalit so'z bo'yicha topic topish
        topic, score = self._match_topic(msg_lower)

        if topic and score >= 1:
            data = self._kb[topic]

            # Dinamik javob kerakmi?
            if data["answer"] is None and case:
                return self._case_context_response(message, case, verdict)
            elif data["answer"] is None:
                return ChatResponse(
                    text="Ish haqida so'rayapsiz, lekin hozircha ish ochilmagan. "
                         "Avval ish yaratib, tahlil qiling.",
                    confidence=0.7,
                    intent="case_inquiry"
                )

            return ChatResponse(
                text=data["answer"],
                confidence=min(0.7 + score * 0.05, 0.99),
                sources=data["sources"],
                intent=topic
            )

        # 3. Raqam/modda so'rayaptimi?
        article_match = self._match_article(msg_lower)
        if article_match:
            return article_match

        # 4. Ish konteksti bilan fallback
        if case:
            return self._case_context_response(message, case, verdict)

        # 5. Umumiy fallback
        return ChatResponse(
            text=FALLBACK_RESPONSES[0],
            confidence=0.4,
            intent="fallback"
        )

    # ─── Ichki metodlar ───────────────────────────────────────────────────────

    def _match_topic(self, msg: str) -> Tuple[Optional[str], int]:
        """Mavzuni aniqlash — nechta kalit so'z mos kelganini hisoblaydi."""
        scores: Dict[str, int] = {}
        for kw, topic in self._index.items():
            if kw in msg:
                scores[topic] = scores.get(topic, 0) + 1
        if not scores:
            return None, 0
        best = max(scores, key=scores.get)
        return best, scores[best]

    def _is_case_question(self, msg: str) -> bool:
        """Ish haqida so'ralayotganini aniqlash."""
        markers = [
            "bu ishda", "hozirgi ish", "ish haqida", "ish holati",
            "tahlil natijasi", "hukm", "verdict", "aybdormi",
            "dalil", "tomonlar", "kim aybdor", "qanday natija",
            "ish bo'yicha", "qanday hukm", "natijasi nima"
        ]
        return any(m in msg for m in markers)

    def _match_article(self, msg: str) -> Optional[ChatResponse]:
        """JK/FK modda raqamini aniqlash."""
        # "278-modda", "jk 97", "164 modda" kabi shakllar
        patterns = [
            r'(\d{2,3})[- ]?modda',
            r'jk[- ]?(\d{2,3})',
            r'fk[- ]?(\d{2,3})',
            r'jpk[- ]?(\d{2,3})',
            r'(\d{2,3})[- ]?chi\s+modda',
        ]
        for pat in patterns:
            m = re.search(pat, msg)
            if m:
                num = m.group(1)
                return self._article_info(num, msg)
        return None

    def _article_info(self, num: str, msg: str) -> ChatResponse:
        """Modda raqami bo'yicha ma'lumot."""
        from law.criminal_law.uzbek_criminal_code import ARTICLES as JK
        from law.civil_law.uzbek_civil_code import ARTICLES as FK

        if num in JK:
            art = JK[num]
            text = (
                f"JK {num}-modda — {art['title']}\n\n"
                f"Bo'lim: {art['section']}\n"
                f"Toifa: {art['category']}\n"
                f"Jazo muddati: {art['min_years']} yildan {art['max_years']} yilgacha"
            )
            if art['max_years'] >= 99:
                text += " (umrbod)"
            return ChatResponse(
                text=text, confidence=0.98,
                sources=[f"JK {num}-modda"], intent="article_lookup"
            )
        elif num in FK:
            art = FK[num]
            return ChatResponse(
                text=f"FK {num}-modda — {art['title']}\n\nBo'lim: {art['section']}",
                confidence=0.97,
                sources=[f"FK {num}-modda"], intent="article_lookup"
            )
        else:
            return ChatResponse(
                text=f"{num}-modda ma'lumot bazasida topilmadi. "
                     f"Mavjud JK moddalari: 97, 104, 112, 164, 165, 168, 178, "
                     f"243, 244, 278, 279, 282, 283.",
                confidence=0.6,
                intent="article_not_found"
            )

    def _case_context_response(
        self,
        message: str,
        case,
        verdict: dict = None,
    ) -> ChatResponse:
        """Ish kontekstidan foydalanib javob berish."""
        msg_lower = message.lower()

        # Hukm haqida
        if verdict and any(w in msg_lower for w in
                           ["hukm", "verdict", "natija", "aybdor", "aybsiz", "xulosa"]):
            v_type = verdict.get("verdict", "unknown")
            v_label = CASE_VERDICT_LABELS.get(v_type, v_type.upper())
            conf = verdict.get("confidence", 0)
            recs = verdict.get("recommendations", [])

            text = (
                f"'{case.title}' ishi bo'yicha tahlil natijalari:\n\n"
                f"  Hukm:    {v_label}\n"
                f"  Ishonch: {conf:.1%}\n"
                f"  Yakuniy: {'Ha' if verdict.get('is_final') else 'Qoshimcha dalil kerak'}\n\n"
                f"Qonunlar: {', '.join(verdict.get('applicable_laws', ['aniqlanmagan']))}\n\n"
                f"Xulosa:\n  {verdict.get('summary', '─')}"
            )
            if recs:
                text += "\n\nTavsiyalar:\n" + "\n".join(f"  • {r}" for r in recs)
            return ChatResponse(text=text, confidence=0.95, intent="verdict_query")

        # Dalillar haqida
        if any(w in msg_lower for w in ["dalil", "isbotlash", "nechta dalil"]):
            evs = case.evidence
            if not evs:
                return ChatResponse(
                    text="Bu ishda hali dalil qo'shilmagan.",
                    confidence=0.9, intent="evidence_query"
                )
            lines = [f"'{case.title}' ishida {len(evs)} ta dalil:\n"]
            for i, ev in enumerate(evs, 1):
                sup = "✓" if ev.get("supports_verdict") else "✗"
                lines.append(
                    f"  {i}. [{ev.get('type','?')[:12]}] {ev.get('content','')[:60]}...\n"
                    f"     Manba: {ev.get('source','?')} | Ishonch: {ev.get('reliability',0):.0%} {sup}"
                )
            return ChatResponse(
                text="\n".join(lines), confidence=0.95, intent="evidence_query"
            )

        # Tomonlar haqida
        if any(w in msg_lower for w in ["tomon", "ayblanuvchi", "jabrlanuvchi", "kim"]):
            parties = case.parties
            if not parties:
                return ChatResponse(
                    text="Bu ishda tomonlar ro'yxatga olinmagan.",
                    confidence=0.9, intent="parties_query"
                )
            lines = [f"'{case.title}' ishidagi tomonlar:\n"]
            for p in parties:
                lines.append(f"  • {p.get('name','?')} — {p.get('role','?')}")
            return ChatResponse(
                text="\n".join(lines), confidence=0.95, intent="parties_query"
            )

        # Ish turi bo'yicha tegishli qonunlar
        case_type_laws = {
            "cyber":    "JK 278, 279, 280-moddalar (kiberjinoyatlar)",
            "criminal": "O'zbekiston Jinoyat Kodeksi",
            "civil":    "O'zbekiston Fuqarolik Kodeksi",
            "general":  "Umumiy huquqiy me'yorlar",
        }
        applicable = case_type_laws.get(case.case_type, "Tegishli qonunlar")

        text = (
            f"'{case.title}' ishi ({case.case_type}) haqida:\n\n"
            f"  Holati:  {case.status.value}\n"
            f"  Dalillar: {len(case.evidence)} ta\n"
            f"  Tomonlar: {len(case.parties)} ta\n"
            f"  Tegishli qonun: {applicable}\n\n"
        )
        if not verdict:
            text += "Hukm hali chiqarilmagan. Tahlil qilish uchun '⚡ TAHLIL QILISH' tugmasini bosing."
        else:
            v_label = CASE_VERDICT_LABELS.get(verdict.get("verdict",""), "─")
            text += f"Hukm: {v_label} ({verdict.get('confidence',0):.1%} ishonch)"

        return ChatResponse(text=text, confidence=0.9, intent="case_overview")
