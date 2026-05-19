export const GRID_SIZE = 16;
export const TICK_MS = 140;

export const DIRECTIONS = {
  up: { x: 0, y: -1 },
  down: { x: 0, y: 1 },
  left: { x: -1, y: 0 },
  right: { x: 1, y: 0 },
};

const OPPOSITES = {
  up: "down",
  down: "up",
  left: "right",
  right: "left",
};

export function createInitialState(width = GRID_SIZE, height = GRID_SIZE, rng = Math.random) {
  const snake = [
    { x: 2, y: 0 },
    { x: 1, y: 0 },
    { x: 0, y: 0 },
  ];

  return {
    width,
    height,
    snake,
    direction: "right",
    pendingDirection: "right",
    food: placeFood(snake, width, height, rng),
    score: 0,
    paused: false,
    gameOver: false,
  };
}

export function queueDirection(state, requestedDirection) {
  if (!DIRECTIONS[requestedDirection]) {
    return state;
  }

  if (requestedDirection === OPPOSITES[state.direction]) {
    return state;
  }

  return {
    ...state,
    pendingDirection: requestedDirection,
  };
}

export function togglePause(state) {
  if (state.gameOver) {
    return state;
  }

  return {
    ...state,
    paused: !state.paused,
  };
}

export function advanceState(state, rng = Math.random) {
  if (state.paused || state.gameOver) {
    return state;
  }

  const direction = resolveDirection(state.direction, state.pendingDirection);
  const movement = DIRECTIONS[direction];
  const nextHead = {
    x: state.snake[0].x + movement.x,
    y: state.snake[0].y + movement.y,
  };

  if (isOutOfBounds(nextHead, state.width, state.height)) {
    return {
      ...state,
      direction,
      pendingDirection: direction,
      gameOver: true,
    };
  }

  const ateFood = positionsEqual(nextHead, state.food);
  const bodyToCheck = ateFood ? state.snake : state.snake.slice(0, -1);
  if (bodyToCheck.some((segment) => positionsEqual(segment, nextHead))) {
    return {
      ...state,
      direction,
      pendingDirection: direction,
      gameOver: true,
    };
  }

  const snake = [nextHead, ...state.snake];
  if (!ateFood) {
    snake.pop();
  }

  const food = ateFood ? placeFood(snake, state.width, state.height, rng) : state.food;
  const boardFilled = food === null;

  return {
    ...state,
    snake,
    direction,
    pendingDirection: direction,
    food,
    score: ateFood ? state.score + 1 : state.score,
    gameOver: boardFilled,
  };
}

export function placeFood(snake, width, height, rng = Math.random) {
  const openCells = [];

  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const occupied = snake.some((segment) => segment.x === x && segment.y === y);
      if (!occupied) {
        openCells.push({ x, y });
      }
    }
  }

  if (openCells.length === 0) {
    return null;
  }

  const index = Math.floor(rng() * openCells.length);
  return openCells[index];
}

function resolveDirection(currentDirection, pendingDirection) {
  if (!pendingDirection || pendingDirection === OPPOSITES[currentDirection]) {
    return currentDirection;
  }

  return pendingDirection;
}

function isOutOfBounds(position, width, height) {
  return position.x < 0 || position.y < 0 || position.x >= width || position.y >= height;
}

function positionsEqual(first, second) {
  return Boolean(first) && Boolean(second) && first.x === second.x && first.y === second.y;
}
