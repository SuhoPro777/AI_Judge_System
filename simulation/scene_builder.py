"""
AI Judge System — Scene Builder
Voqea joyini virtual muhitda qayta qurish
"""

import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class SceneObject:
    id:        str
    label:     str
    obj_type:  str             # person | vehicle | furniture | weapon | evidence
    position:  Tuple[float, float, float]  # x, y, z (metr)
    rotation:  Tuple[float, float, float]  # yaw, pitch, roll
    dimensions: Tuple[float, float, float] = (1.0, 1.0, 1.0)
    properties: Dict = field(default_factory=dict)


@dataclass
class Scene:
    id:       str          = field(default_factory=lambda: str(uuid.uuid4()))
    case_id:  str          = ""
    name:     str          = "Voqea joyi"
    width:    float        = 10.0    # metr
    height:   float        = 3.0
    depth:    float        = 10.0
    objects:  List[SceneObject] = field(default_factory=list)
    created_at: float      = field(default_factory=time.time)
    metadata: Dict         = field(default_factory=dict)

    def add_object(self, label: str, obj_type: str, position: tuple, **kwargs) -> SceneObject:
        obj = SceneObject(
            id       = str(uuid.uuid4()),
            label    = label,
            obj_type = obj_type,
            position = position,
            rotation = kwargs.get("rotation", (0, 0, 0)),
            dimensions = kwargs.get("dimensions", (1, 1, 1)),
            properties = kwargs.get("properties", {}),
        )
        self.objects.append(obj)
        return obj

    def to_dict(self) -> dict:
        return {
            "id":      self.id,
            "name":    self.name,
            "size":    f"{self.width}x{self.depth}x{self.height}m",
            "objects": [{"id": o.id, "label": o.label, "type": o.obj_type,
                         "pos": o.position} for o in self.objects],
        }


class SceneBuilder:
    """
    Voqea joyini dalillar asosida virtual muhitda qayta qurish.
    3D koordinatalar tizimida.
    """

    def __init__(self):
        self._scenes: Dict[str, Scene] = {}

    def create_scene(self, case_id: str, name: str = "Voqea joyi",
                     width: float = 10, depth: float = 10) -> Scene:
        scene = Scene(case_id=case_id, name=name, width=width, depth=depth)
        self._scenes[scene.id] = scene
        return scene

    def build_from_description(self, description: str, case_id: str) -> Scene:
        """
        Matn tavsifi asosida avtomatik sahna qurish.
        NLP bilan ob'ektlar va ularning joylashuvini aniqlash.
        """
        scene = self.create_scene(case_id, "Avtomatik qurilgan sahna")

        # Demo: oddiy aniqlash
        if "eshik" in description.lower() or "door" in description.lower():
            scene.add_object("Eshik", "furniture", (0, 0, 1.5))
        if "stol" in description.lower() or "table" in description.lower():
            scene.add_object("Stol", "furniture", (3, 0, 2))
        if "shaxs" in description.lower() or "person" in description.lower():
            scene.add_object("Shaxs", "person", (5, 0, 5))

        return scene

    def get_scene(self, scene_id: str) -> Optional[Scene]:
        return self._scenes.get(scene_id)

    def export_json(self, scene_id: str) -> dict:
        scene = self._scenes.get(scene_id)
        return scene.to_dict() if scene else {}
