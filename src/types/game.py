"""Pure type definitions for the Pong game."""

from dataclasses import dataclass
from enum import Enum


class Direction(Enum):
    """Direction of ball movement."""
    LEFT = -1
    RIGHT = 1


class Input(Enum):
    """Player input states."""
    UP = "UP"
    DOWN = "DOWN"
    NONE = "NONE"


@dataclass(frozen=True)
class Position:
    """A position in 2D space."""
    x: float
    y: float


@dataclass(frozen=True)
class Size:
    """Dimensions of a game object."""
    width: float
    height: float


@dataclass(frozen=True)
class Velocity:
    """Velocity vector with direction and speed."""
    dx: float
    dy: float


@dataclass(frozen=True)
class Paddle:
    """Paddle representation with position and dimensions."""
    x: float
    y: float
    width: float
    height: float
    score: int = 0


@dataclass(frozen=True)
class Ball:
    """Ball representation with position, velocity, and size."""
    position: Position
    velocity: Velocity
    radius: float


@dataclass(frozen=True)
class GameState:
    """Complete game state including paddles and ball."""
    player1: Paddle
    player2: Paddle
    ball: Ball
    max_score: int = 5


@dataclass(frozen=True)
class InputState:
    """Current input state for both players."""
    player1: Input
    player2: Input
