"""UI layer: CLI game interface and rendering."""

import os
import sys
import termios
import tty
from src.config.settings import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    PADDLE_WIDTH,
    PADDLE_HEIGHT,
    BALL_RADIUS,
)
from src.types.game import GameState, Input


def clear_screen():
    """Clear the terminal screen."""
    os.system("clear" if os.name == "posix" else "cls")


def draw_game(state: GameState) -> str:
    """Draw the current game state as ASCII art."""
    # Create empty grid
    grid = [[" " for _ in range(WINDOW_WIDTH)] for _ in range(WINDOW_HEIGHT)]
    
    # Draw paddles
    for y in range(int(state.player1.y), int(state.player1.y + PADDLE_HEIGHT)):
        for x in range(int(state.player1.x), int(state.player1.x + PADDLE_WIDTH)):
            if 0 <= y < WINDOW_HEIGHT and 0 <= x < WINDOW_WIDTH:
                grid[y][x] = "|"
    
    for y in range(int(state.player2.y), int(state.player2.y + PADDLE_HEIGHT)):
        for x in range(int(state.player2.x), int(state.player2.x + PADDLE_WIDTH)):
            if 0 <= y < WINDOW_HEIGHT and 0 <= x < WINDOW_WIDTH:
                grid[y][x] = "|"
    
    # Draw ball
    ball_x = int(state.ball.position.x)
    ball_y = int(state.ball.position.y)
    if 0 <= ball_y < WINDOW_HEIGHT and 0 <= ball_x < WINDOW_WIDTH:
        grid[ball_y][ball_x] = "o"
    
    # Build output string
    output = []
    output.append("=" * (WINDOW_WIDTH + 2))
    output.append(f" Player 1: {state.player1.score} | Player 2: {state.player2.score} ".center(WINDOW_WIDTH + 2, "="))
    
    for row in grid:
        output.append("|" + "".join(row) + "|")
    
    output.append("=" * (WINDOW_WIDTH + 2))
    output.append("Controls: P1: W/S, P2: Up/Down, Q: Quit")
    
    return "\n".join(output)


def draw_game_buffer(state: GameState) -> list:
    """Draw game state to a list for efficient rendering."""
    # Create empty grid
    grid = [[" " for _ in range(WINDOW_WIDTH)] for _ in range(WINDOW_HEIGHT)]
    
    # Draw paddles
    for y in range(int(state.player1.y), int(state.player1.y + PADDLE_HEIGHT)):
        for x in range(int(state.player1.x), int(state.player1.x + PADDLE_WIDTH)):
            if 0 <= y < WINDOW_HEIGHT and 0 <= x < WINDOW_WIDTH:
                grid[y][x] = "|"
    
    for y in range(int(state.player2.y), int(state.player2.y + PADDLE_HEIGHT)):
        for x in range(int(state.player2.x), int(state.player2.x + PADDLE_WIDTH)):
            if 0 <= y < WINDOW_HEIGHT and 0 <= x < WINDOW_WIDTH:
                grid[y][x] = "|"
    
    # Draw ball
    ball_x = int(state.ball.position.x)
    ball_y = int(state.ball.position.y)
    if 0 <= ball_y < WINDOW_HEIGHT and 0 <= ball_x < WINDOW_WIDTH:
        grid[ball_y][ball_x] = "o"
    
    return grid


class GameUI:
    """CLI game user interface."""
    
    def __init__(self):
        """Initialize the UI."""
        self.fd = sys.stdin.fileno()
        self.old_settings = termios.tcgetattr(self.fd)
        self.last_inputs = {1: Input.NONE, 2: Input.NONE}
    
    def __enter__(self):
        """Enter context - set terminal to raw mode."""
        tty.setcbreak(self.fd)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context - restore terminal settings."""
        termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old_settings)
    
    def get_input(self, player: int) -> Input:
        """Get input for a player without blocking."""
        import select
        
        if not select.select([sys.stdin], [], [], 0)[0]:
            return self.last_inputs[player]
        
        char = sys.stdin.read(1)
        char = char.upper()
        
        if char == "q" or char == "Q":
            return Input.NONE  # Signal quit
        
        if player == 1:
            if char == "w":
                self.last_inputs[1] = Input.UP
            elif char == "s":
                self.last_inputs[1] = Input.DOWN
        elif player == 2:
            if char == "\x1b[A":  # Arrow up
                self.last_inputs[2] = Input.UP
            elif char == "\x1b[B":  # Arrow down
                self.last_inputs[2] = Input.DOWN
        
        return self.last_inputs[player]
    
    def show_message(self, message: str):
        """Display a message to the user."""
        print(f"\n{message}\n")
    
    def show_game_over(self, winner: int):
        """Display game over screen."""
        clear_screen()
        print("=" * 50)
        print(f"  PLAYER {winner} WINS!")
        print("=" * 50)


def get_initial_input() -> tuple[Input, Input]:
    """Get initial input state (both players idle)."""
    return (Input.NONE, Input.NONE)


def is_quit_requested(player1_input: Input, player2_input: Input) -> bool:
    """Check if quit was requested."""
    # Note: Input.NONE doesn't signal quit, this is handled separately
    return False
