#!/usr/bin/env python
"""Test basic game logic."""

import sys
sys.path.insert(0, '/workspace/pong-duel-4511')

from dataclasses import replace
from src.types.game import (
    GameState, Paddle, Ball, Position, Velocity, Input, InputState,
)
from src.service.game_logic import (
    create_initial_game_state,
    update_game_state,
    check_win_condition,
    check_score,
    check_wall_collision,
)
from src.config.settings import WINNING_SCORE, WINDOW_WIDTH, WINDOW_HEIGHT


def test_initial_state():
    """Test initial game state creation."""
    state = create_initial_game_state(WINNING_SCORE)
    assert state.max_score == WINNING_SCORE
    assert state.player1.score == 0
    assert state.player2.score == 0
    assert state.ball.position.x == WINDOW_WIDTH / 2
    assert state.ball.position.y == WINDOW_HEIGHT / 2
    print("✓ test_initial_state passed")


def test_paddle_movement():
    """Test paddle movement with input."""
    state = create_initial_game_state(WINNING_SCORE)
    
    # Player 1 moves up
    input_state = InputState(player1=Input.UP, player2=Input.NONE)
    new_state = update_game_state(state, input_state)
    assert new_state.player1.y < state.player1.y
    
    # Player 1 moves down (should return toward original position)
    input_state = InputState(player1=Input.DOWN, player2=Input.NONE)
    new_state2 = update_game_state(new_state, input_state)
    assert new_state2.player1.y > new_state.player1.y
    # After moving up then down equal amounts, paddle should be near original position
    assert abs(new_state2.player1.y - state.player1.y) < 0.01
    
    print("✓ test_paddle_movement passed")


def test_ball_bounce():
    """Test ball bounces off top/bottom walls."""
    state = create_initial_game_state(WINNING_SCORE)
    
    # Ball at top, moving up
    state = replace(
        state,
        ball=Ball(
            position=Position(x=WINDOW_WIDTH / 2, y=10),
            velocity=Velocity(dx=5, dy=-5),
            radius=10,
        )
    )
    
    new_state = update_game_state(state, InputState(player1=Input.NONE, player2=Input.NONE))
    assert new_state.ball.velocity.dy > 0  # Should bounce down
    print("✓ test_ball_bounce passed")


def test_score_scoring():
    """Test scoring when ball passes a paddle."""
    state = create_initial_game_state(WINNING_SCORE)
    
    # Ball past player 1 paddle (left side)
    state = replace(
        state,
        ball=Ball(
            position=Position(x=-50, y=WINDOW_HEIGHT / 2),
            velocity=Velocity(dx=-5, dy=0),
            radius=10,
        )
    )
    
    new_state, scored = check_score(state.ball, state.player1, state.player2)
    assert scored is True
    assert new_state.player2.score == 1
    
    print("✓ test_score_scoring passed")


def test_win_condition():
    """Test win condition when score reaches max."""
    state = create_initial_game_state(3)
    
    # Set player 2 to win
    state = replace(
        state,
        player2=replace(state.player2, score=3)
    )
    
    assert check_win_condition(state) is True
    print("✓ test_win_condition passed")


def test_no_win_yet():
    """Test no win when score below max."""
    state = create_initial_game_state(5)
    
    assert check_win_condition(state) is False
    print("✓ test_no_win_yet passed")


if __name__ == "__main__":
    test_initial_state()
    test_paddle_movement()
    test_ball_bounce()
    test_score_scoring()
    test_win_condition()
    test_no_win_yet()
    print("\nAll tests passed!")
