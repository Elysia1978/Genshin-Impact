# Snake

Minimal classic Snake built as a static browser app with no external dependencies.

## Run

From the repo root:

```powershell
python -m http.server 8000
```

Then open `http://localhost:8000`.

## Manual Verification

- Confirm arrow keys and `WASD` move the snake one grid step per tick.
- Confirm the snake grows and the score increments after eating food.
- Confirm hitting the wall or the snake body ends the game.
- Confirm `Pause` or space toggles the game loop without resetting state.
- Confirm `Restart` or Enter after game over starts a fresh run.
