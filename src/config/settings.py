"""Game configuration constants."""

import sys
from src.types.game import Position, Size

# Window dimensions
WINDOW_WIDTH: int = 800
WINDOW_HEIGHT: int = 600

# Paddle configuration
PADDLE_WIDTH: float = 15.0
PADDLE_HEIGHT: float = 100.0
PADDLE_SPEED: float = 8.0
PADDLE_MARGIN: float = 20.0  # Distance from wall

# Ball configuration
BALL_RADIUS: float = 10.0
BALL_SPEED_INITIAL: float = 6.0
BALL_SPEED_INCREMENT: float = 0.5
MAX_BALL_SPEED: float = 15.0

# Game settings
WINNING_SCORE: int = 5

# Initial positions
PLAYER1_X: float = PADDLE_MARGIN
PLAYER2_X: float = WINDOW_WIDTH - PADDLE_MARGIN - PADDLE_WIDTH
BALL_START_POSITION: Position = Position(
    x=WINDOW_WIDTH / 2,
    y=WINDOW_HEIGHT / 2
)


def get_window_size() -> Size:
    """Return window dimensions."""
    return Size(width=WINDOW_WIDTH, height=WINDOW_HEIGHT)
