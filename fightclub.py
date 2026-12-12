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
        enemy_count=1,
        boardSize=20,
        foodCount=10
    ):

        super().__init__(
            boardSize=boardSize + 5*(enemy_count-1),
            foodCount=foodCount + 2*(enemy_count-1)
        )

        self.enemy_count = enemy_count

        self.enemy_agents = [
            enemy_agent
            for _ in range(enemy_count)
        ]

        self.enemy_positions = []
        self.enemy_masses = []

        for _ in range(enemy_count):

            pos = (
                np.random.randint(
                    self.height
                ),
                np.random.randint(
                    self.width
                )
            )

            while (
                pos == self.player_pos
                or pos in self.enemy_positions
            ):

                pos = (
                    np.random.randint(
                        self.height
                    ),
                    np.random.randint(
                        self.width
                    )
                )

            self.enemy_positions.append(
                pos
            )

            self.enemy_masses.append(
                1
            )
            
    def moveEnemy(self):
    
        for i in range(
            len(self.enemy_positions)
        ):
    
            enemy_pos = (
                self.enemy_positions[i]
            )
    
            enemy_mass = (
                self.enemy_masses[i]
            )
    
            orig_player_pos = (
                self.player_pos
            )
    
            orig_player_mass = (
                self.player_mass
            )
    
            #
            # make current enemy
            # think it is the player
            #
    
            self.player_pos = enemy_pos
            self.enemy_pos = (
                orig_player_pos
            )
    
            self.player_mass = enemy_mass
            self.enemy_mass = (
                orig_player_mass
            )
    
            move = (
                self.enemy_agents[i]
                .getMove(self)
            )
    
            #
            # restore reality
            #
    
            self.player_pos = (
                orig_player_pos
            )
    
            self.player_mass = (
                orig_player_mass
            )
    
            er, ec = (
                self.enemy_positions[i]
            )
    
            er += move[0]
            ec += move[1]
    
            min_r, max_r, min_c, max_c = (
                self.getGrowthBounds(
                    self.enemy_masses[i]
                )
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
    
            self.enemy_positions[i] = (
                er,
                ec
            )
    
    def eatFood(self):
    
        player_cells = set(
            self.getOccupiedCells(
                self.player_pos,
                self.player_mass
            )
        )
    
        remaining_food = []
    
        for food_pos in self.food:
    
            eaten = False
    
            if food_pos in player_cells:
    
                self.player_mass += 1
    
                eaten = True
    
            else:
    
                for i in range(
                    len(
                        self.enemy_positions
                    )
                ):
    
                    enemy_cells = set(
                        self.getOccupiedCells(
                            self.enemy_positions[i],
                            self.enemy_masses[i]
                        )
                    )
    
                    if food_pos in enemy_cells:
    
                        self.enemy_masses[i] += 1
    
                        eaten = True
    
                        break
    
            if not eaten:
    
                remaining_food.append(
                    food_pos
                )
    
        self.food = remaining_food
    
        while len(self.food) < self.food_count:
    
            self.spawnFood()
            
    def checkCombat(self):
    
        player_cells = set(
            self.getOccupiedCells(
                self.player_pos,
                self.player_mass
            )
        )
    
        dead = []
    
        for i in range(
            len(self.enemy_positions)
        ):
    
            enemy_cells = set(
                self.getOccupiedCells(
                    self.enemy_positions[i],
                    self.enemy_masses[i]
                )
            )
    
            overlap = (
                player_cells.intersection(
                    enemy_cells
                )
            )
    
            if len(overlap) == 0:
    
                continue
    
            enemy_overlap = (
                len(overlap)
                /
                len(enemy_cells)
            )
    
            player_overlap = (
                len(overlap)
                /
                len(player_cells)
            )
    
            if (
                enemy_overlap >= 0.5
                and
                self.player_mass >
                self.enemy_masses[i]
            ):
    
                dead.append(i)
    
            elif (
                player_overlap >= 0.5
                and
                self.enemy_masses[i]
                >
                self.player_mass
            ):
    
                self.winner = 1
    
                self.alive = False
    
                return
    
        for i in reversed(dead):
    
            self.enemy_positions.pop(i)
    
            self.enemy_masses.pop(i)
    
        if len(self.enemy_positions) == 0:
    
            self.winner = 0
    
            self.alive = False      
    
    def showState(
        self,
        ms=50,
        state=None
    ):
    
        cell_size = 20
    
        screen = np.zeros(
    
            (
                self.height * cell_size,
                self.width * cell_size
            ),
    
            dtype=np.uint8
        )
    
        #
        # food
        #
    
        for r, c in self.food:
    
            cv2.rectangle(
    
                screen,
    
                (
                    c * cell_size,
                    r * cell_size
                ),
    
                (
                    (c + 1) * cell_size - 1,
                    (r + 1) * cell_size - 1
                ),
    
                100,
    
                -1
            )
    
        #
        # enemies
        #
    
        for i in range(
            len(self.enemy_positions)
        ):
    
            for r, c in self.getOccupiedCells(
    
                self.enemy_positions[i],
    
                self.enemy_masses[i]
    
            ):
    
                cv2.rectangle(
    
                    screen,
    
                    (
                        c * cell_size,
                        r * cell_size
                    ),
    
                    (
                        (c + 1) * cell_size - 1,
                        (r + 1) * cell_size - 1
                    ),
    
                    180,
    
                    -1
                )
    
        #
        # player
        #
    
        for r, c in self.getOccupiedCells(
    
            self.player_pos,
    
            self.player_mass
    
        ):
    
            cv2.rectangle(
    
                screen,
    
                (
                    c * cell_size,
                    r * cell_size
                ),
    
                (
                    (c + 1) * cell_size - 1,
                    (r + 1) * cell_size - 1
                ),
    
                255,
    
                -1
            )
    
        cv2.imshow(
            "Fight Club",
            screen
        )
    
        cv2.waitKey(ms)
        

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


def play_match(
    ai,
    enemy_count
):

    game = FightClubAgar(
        enemy_agent=ai,
        enemy_count=enemy_count,
        boardSize=20,
        foodCount=10
    )
    
    #
    # Ready screen
    #
    
    game.showState(1)
    
    print(
        "\nGet ready..."
    )
    
    cv2.waitKey(2000)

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

    enemy_count = int(
    
        input(
            "\nEnemies (1-10): "
        )
    )

    while True:
    
        play_match(
            ai,
            enemy_count
        )
    
        again = input(
            "\nPlay again? (y/n): "
        ).strip().lower()
    
        if again != "y":
            break


if __name__ == "__main__":
    main()
