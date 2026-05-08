"""Main entry point for the Pong game."""

import sys
from src.ui.display import GameUI, draw_game
from src.runtime.engine import GameRuntime


def main():
    """Run the Pong game."""
    max_score = 5
    use_ai = False
    
    print("=" * 50)
    print("  PONG DUEL")
    print("=" * 50)
    print(f"First to {max_score} points wins!")
    print("")
    print("Select mode:")
    print("  1. Two Player (local)")
    print("  2. Single Player (vs AI)")
    print("")
    
    mode_choice = input("Enter choice (1 or 2): ").strip()
    if mode_choice == "2":
        use_ai = True
        print("\nSelect AI difficulty:")
        print("  1. Easy (60% accuracy, 10px delay)")
        print("  2. Medium (80% accuracy, 5px delay) [default]")
        print("  3. Hard (95% accuracy, 2px delay)")
        print("")
        difficulty_choice = input("Enter choice (1-3): ").strip()
        
        difficulty_map = {"1": "easy", "2": "medium", "3": "hard"}
        difficulty = difficulty_map.get(difficulty_choice, "medium")
        print(f"\nStarting game vs AI ({difficulty})")
    else:
        difficulty = "medium"
        print("\nStarting two-player game")
    
    print("")
    print("Controls:")
    print("  Player 1: 'W' = up, 'S' = down")
    if use_ai:
        print("  Player 2: AI-controlled")
    else:
        print("  Player 2: Arrow Up = up, Arrow Down = down")
    print("  Press 'Q' at any time to quit")
    print("")
    print("Press Enter to start...")
    input()
    
    runtime = GameRuntime(max_score=max_score, use_ai=use_ai, difficulty=difficulty)
    
    with GameUI() as ui:
        clear_screen = lambda: print("\033[2J\033[H", end="")
        
        while not runtime.is_game_over():
            # Get input
            player1_input = ui.get_input(1)
            
            # Check for quit
            if player1_input == "Q":
                break
            
            # Process input
            runtime.process_input(player1_input, ui.get_input(2) if not runtime.use_ai else None)
            
            # Render
            clear_screen()
            print(draw_game(runtime.get_state()))
            
            # Wait for next frame
            runtime.wait_for_next_frame()
        
        # Game over
        if runtime.is_game_over():
            winner = runtime.check_win()
            if winner:
                print(f"\nPLAYER {winner} WINS!")


if __name__ == "__main__":
    main()
