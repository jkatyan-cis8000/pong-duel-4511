"""Providers layer: External service integrations."""

from typing import Protocol
from src.types.game import Input


class InputProvider(Protocol):
    """Interface for getting input from players."""
    
    def get_input(self, player: int) -> Input:
        """Get input for a specific player."""
        ...


class NullInputProvider:
    """Placeholder input provider for testing."""
    
    def get_input(self, player: int) -> Input:
        """Return no input (idle)."""
        return Input.NONE


class AIInputProvider:
    """AI provider for single-player mode."""
    
    def __init__(self, difficulty: str = "medium"):
        """Initialize AI provider.
        
        Args:
            difficulty: AI difficulty level (easy, medium, hard)
        """
        self.difficulty = difficulty
    
    def get_input(self, player: int, game_state) -> Input:
        """Get AI input based on ball position.
        
        Args:
            player: Player number (1 or 2)
            game_state: Current game state
            
        Returns:
            Input for the paddle
        """
        if player == 2:
            from src.utils.ai import get_ai_movement
            new_y = get_ai_movement(
                game_state.player2,
                game_state.ball,
                game_state.player2.y,
                self.difficulty
            )
            
            paddle_center = game_state.player2.y + game_state.player2.height / 2
            if new_y > paddle_center + 1:  # Small threshold to prevent jitter
                return Input.DOWN
            elif new_y < paddle_center - 1:
                return Input.UP
        
        return Input.NONE


class ScoreTracker:
    """Track and persist scores."""
    
    def __init__(self):
        """Initialize score tracker."""
        self.scores = {}
    
    def record_score(self, player: int, game_id: str):
        """Record a score for a player in a game."""
        if game_id not in self.scores:
            self.scores[game_id] = {1: 0, 2: 0}
        self.scores[game_id][player] += 1
    
    def get_score(self, player: int, game_id: str) -> int:
        """Get score for a player in a game."""
        if game_id not in self.scores:
            return 0
        return self.scores[game_id].get(player, 0)
