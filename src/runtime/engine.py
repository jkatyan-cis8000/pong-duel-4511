"""Runtime layer: Game orchestration and lifecycle management."""

import time
from typing import Optional
from src.config.settings import WINNING_SCORE
from src.types.game import InputState, Input
from src.service.game_logic import (
    create_initial_game_state,
    update_game_state,
    check_win_condition,
)
from src.service.ai import get_ai_target_y
from src.config.settings import PADDLE_SPEED


class GameRuntime:
    """Orchestrates the game loop and state management."""
    
    def __init__(self, max_score: int = WINNING_SCORE, use_ai: bool = False, difficulty: str = "medium"):
        """Initialize the game runtime."""
        self.game_state = create_initial_game_state(max_score)
        self.max_score = max_score
        self.is_running = True
        self.last_frame_time = time.time()
        self.frame_delay = 1.0 / 60.0  # 60 FPS target
        self.use_ai = use_ai
        self.difficulty = difficulty
    
    def process_input(self, player1_input: Input, player2_input: Input) -> None:
        """Process input from both players."""
        if self.use_ai:
            target_y = get_ai_target_y(
                self.game_state.player2,
                self.game_state.ball
            )
            
            paddle_center = self.game_state.player2.y + self.game_state.player2.height / 2
            if target_y > paddle_center + PADDLE_SPEED:
                player2_input = Input.DOWN
            elif target_y < paddle_center - PADDLE_SPEED:
                player2_input = Input.UP
            else:
                player2_input = Input.NONE
        
        input_state = InputState(player1=player1_input, player2=player2_input)
        self.game_state = update_game_state(self.game_state, input_state)
    
    def process_ai_input(self, player1_input: Input, ai_difficulty: str = "medium") -> None:
        """Process input with AI controlling player2.
        
        Args:
            player1_input: Input from player 1
            ai_difficulty: AI difficulty level (easy, medium, hard)
        """
        target_y = get_ai_target_y(
            self.game_state.player2,
            self.game_state.ball
        )
        
        paddle_center = self.game_state.player2.y + self.game_state.player2.height / 2
        if target_y > paddle_center + PADDLE_SPEED:
            player2_input = Input.DOWN
        elif target_y < paddle_center - PADDLE_SPEED:
            player2_input = Input.UP
        else:
            player2_input = Input.NONE
        
        self.process_input(player1_input, player2_input)
    
    def check_win(self) -> Optional[int]:
        """Check if a player has won. Returns winning player number (1 or 2)."""
        if check_win_condition(self.game_state):
            if self.game_state.player1.score >= self.max_score:
                return 1
            return 2
        return None
    
    def is_game_over(self) -> bool:
        """Check if the game has ended."""
        return check_win_condition(self.game_state)
    
    def reset_ball(self) -> None:
        """Reset ball to center position."""
        from src.service.game_logic import create_initial_ball
        from src.types.game import Ball, Position, Velocity
        from src.config.settings import BALL_SPEED_INITIAL, BALL_RADIUS, WINDOW_WIDTH, WINDOW_HEIGHT
        
        self.game_state = self.game_state.replace(
            ball=Ball(
                position=Position(x=WINDOW_WIDTH / 2, y=WINDOW_HEIGHT / 2),
                velocity=Velocity(dx=BALL_SPEED_INITIAL, dy=BALL_SPEED_INITIAL),
                radius=BALL_RADIUS,
            )
        )
    
    def reset_game(self) -> None:
        """Reset the entire game state."""
        from src.service.game_logic import create_initial_game_state
        self.game_state = create_initial_game_state(self.max_score)
        self.is_running = True
    
    def get_state(self):
        """Return current game state."""
        return self.game_state
    
    def wait_for_next_frame(self) -> None:
        """Wait to maintain target frame rate."""
        current_time = time.time()
        elapsed = current_time - self.last_frame_time
        if elapsed < self.frame_delay:
            time.sleep(self.frame_delay - elapsed)
        self.last_frame_time = time.time()


def run_game_loop(runtime: GameRuntime, input_callback):
    """
    Run the main game loop.
    
    Args:
        runtime: GameRuntime instance
        input_callback: Function that returns (player1_input, player2_input)
    """
    while runtime.is_running and not runtime.is_game_over():
        player1_input, player2_input = input_callback()
        runtime.process_input(player1_input, player2_input)
        yield runtime.get_state()
        runtime.wait_for_next_frame()
