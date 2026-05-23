"""AI Judge System — Law Tests"""
import asyncio, sys
sys.path.insert(0, '/home/claude/AI_Judge_System')

def run(c): return asyncio.get_event_loop().run_until_complete(c)

def test_law_database():
    from law.law_database import LawDatabase
    db = LawDatabase()
    results = db.search("o'g'irlik")
    assert len(results) > 0
    stats = db.stats()
    assert stats["total"] > 0
    print("✓ LawDatabase test o'tdi")

def test_legal_reasoning():
    from law.legal_reasoning import LegalReasoning, LegalOutcome
    lr = LegalReasoning()
    result = run(lr.analyze(
        case_description="Shaxs do'kondan mal o'g'irlagan",
        case_type="criminal",
        evidence_summary=["Kamera yozuvi bor", "Guvoh ko'rgan"],
    ))
    assert result.outcome in LegalOutcome
    assert result.confidence > 0
    print("✓ LegalReasoning test o'tdi")

def test_fact_database():
    from knowledge.fact_database import FactDatabase
    db = FactDatabase()
    results = db.search("aybsizlik")
    assert len(results) > 0
    print("✓ FactDatabase test o'tdi")

def test_knowledge_graph():
    from knowledge.knowledge_graph import KnowledgeGraph
    kg = KnowledgeGraph()
    p = kg.add_node("Ahmadov Kamoliddin", "person", {"age": 30})
    e = kg.add_node("Server log", "evidence", {"type": "digital"})
    kg.add_edge(p.id, e.id, "linked_to", weight=0.9)
    neighbors = kg.get_neighbors(p.id)
    assert len(neighbors) == 1
    stats = kg.stats()
    assert stats["total_nodes"] == 2
    print("✓ KnowledgeGraph test o'tdi")

if __name__ == "__main__":
    print("\n=== Law Tests ===\n")
    for t in [test_law_database, test_legal_reasoning, test_fact_database, test_knowledge_graph]:
        try: t()
        except Exception as e: print(f"✗ {t.__name__}: {e}")
