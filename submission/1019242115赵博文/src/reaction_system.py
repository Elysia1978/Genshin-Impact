from __future__ import annotations

from dataclasses import dataclass

from .enums import Element


@dataclass
class ReactionResult:
    name: str
    damage: int
    message: str


class ReactionSystem:
    """Handles simplified elemental reactions without Dendro or Anemo."""

    CRYSTALLIZE_ELEMENTS = {
        Element.PYRO,
        Element.HYDRO,
        Element.ELECTRO,
        Element.CRYO,
    }

    def trigger_reaction(
        self,
        incoming_element: Element,
        target,
        base_damage: int,
        source=None,
    ) -> ReactionResult:
        target_aura = target.element_aura
        if target_aura is None or target_aura == incoming_element:
            target.apply_element(incoming_element)
            return ReactionResult(
                name="No Reaction",
                damage=base_damage,
                message=f"{target.name} is now affected by {incoming_element.value}.",
            )

        name, damage = self.calculate_damage(
            incoming_element=incoming_element,
            target_aura=target_aura,
            base_damage=base_damage,
        )
        self.apply_reaction_effect(name, target, source, base_damage)
        target.apply_element(self.calculate_new_aura(name, incoming_element))

        if name == "No Reaction":
            message = f"No elemental reaction occurred."
        else:
            message = f"Elemental reaction triggered: {name}."
        return ReactionResult(name=name, damage=damage, message=message)

    def calculate_damage(
        self,
        incoming_element: Element,
        target_aura: Element,
        base_damage: int,
    ) -> tuple[str, int]:
        pair = (incoming_element, target_aura)

        if pair == (Element.PYRO, Element.HYDRO):
            return "Vaporize", int(base_damage * 1.5)
        if pair == (Element.HYDRO, Element.PYRO):
            return "Vaporize", int(base_damage * 2.0)
        if pair == (Element.PYRO, Element.CRYO):
            return "Melt", int(base_damage * 2.0)
        if pair == (Element.CRYO, Element.PYRO):
            return "Melt", int(base_damage * 1.5)

        if {incoming_element, target_aura} == {Element.PYRO, Element.ELECTRO}:
            return "Overloaded", base_damage + 20
        if {incoming_element, target_aura} == {Element.HYDRO, Element.ELECTRO}:
            return "Electro-Charged", base_damage + 15
        if {incoming_element, target_aura} == {Element.HYDRO, Element.CRYO}:
            return "Frozen", base_damage
        if {incoming_element, target_aura} == {Element.CRYO, Element.ELECTRO}:
            return "Superconduct", base_damage + 10
        if self.is_crystallize(incoming_element, target_aura):
            return "Crystallize", base_damage

        return "No Reaction", base_damage

    def calculate_new_aura(
        self,
        reaction_name: str,
        incoming_element: Element,
    ) -> Element | None:
        if reaction_name == "No Reaction":
            return incoming_element
        if reaction_name == "Frozen":
            return Element.CRYO
        return None

    def apply_reaction_effect(
        self,
        reaction_name: str,
        target,
        source,
        base_damage: int,
    ) -> None:
        if reaction_name == "Frozen" and hasattr(target, "set_frozen"):
            target.set_frozen(True)
        elif reaction_name == "Superconduct":
            target.apply_defense_down(turns=2)
        elif reaction_name == "Crystallize" and source is not None:
            source.add_shield(max(10, base_damage // 2))

    def is_crystallize(
        self,
        incoming_element: Element,
        target_aura: Element,
    ) -> bool:
        return (
            incoming_element == Element.GEO
            and target_aura in self.CRYSTALLIZE_ELEMENTS
        ) or (
            target_aura == Element.GEO
            and incoming_element in self.CRYSTALLIZE_ELEMENTS
        )
