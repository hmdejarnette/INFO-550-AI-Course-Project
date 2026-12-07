import problems as prb
import algorithms as alg
import cv2

from comparisons import (
    train_pong,
    train_gridgario_approx
)

def run_demo():

    print("Running Final Project Demos...")

    #
    # RANDOM AGENT : SNAKE
    #

    print("\n===== RANDOM AGENT : SNAKE =====\n")

    snake = prb.Snake()

    agent = alg.SnakeRandomAgent()

    max_ticks = 250

    for _ in range(max_ticks):

        if snake.isTerminal():
            break

        move = agent.getMove(snake)

        snake.doMove(move)

        snake.showState(20)

    print(
        f"Final Score: {snake.score} "
        f"Length: {len(snake.snake)} "
        f"Ticks: {snake.ticks}"
    )
    
    cv2.destroyAllWindows()
    
    #
    # TABULAR Q-LEARNING : PONG
    #

    print("\n===== TABULAR AGENT : PONG =====\n")

    learner, history = train_pong(
        num_games=3000,
        eval_interval=300,
        numBalls=1
    )

    learner.epsilon = 0
    
    print("\nRendering one evaluation game...\n")
    
    pong = prb.Pong()
    
    opponent = alg.RandomAgent()
    
    max_ticks = 250
    
    for _ in range(max_ticks):
    
        if pong.isTerminal():
            break
    
        move0 = learner.getMove(pong)
    
        move1 = opponent.getMove(pong)
    
        pong.doMove(
            (
                move0,
                move1
            )
        )
    
        pong.showState(20)
    
    cv2.destroyAllWindows()

    print(
        f"Winner: {pong.getWinner()} "
        f"Ticks: {pong.ticks}"
    )

    #
    # APPROXIMATE Q-LEARNING : GRIDGARIO
    #

    print(
        "\n===== APPROXIMATE AGENT : GRIDGARIO =====\n"
    )

    learner, history = train_gridgario_approx(
        num_games=3000,
        eval_interval=300,
        foodCount=10,
        boardSize=20
    )

    learner.epsilon = 0

    print("\nRendering one evaluation game...\n")

    agar = prb.Agar(
        foodCount=10,
        boardSize=20
    )
    
    max_ticks = 250
    
    for _ in range(max_ticks):
    
        if agar.isTerminal():
            break
    
        move = learner.getMove(agar)
    
        agar.doMove(move)
    
        agar.showState(20)
    
    cv2.destroyAllWindows()
    if agar.isTerminal():

        winner = agar.getWinner()

        if winner == 0:
            print("Player Wins!")

        elif winner == 1:
            print("Enemy Wins!")

    else:

        print(
            f"Demo reached tick limit "
            f"({max_ticks})"
        )

    print(
        f"Final Player Mass: "
        f"{agar.player_mass}"
    )

    print(
        f"Final Enemy Mass: "
        f"{agar.enemy_mass}"
    )

    cv2.destroyAllWindows()
    
    
    
if __name__ == "__main__":

    print("\n===== DEMONSTRATIONS =====")

    run_demo()
