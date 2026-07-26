from __future__ import annotations

from .combat_unit import CombatUnit
from .enums import Element


class Enemy(CombatUnit):
    def __init__(
        self,
        name: str,
        max_hp: int,
        base_attack: int,
        element: Element,
        defense: int = 0,
    ) -> None:
        super().__init__(name, max_hp, base_attack, element, defense)
        self.frozen = False

    def set_frozen(self, status: bool) -> None:
        self.frozen = status

    def normal_attack(self, target: CombatUnit) -> list[str]:
        if self.frozen:
            self.frozen = False
            return [f"{self.name} is frozen and skips this action."]

        damage = target.take_damage(self.base_attack)
        return [
            f"{self.name} used normal attack.",
            f"{target.name} took {damage} damage.",
        ]

    def status_line(self) -> str:
        frozen = "Frozen" if self.frozen else "Not frozen"
        return f"{super().status_line()}, {frozen}"
