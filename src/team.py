from __future__ import annotations

from .playable_character import PlayableCharacter


class Team:
    def __init__(self, characters: list[PlayableCharacter]) -> None:
        if len(characters) != 2:
            raise ValueError("A team must contain exactly two characters")
        self.characters = characters
        self.active_index = 0

    def get_active_character(self) -> PlayableCharacter:
        active = self.characters[self.active_index]
        if active.is_alive():
            return active

        for index, character in enumerate(self.characters):
            if character.is_alive():
                self.active_index = index
                return character
        return active

    def get_standby_character(self) -> PlayableCharacter:
        return self.characters[1 - self.active_index]

    def switch_character(self, index: int) -> list[str]:
        if index < 0 or index >= len(self.characters):
            return [f"Invalid switch target index: {index}."]
        if index == self.active_index:
            return [f"{self.characters[index].name} is already active."]
        if not self.characters[index].is_alive():
            return [f"{self.characters[index].name} cannot switch in because HP is 0."]

        old = self.get_active_character()
        self.active_index = index
        new = self.get_active_character()
        return [f"Switched active character from {old.name} to {new.name}."]

    def is_alive(self) -> bool:
        return any(character.is_alive() for character in self.characters)

    def end_turn(self) -> None:
        for character in self.characters:
            character.end_turn()

    def status_lines(self) -> list[str]:
        lines: list[str] = []
        for index, character in enumerate(self.characters):
            marker = "Active" if index == self.active_index else "Standby"
            lines.append(f"[{marker}] {character.status_line()}")
        return lines
