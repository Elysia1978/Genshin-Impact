# Genshin-Style Turn-Based Combat Demo

This project simulates a simplified elemental combat system inspired by Genshin Impact and Genius Invokation TCG.

## Structure

- `main.py`: demo entry point.
- `src/combat_unit.py`: abstract parent class for all combat units.
- `src/playable_character.py`: player character class with normal attack, elemental skill, and elemental burst.
- `src/enemy.py`: enemy class with only normal attack.
- `src/team.py`: manages two characters and the active character.
- `src/reaction_system.py`: calculates elemental reactions.
- `src/battle_system.py`: controls turn flow and ensures one action per turn.
- `src/enums.py`: action and element enumerations.

## Rules

- A team contains exactly two playable characters.
- Only one character is active at a time.
- Each turn allows exactly one player action: normal attack, elemental skill, elemental burst, or switch character.
- The enemy acts after the player if it is alive.
- The enemy only has normal attack.
- Normal attack gains more energy than elemental skill.
- Elemental skill and elemental burst apply the character's element to the enemy.
- Dendro and Anemo are not included.

## Run

```bash
python main.py
```
