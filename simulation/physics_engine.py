"""
AI Judge System — Physics Engine
Voqea joyidagi fizik jarayonlarni simulyatsiya qilish
"""

import math
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class PhysicsObject:
    id:       str
    mass:     float                    # kg
    position: Tuple[float, float, float]
    velocity: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    restitution: float = 0.5           # Qaytarish koeffitsienti

@dataclass
class SimulationResult:
    scenario:       str
    duration_sec:   float
    events:         List[Dict]
    final_positions: Dict[str, Tuple]
    consistent_with_evidence: bool
    notes:          List[str]
    duration_ms:    float

    def to_dict(self) -> dict:
        return {
            "scenario":     self.scenario,
            "events":       len(self.events),
            "consistent":   self.consistent_with_evidence,
            "notes":        self.notes,
        }


class PhysicsEngine:
    """
    Fizik simulyatsiya — qurol balistikasi, jism harakati,
    qon izlari, tashlanish traektoriyasi va h.k.
    """

    G = 9.81   # m/s^2

    def simulate_projectile(
        self,
        v0:     float,         # Boshlang'ich tezlik m/s
        angle:  float,         # Burchak (daraja)
        height: float = 0.0,   # Boshlang'ich balandlik
    ) -> Dict:
        """O'q yoki toshning traektoriyasini hisoblash"""
        angle_rad = math.radians(angle)
        vx = v0 * math.cos(angle_rad)
        vy = v0 * math.sin(angle_rad)

        # Vaqt hisoblash (yerga tushguncha)
        discriminant = vy**2 + 2 * self.G * height
        t_total = (vy + math.sqrt(max(0, discriminant))) / self.G

        # Maksimal balandlik
        t_peak    = vy / self.G
        max_height = height + vy * t_peak - 0.5 * self.G * t_peak**2

        # Masofа
        distance  = vx * t_total

        # Traektoriya nuqtalari
        points = []
        steps  = 20
        for i in range(steps + 1):
            t  = t_total * i / steps
            x  = vx * t
            y  = height + vy * t - 0.5 * self.G * t**2
            if y >= 0:
                points.append({"t": round(t, 3), "x": round(x, 2), "y": round(y, 2)})

        return {
            "initial_velocity": v0,
            "angle":       angle,
            "distance":    round(distance, 2),
            "max_height":  round(max(max_height, 0), 2),
            "flight_time": round(t_total, 3),
            "trajectory":  points,
        }

    def simulate_fall(self, height: float, mass: float = 70.0) -> Dict:
        """Balandlikdan tushish simulyatsiyasi"""
        t_fall    = math.sqrt(2 * height / self.G)
        v_impact  = self.G * t_fall
        ke        = 0.5 * mass * v_impact**2

        return {
            "height":      height,
            "fall_time":   round(t_fall, 3),
            "impact_vel":  round(v_impact, 2),
            "kinetic_energy": round(ke, 1),
            "severity":    "lethal" if v_impact > 12 else ("severe" if v_impact > 7 else "moderate"),
        }

    def simulate_vehicle_collision(
        self,
        v1: float, m1: float,
        v2: float, m2: float,
        collision_type: str = "inelastic",
    ) -> Dict:
        """Transport vositasi to'qnashuvi"""
        # Impuls saqlash qonuni
        if collision_type == "inelastic":
            v_final = (m1 * v1 + m2 * v2) / (m1 + m2)
        else:
            # Elastik to'qnashuv
            v1_f = ((m1 - m2) * v1 + 2 * m2 * v2) / (m1 + m2)
            v2_f = ((m2 - m1) * v2 + 2 * m1 * v1) / (m1 + m2)
            v_final = v1_f

        # Kinetik energiya yo'qotish
        ke_before = 0.5 * m1 * v1**2 + 0.5 * m2 * v2**2
        ke_after  = 0.5 * (m1 + m2) * v_final**2 if collision_type == "inelastic" else 0
        ke_loss   = ke_before - ke_after

        return {
            "v1_initial": v1, "v2_initial": v2,
            "v_final":    round(v_final, 2),
            "ke_loss":    round(ke_loss, 1),
            "damage_estimate": "og'ir" if ke_loss > 50000 else "o'rtacha",
        }

    def bloodstain_pattern(self, drop_height: float, angle: float = 90.0) -> Dict:
        """Qon izlari shaklini aniqlash (forensik)"""
        # Ellips formulasi
        width  = 10.0  # mm (taxminiy)
        length = width / math.sin(math.radians(min(angle, 90)))

        return {
            "drop_height": drop_height,
            "impact_angle": angle,
            "stain_width":  round(width, 1),
            "stain_length": round(length, 1),
            "stain_shape":  "doira" if angle >= 80 else ("ellips" if angle >= 45 else "cho'zinchoq"),
            "origin_distance": round(drop_height * math.tan(math.radians(90 - angle)) / 10, 2),
        }

    def run_scenario(
        self,
        scenario: str,
        params:   Dict,
        evidence: List[Dict] = None,
    ) -> SimulationResult:
        start  = time.time()
        events = []
        notes  = []

        if scenario == "projectile":
            result = self.simulate_projectile(**params)
            events.append({"type": "launch",  "data": result})
            events.append({"type": "landing", "data": {"x": result["distance"]}})
            notes.append(f"O'q {result['distance']}m masofaga uchdi")

        elif scenario == "fall":
            result = self.simulate_fall(**params)
            events.append({"type": "impact", "data": result})
            notes.append(f"To'qnashuv tezligi: {result['impact_vel']} m/s — {result['severity']}")

        elif scenario == "collision":
            result = self.simulate_vehicle_collision(**params)
            events.append({"type": "collision", "data": result})
            notes.append(f"Zarba kuchi: {result['ke_loss']} J — {result['damage_estimate']} zarar")

        else:
            notes.append(f"Noma'lum senariy: {scenario}")

        consistent = len(notes) > 0
        return SimulationResult(
            scenario    = scenario,
            duration_sec = params.get("t_total", 1.0),
            events      = events,
            final_positions = {},
            consistent_with_evidence = consistent,
            notes       = notes,
            duration_ms = (time.time() - start) * 1000,
        )
