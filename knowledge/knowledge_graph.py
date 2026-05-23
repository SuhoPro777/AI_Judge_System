"""
AI Judge System — Knowledge Graph
Bilimlar o'rtasidagi munosabatlarni saqlash va qidirish
"""

import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple


@dataclass
class KGNode:
    """Graf tugun (hodisa, shaxs, joy, qonun, tushuncha)"""
    id:         str
    label:      str
    node_type:  str              # person | location | law | event | concept | evidence
    properties: Dict             = field(default_factory=dict)
    created_at: float            = field(default_factory=time.time)
    confidence: float            = 1.0


@dataclass
class KGEdge:
    """Graf qirra (munosabat)"""
    id:         str
    source_id:  str
    target_id:  str
    relation:   str              # committed | located_at | linked_to | applies_to | ...
    weight:     float            = 1.0
    properties: Dict             = field(default_factory=dict)
    created_at: float            = field(default_factory=time.time)


class KnowledgeGraph:
    """
    Ish bo'yicha bilimlar grafigi.
    Shaxslar, voqealar, qonunlar va dalillar o'rtasidagi bog'liqliklarni saqlaydi.
    """

    def __init__(self):
        self._nodes: Dict[str, KGNode] = {}
        self._edges: Dict[str, KGEdge] = {}
        self._adjacency: Dict[str, Set[str]] = {}    # node_id → edge_ids

    # ─── Tugun boshqaruvi ─────────────────────────────────────────────────────

    def add_node(
        self,
        label:      str,
        node_type:  str,
        properties: dict    = None,
        confidence: float   = 1.0,
        node_id:    str     = None,
    ) -> KGNode:
        node = KGNode(
            id         = node_id or str(uuid.uuid4()),
            label      = label,
            node_type  = node_type,
            properties = properties or {},
            confidence = confidence,
        )
        self._nodes[node.id] = node
        return node

    def get_node(self, node_id: str) -> Optional[KGNode]:
        return self._nodes.get(node_id)

    def find_nodes(self, node_type: str = None, label: str = None) -> List[KGNode]:
        result = list(self._nodes.values())
        if node_type:
            result = [n for n in result if n.node_type == node_type]
        if label:
            result = [n for n in result if label.lower() in n.label.lower()]
        return result

    # ─── Qirra boshqaruvi ─────────────────────────────────────────────────────

    def add_edge(
        self,
        source_id:  str,
        target_id:  str,
        relation:   str,
        weight:     float = 1.0,
        properties: dict  = None,
    ) -> Optional[KGEdge]:
        if source_id not in self._nodes or target_id not in self._nodes:
            return None

        edge = KGEdge(
            id         = str(uuid.uuid4()),
            source_id  = source_id,
            target_id  = target_id,
            relation   = relation,
            weight     = weight,
            properties = properties or {},
        )
        self._edges[edge.id] = edge
        self._adjacency.setdefault(source_id, set()).add(edge.id)
        self._adjacency.setdefault(target_id, set()).add(edge.id)
        return edge

    def get_neighbors(self, node_id: str, relation: str = None) -> List[Tuple[KGNode, KGEdge]]:
        """Tugunning qo'shnilarini olish"""
        result    = []
        edge_ids  = self._adjacency.get(node_id, set())
        for eid in edge_ids:
            edge = self._edges.get(eid)
            if not edge:
                continue
            if relation and edge.relation != relation:
                continue
            # Ikki yo'nalish
            neighbor_id = edge.target_id if edge.source_id == node_id else edge.source_id
            neighbor    = self._nodes.get(neighbor_id)
            if neighbor:
                result.append((neighbor, edge))
        return result

    def shortest_path(self, start_id: str, end_id: str) -> List[str]:
        """BFS bilan eng qisqa yo'l"""
        if start_id not in self._nodes or end_id not in self._nodes:
            return []
        visited = {start_id}
        queue   = [[start_id]]
        while queue:
            path = queue.pop(0)
            node = path[-1]
            if node == end_id:
                return path
            for neighbor, _ in self.get_neighbors(node):
                if neighbor.id not in visited:
                    visited.add(neighbor.id)
                    queue.append(path + [neighbor.id])
        return []

    # ─── Qidirish va tahlil ────────────────────────────────────────────────────

    def find_connected_evidence(self, person_id: str) -> List[KGNode]:
        """Shaxs bilan bog'liq barcha dalillarni topish"""
        result = []
        for neighbor, edge in self.get_neighbors(person_id):
            if neighbor.node_type == "evidence":
                result.append(neighbor)
        return result

    def stats(self) -> dict:
        types: Dict[str, int] = {}
        for node in self._nodes.values():
            types[node.node_type] = types.get(node.node_type, 0) + 1
        return {
            "total_nodes": len(self._nodes),
            "total_edges": len(self._edges),
            "node_types":  types,
        }

    def to_dict(self) -> dict:
        return {
            "nodes": [{"id": n.id, "label": n.label, "type": n.node_type}
                      for n in self._nodes.values()],
            "edges": [{"source": e.source_id, "target": e.target_id, "relation": e.relation}
                      for e in self._edges.values()],
        }
