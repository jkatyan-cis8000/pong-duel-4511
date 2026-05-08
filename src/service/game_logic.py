"""Service layer: Ball physics and game logic."""

from src.config.settings import (
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
    PADDLE_WIDTH,
    PADDLE_HEIGHT,
    PADDLE_MARGIN,
    PADDLE_SPEED,
    BALL_RADIUS,
    BALL_SPEED_INITIAL,
    BALL_SPEED_INCREMENT,
    MAX_BALL_SPEED,
)
from src.types.game import (
    GameState,
    Ball,
    Paddle,
    Position,
    Velocity,
    Direction,
    Input,
)


def create_initial_ball() -> Ball:
    """Create a ball at the center of the screen."""
    return Ball(
        position=Position(x=WINDOW_WIDTH / 2, y=WINDOW_HEIGHT / 2),
        velocity=Velocity(dx=BALL_SPEED_INITIAL, dy=BALL_SPEED_INITIAL),
        radius=BALL_RADIUS,
    )


def create_initial_paddle(x: float, score: int = 0) -> Paddle:
    """Create a paddle at the given x position."""
    return Paddle(
        x=x,
        y=(WINDOW_HEIGHT - PADDLE_HEIGHT) / 2,
        width=PADDLE_WIDTH,
        height=PADDLE_HEIGHT,
        score=score,
    )


def create_initial_game_state(max_score: int = 5) -> GameState:
    """Create a fresh game state."""
    player1 = create_initial_paddle(PADDLE_MARGIN)
    player2 = create_initial_paddle(WINDOW_WIDTH - PADDLE_MARGIN - PADDLE_WIDTH)
    ball = create_initial_ball()
    return GameState(
        player1=player1,
        player2=player2,
        ball=ball,
        max_score=max_score,
    )


def update_paddle_position(paddle: Paddle, input_dir: Input) -> Paddle:
    """Update paddle position based on input."""
    if input_dir == Input.UP:
        new_y = paddle.y - PADDLE_SPEED
    elif input_dir == Input.DOWN:
        new_y = paddle.y + PADDLE_SPEED
    else:
        return paddle

    # Keep paddle within bounds
    new_y = max(0, min(WINDOW_HEIGHT - PADDLE_HEIGHT, new_y))
    return Paddle(
        x=paddle.x,
        y=new_y,
        width=paddle.width,
        height=paddle.height,
        score=paddle.score,
    )


def update_ball_position(ball: Ball) -> Ball:
    """Update ball position based on velocity."""
    new_x = ball.position.x + ball.velocity.dx
    new_y = ball.position.y + ball.velocity.dy
    return Ball(
        position=Position(x=new_x, y=new_y),
        velocity=ball.velocity,
        radius=ball.radius,
    )


def check_paddle_collision(ball: Ball, paddle: Paddle) -> Ball:
    """Check if ball collides with paddle and update velocity."""
    # Check horizontal collision
    if ball.position.x - ball.radius <= paddle.x + paddle.width and \
       ball.position.x + ball.radius >= paddle.x and \
       ball.position.y >= paddle.y and \
       ball.position.y <= paddle.y + paddle.height:
        
        # Reverse x direction and increase speed
        new_dx = -ball.velocity.dx
        if abs(new_dx) < MAX_BALL_SPEED:
            new_dx = new_dx + (BALL_SPEED_INCREMENT if new_dx > 0 else -BALL_SPEED_INCREMENT)
        
        # Adjust y velocity based on where ball hit the paddle
        hit_point = ball.position.y - (paddle.y + paddle.height / 2)
        normalized_hit = hit_point / (paddle.height / 2)
        new_dy = normalized_hit * BALL_SPEED_INITIAL
        
        # Ensure minimum vertical speed
        if abs(new_dy) < BALL_SPEED_INITIAL / 2:
            new_dy = BALL_SPEED_INITIAL / 2 if new_dy >= 0 else -BALL_SPEED_INITIAL / 2
        
        return Ball(
            position=Position(
                x=paddle.x + paddle.width + ball.radius if ball.velocity.dx < 0 else paddle.x - ball.radius,
                y=ball.position.y
            ),
            velocity=Velocity(dx=new_dx, dy=new_dy),
            radius=ball.radius,
        )
    
    return ball


def check_wall_collision(ball: Ball) -> Ball:
    """Check if ball collides with top/bottom walls."""
    if ball.position.y - ball.radius <= 0:
        # Hit top wall
        return Ball(
            position=Position(x=ball.position.x, y=ball.radius),
            velocity=Velocity(dx=ball.velocity.dx, dy=-ball.velocity.dy),
            radius=ball.radius,
        )
    elif ball.position.y + ball.radius >= WINDOW_HEIGHT:
        # Hit bottom wall
        return Ball(
            position=Position(x=ball.position.x, y=WINDOW_HEIGHT - ball.radius),
            velocity=Velocity(dx=ball.velocity.dx, dy=-ball.velocity.dy),
            radius=ball.radius,
        )
    return ball


def check_score(ball: Ball, player1: Paddle, player2: Paddle) -> tuple[GameState, bool]:
    """Check if a player scored. Returns (new_state, scored)."""
    scored = False
    new_player1 = player1
    new_player2 = player2
    
    if ball.position.x + ball.radius < 0:
        # Player 2 scored
        new_player2 = Paddle(
            x=player2.x,
            y=player2.y,
            width=player2.width,
            height=player2.height,
            score=player2.score + 1,
        )
        scored = True
    elif ball.position.x - ball.radius > WINDOW_WIDTH:
        # Player 1 scored
        new_player1 = Paddle(
            x=player1.x,
            y=player1.y,
            width=player1.width,
            height=player1.height,
            score=player1.score + 1,
        )
        scored = True
    
    if scored:
        # Reset ball to center
        new_ball = Ball(
            position=Position(x=WINDOW_WIDTH / 2, y=WINDOW_HEIGHT / 2),
            velocity=Velocity(dx=BALL_SPEED_INITIAL, dy=BALL_SPEED_INITIAL),
            radius=ball.radius,
        )
        return GameState(
            player1=new_player1,
            player2=new_player2,
            ball=new_ball,
            max_score=player1.score + player2.score + 2,
        ), True
    
    return GameState(
        player1=new_player1,
        player2=new_player2,
        ball=ball,
        max_score=player1.score + player2.score + 2,
    ), False


def update_game_state(game_state: GameState, input_state: Input) -> GameState:
    """Update the entire game state for one frame."""
    # Update paddles
    player1 = update_paddle_position(game_state.player1, input_state.player1)
    player2 = update_paddle_position(game_state.player2, input_state.player2)
    
    # Update ball
    ball = update_ball_position(game_state.ball)
    
    # Check paddle collisions
    ball = check_paddle_collision(ball, player1)
    ball = check_paddle_collision(ball, player2)
    
    # Check wall collisions
    ball = check_wall_collision(ball)
    
    # Check for scoring
    game_state, _ = check_score(ball, player1, player2)
    
    return GameState(
        player1=player1,
        player2=player2,
        ball=ball,
        max_score=game_state.max_score,
    )


def check_win_condition(game_state: GameState) -> bool:
    """Check if any player has won."""
    return (game_state.player1.score >= game_state.max_score or 
            game_state.player2.score >= game_state.max_score)
