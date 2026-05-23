"""
AI Judge System — Ontology Manager
Huquqiy tushunchalar ierarxiyasi
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set


@dataclass
class OntologyClass:
    id:       str
    name:     str
    parent:   Optional[str]   = None
    children: List[str]       = field(default_factory=list)
    properties: List[str]     = field(default_factory=list)
    description: str          = ""


class OntologyManager:
    """Huquqiy ontologiya: tushunchalar va ularning munosabatlari"""

    def __init__(self):
        self._classes: Dict[str, OntologyClass] = {}
        self._load_legal_ontology()

    def _load_legal_ontology(self):
        """Asosiy huquqiy ontologiyani yuklash"""
        classes = [
            OntologyClass("event",       "Voqea",           None,         ["criminal_act", "civil_act"]),
            OntologyClass("criminal_act","Jinoyat harakati", "event",      ["violent", "non_violent"]),
            OntologyClass("violent",     "Zo'ravonlik",     "criminal_act",[]),
            OntologyClass("non_violent", "Zo'ravonliksiz",  "criminal_act",[]),
            OntologyClass("civil_act",   "Fuqarolik harakati","event",     []),
            OntologyClass("person",      "Shaxs",           None,         ["suspect", "victim", "witness"]),
            OntologyClass("suspect",     "Shubhalanuvchi",  "person",      []),
            OntologyClass("victim",      "Jabrlanuvchi",    "person",      []),
            OntologyClass("witness",     "Guvoh",           "person",      []),
            OntologyClass("evidence",    "Dalil",           None,         ["physical", "digital", "testimony"]),
            OntologyClass("physical",    "Moddiy dalil",    "evidence",    []),
            OntologyClass("digital",     "Raqamli dalil",   "evidence",    []),
            OntologyClass("testimony",   "Ko'rsatma",       "evidence",    []),
        ]
        for cls in classes:
            self._classes[cls.id] = cls

    def get_class(self, class_id: str) -> Optional[OntologyClass]:
        return self._classes.get(class_id)

    def is_subclass(self, child: str, parent: str) -> bool:
        """child, parent ning quyi sinfi ekanligini tekshirish"""
        cls = self._classes.get(child)
        while cls:
            if cls.id == parent:
                return True
            cls = self._classes.get(cls.parent) if cls.parent else None
        return False

    def get_hierarchy(self, class_id: str) -> List[str]:
        """Sinfdan ildizgacha yo'l"""
        path = []
        cls  = self._classes.get(class_id)
        while cls:
            path.append(cls.id)
            cls = self._classes.get(cls.parent) if cls.parent else None
        return path

    def all_subclasses(self, class_id: str) -> Set[str]:
        """Barcha quyi sinflarni rekursiv olish"""
        result: Set[str] = set()
        cls = self._classes.get(class_id)
        if not cls:
            return result
        for child_id in cls.children:
            result.add(child_id)
            result.update(self.all_subclasses(child_id))
        return result
