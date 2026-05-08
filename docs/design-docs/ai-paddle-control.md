# AI Paddle Control Design Document

## Overview
This document describes the implementation of AI paddle control for Player 2 (right paddle) in single-player mode.

## Architecture

### Location
- **Module**: `src/utils/ai.py`
- **Integration**: `src/runtime/engine.py`

### Design Philosophy
- **Separation of Concerns**: AI logic is decoupled from input providers and game logic
- **Immutability**: AI returns `Input` enum values (UP/DOWN/NONE), not direct state modifications
- **Difficulty-Based Imperfections**: AI is intentionally imperfect to be beatable

## AI Behavior

### Core Algorithm
1. **Ball Tracking**: When ball moves toward AI (`ball.velocity.dx > 0`), calculate target Y position
2. **Center Return**: When ball moves away, return paddle to center position
3. **Speed Limiting**: AI movement capped at `PADDLE_SPEED` (8.0 pixels per frame)

### Difficulty Levels

| Difficulty | Accuracy | Error Margin | Description |
|------------|----------|--------------|-------------|
| Easy       | 60%      | ±10 px       | Significant tracking errors, slow reaction |
| Medium     | 80%      | ±5 px        | Moderate errors, reasonable reaction (default) |
| Hard       | 95%      | ±2 px        | Minimal errors, fast reaction |

### Error Calculation
```python
error_margin = {
    "easy": 30.0,
    "medium": 15.0,
    "hard": 5.0
}
```

## Files Modified

### `src/utils/ai.py` (NEW)
```python
def get_ai_target_y(paddle: Paddle, ball: Ball, difficulty: str) -> float
```
Calculates ideal paddle Y position based on ball position with difficulty-based error.

```python
def calculate_ai_input(game_state, difficulty: str) -> Input
```
Returns UP/DOWN/NONE input based on current paddle position and target.

### `src/runtime/engine.py`
- Added `use_ai` parameter to `GameRuntime.__init__`
- Added `difficulty` parameter for AI difficulty level
- Modified `process_input` to call AI when `use_ai=True`
- AI input replaces player2 input when AI mode is active

### `main.py`
- Added mode selection (1: 2-player, 2: vs AI)
- Added difficulty selection for AI mode
- AI mode passes `None` for player2 input (AI calculates it internally)

## Usage Example

```python
# Create AI runtime with medium difficulty
runtime = GameRuntime(use_ai=True, difficulty="medium")

# In game loop, pass None for player2 input
player1_input = ui.get_input(1)
runtime.process_input(player1_input, None)  # AI calculates player2 input

# Or pass explicit player2 input (for testing)
runtime.process_input(player1_input, Input.UP)
```

## Testing Strategy

### Manual Testing
1. Run game in single-player mode (mode 2)
2. Test each difficulty level
3. Verify AI tracks ball when it moves toward right paddle
4. Verify AI returns to center when ball moves left
5. Test that AI is beatable (easy easiest, hard hardest)

### Edge Cases
- Ball moving away from AI: paddle returns to center
- Ball at paddle height: no input (none)
- Ball near top/bottom edge: AI limits to paddle bounds

## Future Enhancements
- Adaptive difficulty based on player performance
- Visual difficulty indicator on screen
- Practice mode with slow-motion ball
- Multiple AI strategies (predictive, reactive, random)
