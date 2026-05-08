"""Service layer: AI paddle movement logic for single-player mode."""

from src.types.game import Ball, Paddle
from src.config.settings import PADDLE_SPEED, WINDOW_HEIGHT


def get_ai_target_y(paddle: Paddle, ball: Ball) -> float:
    """
    Calculate the ideal paddle target Y position based on ball position.
    
    Args:
        paddle: The AI-controlled paddle
        ball: The current ball position and velocity
    
    Returns:
        Y position the paddle center should move toward
    """
    paddle_center = paddle.y + paddle.height / 2
    
    # Only chase if ball is moving toward AI (player 2 on right side)
    if ball.velocity.dx > 0:
        target_y = ball.position.y
        # Add small imperfection: AI makes small errors based on ball position
        error_margin = (ball.position.x - 400) / 100
        target_y = target_y + error_margin * 20
    else:
        # Return to center if ball moving away or far from AI
        target_y = WINDOW_HEIGHT / 2
    
    return target_y


def get_ai_movement(paddle: Paddle, ball: Ball, current_y: float) -> float:
    """
    Calculate the new Y position for the AI paddle.
    
    Args:
        paddle: The AI-controlled paddle
        ball: The current ball position and velocity
        current_y: Current paddle Y position
    
    Returns:
        Y position the paddle should move to
    """
    target_y = get_ai_target_y(paddle, ball)
    paddle_center = current_y + paddle.height / 2
    
    # Move toward target with speed limit
    dy = target_y - paddle_center
    if abs(dy) > PADDLE_SPEED:
        dy = PADDLE_SPEED if dy > 0 else -PADDLE_SPEED
    
    return current_y + dy
