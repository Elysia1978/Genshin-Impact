from __future__ import annotations

from abc import ABC, abstractmethod

from .enums import Element


class CombatUnit(ABC):
    """Base class for every unit that can take part in combat."""

    def __init__(
        self,
        name: str,
        max_hp: int,
        base_attack: int,
        element: Element,
        defense: int = 0,
    ) -> None:
        if max_hp <= 0:
            raise ValueError("max_hp must be positive")
        if base_attack <= 0:
            raise ValueError("base_attack must be positive")

        self.name = name
        self.max_hp = max_hp
        self.hp = max_hp
        self.base_attack = base_attack
        self.element = element
        self.element_aura: Element | None = None
        self.defense = max(0, defense)
        self.shield = 0
        self.defense_down_turns = 0

    @abstractmethod
    def normal_attack(self, target: "CombatUnit") -> list[str]:
        """Perform a normal attack against the target."""

    def is_alive(self) -> bool:
        return self.hp > 0

    def apply_element(self, element: Element | None) -> None:
        self.element_aura = element

    def add_shield(self, amount: int) -> None:
        self.shield += max(0, amount)

    def apply_defense_down(self, turns: int) -> None:
        self.defense_down_turns = max(self.defense_down_turns, turns)

    def effective_defense(self) -> int:
        if self.defense_down_turns > 0:
            return max(0, self.defense // 2)
        return self.defense

    def take_damage(self, amount: int, ignore_defense: bool = False) -> int:
        if amount <= 0 or not self.is_alive():
            return 0

        final_damage = int(amount)
        if not ignore_defense:
            defense = self.effective_defense()
            final_damage = max(1, int(final_damage * 100 / (100 + defense)))

        absorbed = min(self.shield, final_damage)
        self.shield -= absorbed
        final_damage -= absorbed

        self.hp = max(0, self.hp - final_damage)
        return final_damage

    def end_turn(self) -> None:
        if self.defense_down_turns > 0:
            self.defense_down_turns -= 1

    def status_line(self) -> str:
        aura = self.element_aura.value if self.element_aura else "None"
        return (
            f"{self.name}: HP {self.hp}/{self.max_hp}, "
            f"Aura {aura}, Shield {self.shield}"
        )
