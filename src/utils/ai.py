"""AI module: Player2 paddle control in single-player mode."""

from src.types.game import Paddle, Ball, Input
from src.config.settings import PADDLE_SPEED, WINDOW_HEIGHT


def get_ai_target_y(paddle: Paddle, ball: Ball, difficulty: str = "medium") -> float:
    """
    Calculate the ideal paddle target Y position based on ball position.
    
    Args:
        paddle: The AI-controlled paddle
        ball: The current ball position and velocity
        difficulty: AI difficulty level (easy, medium, hard)
    
    Returns:
        Y position the paddle center should move toward
    """
    paddle_center = paddle.y + paddle.height / 2
    
    # Only chase if ball is moving toward AI (player 2 on right side)
    if ball.velocity.dx > 0:
        target_y = ball.position.y
        
        # Add small imperfection based on difficulty
        if difficulty == "easy":
            error_margin = 30.0
        elif difficulty == "medium":
            error_margin = 15.0
        else:  # hard
            error_margin = 5.0
        
        target_y = target_y + (hash(ball.position.x) % error_margin - error_margin / 2)
    else:
        # Return to center if ball moving away
        target_y = WINDOW_HEIGHT / 2
    
    return target_y


def calculate_ai_input(game_state, difficulty: str = "medium") -> Input:
    """
    Calculate the AI's input based on current game state.
    
    Args:
        game_state: Current GameState
        difficulty: AI difficulty level (easy, medium, hard)
    
    Returns:
        Input enum value (UP, DOWN, or NONE)
    """
    paddle = game_state.player2
    ball = game_state.ball
    
    target_y = get_ai_target_y(paddle, ball, difficulty)
    paddle_center = paddle.y + paddle.height / 2
    
    # Move toward target with speed limit
    dy = target_y - paddle_center
    
    if dy > PADDLE_SPEED:
        return Input.DOWN
    elif dy < -PADDLE_SPEED:
        return Input.UP
    else:
        return Input.NONE
