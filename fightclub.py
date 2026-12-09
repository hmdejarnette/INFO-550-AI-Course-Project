import cv2
import numpy as np

import problems as prb

from comparisons import (
    train_gridgario,
    train_gridgario_approx
)


class FightClubAgar(prb.Agar):

    def __init__(
        self,
        enemy_agent,
        boardSize=20,
        foodCount=10
    ):

        super().__init__(
            boardSize=boardSize,
            foodCount=foodCount
        )

        self.enemy_agent = enemy_agent

    def moveEnemy(self):

        #
        # Temporarily view the world from
        # the enemy's perspective
        #
        
        orig_player_pos = self.player_pos
        orig_enemy_pos = self.enemy_pos
        
        orig_player_mass = self.player_mass
        orig_enemy_mass = self.enemy_mass
        
        self.player_pos = orig_enemy_pos
        self.enemy_pos = orig_player_pos
        
        self.player_mass = orig_enemy_mass
        self.enemy_mass = orig_player_mass
        
        move = self.enemy_agent.getMove(self)
        
        #
        # Restore reality
        #
        
        self.player_pos = orig_player_pos
        self.enemy_pos = orig_enemy_pos
        
        self.player_mass = orig_player_mass
        self.enemy_mass = orig_enemy_mass

        er, ec = self.enemy_pos

        er += move[0]
        ec += move[1]

        min_r, max_r, min_c, max_c = \
            self.getGrowthBounds(
                self.enemy_mass
            )

        er = max(
            -min_r,
            min(
                self.height - 1 - max_r,
                er
            )
        )

        ec = max(
            -min_c,
            min(
                self.width - 1 - max_c,
                ec
            )
        )

        self.enemy_pos = (
            er,
            ec
        )


def getHumanMove():

    key = cv2.waitKey(100)

    #
    # WASD
    #

    if key == ord("w"):
        return (-1, 0)

    if key == ord("s"):
        return (1, 0)

    if key == ord("a"):
        return (0, -1)

    if key == ord("d"):
        return (0, 1)

    #
    # Arrow key fallback
    #

    if key == 82:
        return (-1, 0)

    if key == 84:
        return (1, 0)

    if key == 81:
        return (0, -1)

    if key == 83:
        return (0, 1)

    return (0, 0)


def load_tabular_agent():

    print("\nTraining Tabular Agent...\n")

    learner, history = train_gridgario(
        num_games=3000,
        eval_interval=300,
        foodCount=10,
        boardSize=20
    )

    learner.epsilon = 0

    return learner


def load_approx_agent():

    print("\nTraining Approximate Agent...\n")

    learner, history = train_gridgario_approx(
        num_games=3000,
        eval_interval=300,
        foodCount=10,
        boardSize=20
    )

    learner.epsilon = 0

    return learner


def play_match(ai):

    game = FightClubAgar(
        enemy_agent=ai,
        boardSize=20,
        foodCount=10
    )

    max_ticks = 500

    print(
        "\nControls:\n"
        "W = Up\n"
        "A = Left\n"
        "S = Down\n"
        "D = Right\n"
    )

    print(
        "\nYou control the player.\n"
        "The trained agent controls the enemy.\n"
    )

    for _ in range(max_ticks):

        game.showState(30)

        if game.isTerminal():
            break

        move = getHumanMove()

        game.doMove(move)

    game.showState(100)

    if game.isTerminal():

        winner = game.getWinner()

        if winner == 0:

            print("\nYOU WIN!\n")

        elif winner == 1:

            print("\nAI WINS!\n")

    else:

        print(
            "\nReached tick limit.\n"
        )

    print(
        f"Player Mass: "
        f"{game.player_mass}"
    )

    print(
        f"Enemy Mass: "
        f"{game.enemy_mass}"
    )

    cv2.waitKey(2000)

    cv2.destroyAllWindows()


def main():

    print(
        "\n===== GRIDGARIO FIGHT CLUB =====\n"
    )

    print(
        "1. Human vs Tabular\n"
        "2. Human vs Approximate\n"
    )

    choice = input(
        "\nSelection: "
    ).strip()

    if choice == "1":

        ai = load_tabular_agent()

    else:

        ai = load_approx_agent()

    play_match(ai)


if __name__ == "__main__":
    main()
