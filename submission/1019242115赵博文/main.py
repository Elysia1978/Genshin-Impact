from src import (
    ActionType,
    BattleSystem,
    Element,
    Enemy,
    PlayableCharacter,
    ReactionSystem,
    Team,
)


def print_logs(logs: list[str]) -> None:
    for line in logs:
        print(line)
    print()


def build_demo_battle() -> BattleSystem:
    barbara = PlayableCharacter(
        name="Barbara",
        max_hp=90,
        base_attack=18,
        element=Element.HYDRO,
        max_energy=3,
        defense=5,
    )
    diluc = PlayableCharacter(
        name="Diluc",
        max_hp=100,
        base_attack=26,
        element=Element.PYRO,
        max_energy=3,
        defense=8,
    )
    enemy = Enemy(
        name="Ruin Guard",
        max_hp=260,
        base_attack=22,
        element=Element.GEO,
        defense=10,
    )

    return BattleSystem(
        player_team=Team([barbara, diluc]),
        enemy=enemy,
        reaction_system=ReactionSystem(),
    )


def main() -> None:
    battle = build_demo_battle()
    action_script = [
        (ActionType.ELEMENT_SKILL, None),
        (ActionType.SWITCH_CHARACTER, 1),
        (ActionType.ELEMENT_SKILL, None),
        (ActionType.NORMAL_ATTACK, None),
        (ActionType.ELEMENT_BURST, None),
        (ActionType.SWITCH_CHARACTER, 0),
        (ActionType.ELEMENT_SKILL, None),
        (ActionType.NORMAL_ATTACK, None),
        (ActionType.ELEMENT_BURST, None),
    ]

    print("Genshin-style turn-based elemental combat demo")
    print()
    for action_type, switch_index in action_script:
        if battle.is_battle_over():
            break
        print_logs(battle.run_turn(action_type, switch_index))

    winner = battle.winner()
    if winner:
        print(f"Battle finished. Winner: {winner}.")
    else:
        print("Battle demo ended before either side was defeated.")


if __name__ == "__main__":
    main()
