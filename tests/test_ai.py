#!/usr/bin/env python3
"""Tests for AI paddle movement logic."""

import sys
sys.path.insert(0, "/workspace/pong-duel-4511")

from src.service.ai import get_ai_target_y, get_ai_movement
from src.types.game import Ball, Paddle, Position, Velocity
from src.config.settings import PADDLE_HEIGHT, WINDOW_HEIGHT, PADDLE_SPEED


def test_ai_target_y_ball_moving_toward_ai():
    """AI should track ball when moving toward it."""
    paddle = Paddle(x=0, y=0, width=10, height=PADDLE_HEIGHT, score=0)
    ball = Ball(
        position=Position(x=400, y=200),
        velocity=Velocity(dx=5, dy=3),
        radius=5,
    )
    
    target_y = get_ai_target_y(paddle, ball)
    
    # Should be tracking the ball position
    assert target_y == 200, f"Expected 200, got {target_y}"
    print("✓ test_ai_target_y_ball_moving_toward_ai passed")


def test_ai_target_y_ball_moving_away():
    """AI should return to center when ball moving away."""
    paddle = Paddle(x=0, y=0, width=10, height=PADDLE_HEIGHT, score=0)
    ball = Ball(
        position=Position(x=300, y=400),
        velocity=Velocity(dx=-5, dy=3),
        radius=5,
    )
    
    target_y = get_ai_target_y(paddle, ball)
    
    # Should be returning to center (WINDOW_HEIGHT / 2 = 300)
    assert target_y == WINDOW_HEIGHT / 2, f"Expected {WINDOW_HEIGHT / 2}, got {target_y}"
    print("✓ test_ai_target_y_ball_moving_away passed")


def test_ai_movement_moves_toward_target():
    """AI paddle should move toward target within speed limits."""
    paddle = Paddle(x=0, y=100, width=10, height=PADDLE_HEIGHT, score=0)
    ball = Ball(
        position=Position(x=400, y=200),
        velocity=Velocity(dx=5, dy=3),
        radius=5,
    )
    
    new_y = get_ai_movement(paddle, ball, paddle.y)
    
    # Verify movement is in correct direction (toward ball at y=200)
    paddle_center = paddle.y + paddle.height / 2
    target_y = get_ai_target_y(paddle, ball)
    expected_dy = target_y - paddle_center
    
    # Verify movement is in correct direction
    if expected_dy > 0:
        assert new_y > paddle.y, f"Should move down toward target {target_y}, got {new_y} from {paddle.y}"
    else:
        assert new_y < paddle.y, f"Should move up toward target {target_y}, got {new_y} from {paddle.y}"
    
    # Verify movement doesn't exceed speed limit
    assert abs(new_y - paddle.y) <= PADDLE_SPEED, f"Movement {abs(new_y - paddle.y)} exceeds speed {PADDLE_SPEED}"
    print("✓ test_ai_movement_moves_toward_target passed")


def test_ai_movement_respects_speed_limit():
    """AI should not move more than PADDLE_SPEED per frame."""
    paddle = Paddle(x=0, y=0, width=10, height=PADDLE_HEIGHT, score=0)
    ball = Ball(
        position=Position(x=400, y=500),  # Far from paddle
        velocity=Velocity(dx=5, dy=3),
        radius=5,
    )
    
    new_y = get_ai_movement(paddle, ball, paddle.y)
    
    # Should move by exactly PADDLE_SPEED (8)
    # Paddle center is at PADDLE_HEIGHT/2 = 50, target is 500
    # dy = 500 - 50 = 450, clamped to PADDLE_SPEED = 8
    # new_y = 0 + 8 = 8
    from src.config.settings import PADDLE_SPEED
    assert new_y == PADDLE_SPEED, f"Expected {PADDLE_SPEED}, got {new_y}"
    print("✓ test_ai_movement_respects_speed_limit passed")


if __name__ == "__main__":
    test_ai_target_y_ball_moving_toward_ai()
    test_ai_target_y_ball_moving_away()
    test_ai_movement_moves_toward_target()
    test_ai_movement_respects_speed_limit()
    print("\nAll AI tests passed!")
