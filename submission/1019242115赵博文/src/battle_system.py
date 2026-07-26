from __future__ import annotations

from .enemy import Enemy
from .enums import ActionType
from .reaction_system import ReactionSystem
from .team import Team


class BattleSystem:
    def __init__(
        self,
        player_team: Team,
        enemy: Enemy,
        reaction_system: ReactionSystem,
    ) -> None:
        self.player_team = player_team
        self.enemy = enemy
        self.reaction_system = reaction_system
        self.turn_count = 1

    def choose_active_character(self, index: int) -> list[str]:
        return self.player_team.switch_character(index)

    def execute_player_action(
        self,
        action_type: ActionType,
        switch_index: int | None = None,
    ) -> list[str]:
        if self.is_battle_over():
            return ["Battle is already over."]

        active = self.player_team.get_active_character()
        if not active.is_alive():
            return [f"{active.name} cannot act because HP is 0."]

        if action_type == ActionType.NORMAL_ATTACK:
            return active.normal_attack(self.enemy)
        if action_type == ActionType.ELEMENT_SKILL:
            return active.element_skill(self.enemy, self.reaction_system)
        if action_type == ActionType.ELEMENT_BURST:
            return active.element_burst(self.enemy, self.reaction_system)
        if action_type == ActionType.SWITCH_CHARACTER:
            if switch_index is None:
                switch_index = 1 - self.player_team.active_index
            return self.player_team.switch_character(switch_index)

        return [f"Unknown action: {action_type}."]

    def execute_enemy_action(self) -> list[str]:
        if self.is_battle_over() or not self.enemy.is_alive():
            return []
        active = self.player_team.get_active_character()
        return self.enemy.normal_attack(active)

    def run_turn(
        self,
        action_type: ActionType,
        switch_index: int | None = None,
    ) -> list[str]:
        logs = [f"===== Turn {self.turn_count} ====="]
        logs.extend(self.execute_player_action(action_type, switch_index))

        if self.enemy.is_alive():
            logs.extend(self.execute_enemy_action())

        self.player_team.end_turn()
        self.enemy.end_turn()
        logs.extend(self.status_lines())
        self.turn_count += 1
        return logs

    def is_battle_over(self) -> bool:
        return not self.enemy.is_alive() or not self.player_team.is_alive()

    def winner(self) -> str | None:
        if self.enemy.is_alive() and self.player_team.is_alive():
            return None
        if self.enemy.is_alive():
            return self.enemy.name
        return "Player Team"

    def status_lines(self) -> list[str]:
        return [
            "--- Status ---",
            *self.player_team.status_lines(),
            f"[Enemy] {self.enemy.status_line()}",
        ]
