from __future__ import annotations

from .combat_unit import CombatUnit
from .enums import Element
from .reaction_system import ReactionSystem


class PlayableCharacter(CombatUnit):
    def __init__(
        self,
        name: str,
        max_hp: int,
        base_attack: int,
        element: Element,
        max_energy: int,
        defense: int = 0,
    ) -> None:
        super().__init__(name, max_hp, base_attack, element, defense)
        if max_energy <= 0:
            raise ValueError("max_energy must be positive")
        self.max_energy = max_energy
        self.energy = 0

    def gain_energy(self, amount: int) -> None:
        self.energy = min(self.max_energy, self.energy + max(0, amount))

    def can_use_burst(self) -> bool:
        return self.energy >= self.max_energy

    def normal_attack(self, target: CombatUnit) -> list[str]:
        damage = target.take_damage(self.base_attack)
        self.gain_energy(2)
        return [
            f"{self.name} used normal attack.",
            f"{target.name} took {damage} damage.",
            f"{self.name} gained 2 energy ({self.energy}/{self.max_energy}).",
        ]

    def element_skill(
        self,
        target: CombatUnit,
        reaction_system: ReactionSystem,
    ) -> list[str]:
        base_damage = int(self.base_attack * 1.5)
        result = reaction_system.trigger_reaction(
            incoming_element=self.element,
            target=target,
            base_damage=base_damage,
            source=self,
        )
        damage = target.take_damage(result.damage)
        self.gain_energy(1)
        return [
            f"{self.name} used elemental skill ({self.element.value}).",
            result.message,
            f"{target.name} took {damage} damage.",
            f"{self.name} gained 1 energy ({self.energy}/{self.max_energy}).",
        ]

    def element_burst(
        self,
        target: CombatUnit,
        reaction_system: ReactionSystem,
    ) -> list[str]:
        if not self.can_use_burst():
            return [
                f"{self.name} tried to use elemental burst, but energy is not full "
                f"({self.energy}/{self.max_energy})."
            ]

        base_damage = self.base_attack * 3
        result = reaction_system.trigger_reaction(
            incoming_element=self.element,
            target=target,
            base_damage=base_damage,
            source=self,
        )
        damage = target.take_damage(result.damage)
        self.energy = 0
        return [
            f"{self.name} used elemental burst ({self.element.value}).",
            result.message,
            f"{target.name} took {damage} damage.",
            f"{self.name}'s energy was reset to 0.",
        ]

    def status_line(self) -> str:
        return f"{super().status_line()}, Energy {self.energy}/{self.max_energy}"
