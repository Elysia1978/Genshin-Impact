import {
  GRID_SIZE,
  TICK_MS,
  advanceState,
  createInitialState,
  queueDirection,
  togglePause,
} from "./snake-logic.js";

const board = document.querySelector("#board");
const scoreElement = document.querySelector("#score");
const statusElement = document.querySelector("#status");
const pauseButton = document.querySelector("#pause-button");
const restartButton = document.querySelector("#restart-button");
const directionButtons = [...document.querySelectorAll("[data-direction]")];

let state = createInitialState();
const cells = buildBoard();

function buildBoard() {
  const nextCells = [];

  for (let index = 0; index < GRID_SIZE * GRID_SIZE; index += 1) {
    const cell = document.createElement("div");
    cell.className = "cell";
    cell.setAttribute("role", "gridcell");
    board.appendChild(cell);
    nextCells.push(cell);
  }

  return nextCells;
}

function render() {
  for (const cell of cells) {
    cell.className = "cell";
  }

  for (const [index, segment] of state.snake.entries()) {
    const cell = cells[segment.y * state.width + segment.x];
    if (!cell) {
      continue;
    }

    cell.classList.add("snake");
    if (index === 0) {
      cell.classList.add("head");
    }
  }

  if (state.food) {
    const foodCell = cells[state.food.y * state.width + state.food.x];
    foodCell?.classList.add("food");
  }

  scoreElement.textContent = String(state.score);
  statusElement.textContent = getStatusText();
  pauseButton.textContent = state.paused ? "Resume" : "Pause";
}

function getStatusText() {
  if (state.gameOver && state.food === null) {
    return "Complete";
  }

  if (state.gameOver) {
    return "Game Over";
  }

  if (state.paused) {
    return "Paused";
  }

  return "Running";
}

function step() {
  state = advanceState(state);
  render();
}

function setDirection(direction) {
  state = queueDirection(state, direction);
}

function restart() {
  state = createInitialState();
  render();
}

window.addEventListener("keydown", (event) => {
  const key = event.key.toLowerCase();

  if (key === "arrowup" || key === "w") {
    event.preventDefault();
    setDirection("up");
  } else if (key === "arrowdown" || key === "s") {
    event.preventDefault();
    setDirection("down");
  } else if (key === "arrowleft" || key === "a") {
    event.preventDefault();
    setDirection("left");
  } else if (key === "arrowright" || key === "d") {
    event.preventDefault();
    setDirection("right");
  } else if (key === " ") {
    event.preventDefault();
    state = togglePause(state);
    render();
  } else if (key === "enter" && state.gameOver) {
    event.preventDefault();
    restart();
  }
});

pauseButton.addEventListener("click", () => {
  state = togglePause(state);
  render();
});

restartButton.addEventListener("click", restart);

for (const button of directionButtons) {
  button.addEventListener("click", () => {
    setDirection(button.dataset.direction);
  });
}

render();
window.setInterval(step, TICK_MS);
