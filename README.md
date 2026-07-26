# Genshin-Style Turn-Based Elemental Combat

This project is a Python object-oriented combat simulation inspired by Genshin Impact and Genius Invokation TCG.

## Run

```bash
python main.py
```

## Project Structure

- `main.py`: demo entry point.
- `src/`: Python class implementations.
- `doc/`: assignment documents and UML PDF.
- `submission/`: packaged submission artifacts.

## Core Classes

- `CombatUnit`: abstract base class for combat units.
- `PlayableCharacter`: player character with normal attack, elemental skill, elemental burst, and energy.
- `Enemy`: enemy unit with high HP and normal attack.
- `Team`: manages two playable characters and the active character.
- `ReactionSystem`: calculates elemental reactions for Pyro, Hydro, Electro, Cryo, and Geo.
- `BattleSystem`: controls turn flow and enforces one player action per turn.

## Rules

- A team contains exactly two playable characters.
- One character is active and the other is on standby.
- Each turn allows one player action: normal attack, elemental skill, elemental burst, or switch character.
- The enemy acts after the player if it is alive.
- Normal attack gains more energy than elemental skill.
- Elemental skill and elemental burst apply the character's element and may trigger reactions.
- Dendro and Anemo are intentionally excluded.
