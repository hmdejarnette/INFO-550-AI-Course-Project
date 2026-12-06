import problems as prb
import algorithms as alg
import numpy as np
import copy

compsToRun = [9]


def compare_random_agents(num_games=100):
    winsZero = 0
    winsOne = 0
    draws = 0

    for _ in range(num_games):
        game = prb.Game(
            prb.TicTacToe(),
            alg.RandomAgent(),
            alg.RandomAgent(),
            False
        )

        outcome = game.playGame()

        if outcome == 0:
            winsZero += 1

        elif outcome == 1:
            winsOne += 1

        else:
            draws += 1

    print("\n===== RANDOM VS RANDOM =====\n")

    print(f"P0 Wins : {winsZero}")
    print(f"P1 Wins : {winsOne}")
    print(f"Draws   : {draws}")


def train_tictactoe(
    num_games=10000,
    eval_interval=500
):

    learner = alg.TabularAgent()

    opponent = alg.RandomAgent()

    history = {
        "games": [],
        "states": [],
        "avg_q": [],
        "win_rate": []
    }

    for game_num in range(num_games):

        game = prb.TicTacToe()

        while not game.isTerminal():

            state = learner.initializeState(game)

            action = learner.getMove(game)

            game.doMove(action)

            if game.isTerminal():
                winner = game.getWinner()

                if winner == 0:
                    reward = 1

                elif winner == -1:
                    reward = 0

                else:
                    reward = -1

                learner.update(
                    state,
                    action,
                    state,
                    reward,
                    []
                )
                break

            enemy_move = opponent.getMove(game)

            game.doMove(enemy_move)

            next_state = game.getDiscreteFeatures()

            if game.isTerminal():
                winner = game.getWinner()

                if winner == 0:
                    reward = 1

                elif winner == -1:
                    reward = 0

                else:
                    reward = -1

                learner.update(
                    state,
                    action,
                    next_state,
                    reward,
                    []
                )
                break

            learner.update(
                state,
                action,
                next_state,
                0,
                game.getLegalMoves()
            )
        learner.decayEpsilon()

        if (game_num + 1) % eval_interval == 0:
            win_rate = evaluate_tictactoe(
                learner,
                100
            )
            history["games"].append(
                game_num + 1
            )
            history["states"].append(
                learner.getTableSize()
            )
            history["avg_q"].append(
                learner.getAverageQ()
            )
            history["win_rate"].append(
                win_rate
            )
            print(
                f"Games:{game_num+1} "
                f"States:{learner.getTableSize()} "
                f"Win%:{win_rate:.2f}"
            )

    return learner, history

def evaluate_tictactoe(
    learner,
    num_games=1000
):

    learner.setEvaluationMode()

    old_epsilon = learner.epsilon
    learner.epsilon = 0

    opponent = alg.RandomAgent()

    wins = 0

    for _ in range(num_games):
        game = prb.TicTacToe()

        while not game.isTerminal():
            move = learner.getMove(game)
            game.doMove(move)

            if game.isTerminal():
                break

            enemy_move = opponent.getMove(game)

            game.doMove(enemy_move)

        if game.getWinner() == 0:
            wins += 1

    learner.epsilon = old_epsilon

    learner.setTrainingMode()

    return wins / num_games

def train_snake(
    num_games=100,
    eval_interval=25,
    boardSize=10
):

    learner = alg.TabularAgent()

    history = {
        "games": [],
        "states": [],
        "avg_score": [],
        "avg_lifetime": []
    }

    for game_num in range(num_games):
        snake = prb.Snake(
            width=boardSize,
            height=boardSize
        )
        previous_score = 0
  
        lifetime = 0
        max_steps = 1000
        
        while (
            not snake.isTerminal()
            and lifetime < max_steps # simplest way I found to reduce inf loops
        ):
            state = learner.initializeState(snake)
            action = learner.getMove(snake)
            snake.doMove(action)
            next_state = snake.getDiscreteFeatures()
            reward = 0

            # Food reward
            if snake.score > previous_score:
                reward = 1
                previous_score = snake.score

            # Death penalty
            if snake.isTerminal():
                reward = -1

            learner.update(
                state,
                action,
                next_state,
                reward,
                snake.getLegalMoves()
            )

        learner.decayEpsilon()

        if (game_num + 1) % eval_interval == 0:
            avg_score, avg_lifetime = (
                evaluate_snake(
                    learner,
                    200,
                    boardSize
                )
            )

            history["games"].append(
                game_num + 1
            )

            history["states"].append(
                learner.getTableSize()
            )

            history["avg_score"].append(
                avg_score
            )

            history["avg_lifetime"].append(
                avg_lifetime
            )

            print(
                f"Games:{game_num+1} "
                f"States:{learner.getTableSize()} "
                f"Score:{avg_score:.2f} "
                f"Life:{avg_lifetime:.2f}"
            )

    return learner, history

def evaluate_snake(
    learner,
    num_games=100,
    boardSize=10
):

    learner.setEvaluationMode()
    old_epsilon = learner.epsilon
    learner.epsilon = 0
    total_score = 0
    total_lifetime = 0

    for _ in range(num_games):
        snake = prb.Snake(
            width=boardSize,
            height=boardSize
        )
        lifetime = 0
        max_steps = 1000
        
        while (
            not snake.isTerminal()
            and lifetime < max_steps # simplest way I found to reduce inf loops
        ):
            move = learner.getMove(snake)
            snake.doMove(move)
            lifetime += 1
        total_score += snake.score
        total_lifetime += lifetime
    learner.epsilon = old_epsilon
    learner.setTrainingMode()

    return (
        total_score / num_games,
        total_lifetime / num_games
    )


def train_pong(
    num_games=5000,
    eval_interval=250,
    numBalls=1
):

    learner = alg.TabularAgent()

    opponent = alg.RandomAgent()

    history = {
        "games": [],
        "states": [],
        "avg_q": [],
        "win_rate": []
    }

    for game_num in range(num_games):

        pong = prb.Pong(numBalls=numBalls)

        while not pong.isTerminal():

            state = learner.initializeState(pong)

            action = learner.getMove(pong)

            enemy_action = opponent.getMove(pong)

            pong.doMove(
                (
                    action,
                    enemy_action
                )
            )

            next_state = pong.getDiscreteFeatures()

            reward = 0

            if pong.isTerminal():

                winner = pong.getWinner()

                if winner == 0:

                    reward = 10

                elif winner == 1:

                    reward = -10

            learner.update(
                state,
                action,
                next_state,
                reward,
                pong.getLegalMoves()
            )

        learner.decayEpsilon()

        if (game_num + 1) % eval_interval == 0:
            
            win_rate = evaluate_pong(
                learner,
                500
            )
            history["games"].append(
                game_num + 1
            )

            history["states"].append(
                learner.getTableSize()
            )

            history["win_rate"].append(
                win_rate
            )

            print(
                f"Games:{game_num+1} "
                f"States:{learner.getTableSize()} "
                f"AvgQ:{learner.getAverageQ():.3f} "
                f"WinRate:{win_rate:.3f}"
            )

    return learner, history


def evaluate_pong(
    learner,
    num_games=500,
    numBalls=1
):
    np.random.seed(42)
    learner.setEvaluationMode()

    old_epsilon = learner.epsilon

    learner.epsilon = 0

    opponent = alg.RandomAgent()

    wins = 0

    for _ in range(num_games):

        pong = prb.Pong(numBalls=numBalls)
        while not pong.isTerminal():

            action = learner.getMove(pong)

            enemy_action = opponent.getMove(pong)

            pong.doMove(
                (
                    action,
                    enemy_action
                )
            )

        if pong.getWinner() == 0:

            wins += 1

    learner.epsilon = old_epsilon

    learner.setTrainingMode()

    return wins / num_games


def train_gridgario(
    num_games=5000,
    eval_interval=250,
    boardSize=10,
    foodCount=5
):

    learner = alg.TabularAgent()

    history = {
        "games": [],
        "states": [],
        "avg_q": [],
        "win_rate": []
    }

    for game_num in range(num_games):

        agar = prb.Agar(boardSize=boardSize, foodCount=foodCount)

        while not agar.isTerminal():

            state = learner.initializeState(agar)

            previous_mass = agar.player_mass

            action = learner.getMove(agar)

            agar.doMove(action)

            next_state = agar.getDiscreteFeatures()

            reward = 0

            #
            # Reward growth
            #

            if agar.player_mass > previous_mass:

                reward += 1

            #
            # Terminal rewards
            #

            if agar.isTerminal():

                if agar.getWinner() == 0:

                    reward += 10

                else:

                    reward -= 10

            learner.update(
                state,
                action,
                next_state,
                reward,
                agar.getLegalMoves()
            )

        learner.decayEpsilon()

        if (game_num + 1) % eval_interval == 0:

            win_rate = evaluate_gridgario(
                learner,
                200
            )

            history["games"].append(
                game_num + 1
            )

            history["states"].append(
                learner.getTableSize()
            )

            history["avg_q"].append(
                learner.getAverageQ()
            )

            history["win_rate"].append(
                win_rate
            )

            print(
                f"Games:{game_num+1} "
                f"States:{learner.getTableSize()} "
                f"AvgQ:{learner.getAverageQ():.3f} "
                f"WinRate:{win_rate:.3f}"
            )

    return learner, history
  
def evaluate_gridgario(
    learner,
    num_games=200,
    boardSize=20,
    foodCount=5
):

    learner.setEvaluationMode()

    old_epsilon = learner.epsilon

    learner.epsilon = 0

    wins = 0

    for _ in range(num_games):

        agar = prb.Agar(boardSize=boardSize, foodCount=foodCount)

        while not agar.isTerminal():

            action = learner.getMove(agar)

            agar.doMove(action)

        if agar.getWinner() == 0:

            wins += 1

    learner.epsilon = old_epsilon

    learner.setTrainingMode()

    return wins / num_games


def train_gridgario_approx(
    num_games=5000,
    eval_interval=250,
    boardSize=20,
    foodCount=5
):

    learner = alg.ApproximateAgent()

    history = {
        "games": [],
        "weights": [],
        "avg_weight": [],
        "win_rate": []
    }

    for game_num in range(num_games):
        agar = prb.Agar(boardSize=boardSize, foodCount=foodCount)
            
        while not agar.isTerminal():
            previous_mass = agar.player_mass
            action = learner.getMove(
                agar
            )

            old_agar = copy.deepcopy(
                agar
            )

            agar.doMove(action)
            reward = 0

            if ( agar.player_mass > previous_mass ):
                reward += 1

            if agar.isTerminal():

                if (agar.getWinner() == 0):

                    reward += 10

                else:

                    reward -= 10

            learner.update(
                old_agar,
                action,
                reward,
                agar
            )

        learner.decayEpsilon()

        if (
            (game_num + 1)
            %
            eval_interval
            ==
            0
        ):

            win_rate = (
                evaluate_gridgario_approx(
                    learner,
                    200
                )
            )

            history["games"].append(
                game_num + 1
            )

            history["weights"].append(
                len(
                    learner.weights
                )
            )

            history["avg_weight"].append(
                learner.getAverageWeight()
            )

            history["win_rate"].append(
                win_rate
            )

            print(

                f"Games:{game_num+1} "

                f"Weights:{len(learner.weights)} "

                f"AvgW:{learner.getAverageWeight():.3f} "

                f"WinRate:{win_rate:.3f}"

            )

    return learner, history

def evaluate_gridgario_approx(
    learner,
    num_games=200,
    boardSize=20,
    foodCount=5
):

    learner.setEvaluationMode()

    old_epsilon = learner.epsilon

    learner.epsilon = 0

    wins = 0

    for _ in range(num_games):
        agar = prb.Agar(boardSize=boardSize, foodCount=foodCount)
        while not agar.isTerminal():
            action = learner.getMove(agar)
            agar.doMove(action)

        if (agar.getWinner() == 0):
            wins += 1

    learner.epsilon = old_epsilon

    learner.setTrainingMode()

    return wins / num_games


def train_pong_approx(
    num_games=5000,
    eval_interval=250,
    numBalls=1
):

    learner = alg.ApproximateAgent(
        alpha=0.01
    )

    history = {
        "games": [],
        "weights": [],
        "avg_weight": [],
        "win_rate": []
    }

    for game_num in range(num_games):

        pong = prb.Pong(numBalls=numBalls)

        while not pong.isTerminal():

            old_pong = copy.deepcopy(
                pong
            )

            action = learner.getMove(
                pong
            )

            enemy_action = (
                alg.RandomAgent()
                .getMove(pong)
            )

            pong.doMove(
                (
                    action,
                    enemy_action
                )
            )

            reward = 0

            if pong.isTerminal():

                if (
                    pong.getWinner()
                    ==
                    0
                ):

                    reward += 10

                else:

                    reward -= 10

            learner.update(

                old_pong,

                action,

                reward,

                pong

            )

        learner.decayEpsilon()

        if ((game_num + 1)%eval_interval==0):

            win_rate = (
                evaluate_pong_approx(
                    learner,
                    200
                )
            )

            history["games"].append(
                game_num + 1
            )

            history["weights"].append(
                len(
                    learner.weights
                )
            )

            history["avg_weight"].append(
                learner.getAverageWeight()
            )

            history["win_rate"].append(
                win_rate
            )

            print(

                f"Games:{game_num+1} "

                f"Weights:{len(learner.weights)} "

                f"AvgW:{learner.getAverageWeight():.3f} "

                f"WinRate:{win_rate:.3f}"

            )

    return learner, history

def evaluate_pong_approx(
    learner,
    num_games=200,
    numBalls=1
):

    learner.setEvaluationMode()

    old_epsilon = learner.epsilon

    learner.epsilon = 0

    wins = 0

    for _ in range(num_games):
  
        pong = prb.Pong(numBalls=numBalls)
        
        while not pong.isTerminal():

            action = learner.getMove(
                pong
            )

            enemy_action = (
                alg.RandomAgent()
                .getMove(pong)
            )

            pong.doMove(
                (
                    action,
                    enemy_action
                )
            )

        if pong.getWinner() == 0:

            wins += 1

    learner.epsilon = old_epsilon

    learner.setTrainingMode()

    return wins / num_games


def train_snake_approx(
    num_games=5000,
    eval_interval=250,
    boardSize=10
):

    learner = alg.ApproximateAgent(
        alpha=0.01
    )

    history = {
        "games": [],
        "weights": [],
        "avg_weight": [],
        "avg_score": [],
        "avg_lifetime": []
    }

    max_steps = 1000

    for game_num in range(num_games):

        snake = prb.Snake(
            width=boardSize,
            height=boardSize
        )

        previous_score = 0

        lifetime = 0

        while (
            not snake.isTerminal()
            and lifetime < max_steps
        ):

            old_snake = copy.deepcopy(
                snake
            )

            action = learner.getMove(
                snake
            )

            snake.doMove(action)

            lifetime += 1

            reward = 0

            # Food reward
            if snake.score > previous_score:

                reward += 10

                previous_score = snake.score

            # Death penalty
            if snake.isTerminal():

                reward -= 10

            learner.update(

                old_snake,

                action,

                reward,

                snake

            )

        learner.decayEpsilon()

        if ((game_num + 1)%eval_interval==0):

            avg_score, avg_lifetime = (
                evaluate_snake_approx(
                    learner,
                    200
                )
            )

            history["games"].append(
                game_num + 1
            )

            history["weights"].append(
                len(
                    learner.weights
                )
            )

            history["avg_weight"].append(
                learner.getAverageWeight()
            )

            history["avg_score"].append(
                avg_score
            )

            history["avg_lifetime"].append(
                avg_lifetime
            )

            print(

                f"Games:{game_num+1} "

                f"Weights:{len(learner.weights)} "

                f"AvgW:{learner.getAverageWeight():.3f} "

                f"Score:{avg_score:.2f} "

                f"Life:{avg_lifetime:.2f}"

            )

    return learner, history

def evaluate_snake_approx(
    learner,
    num_games=200,
    boardSize=10
):

    learner.setEvaluationMode()

    old_epsilon = learner.epsilon

    learner.epsilon = 0

    total_score = 0

    total_lifetime = 0

    max_steps = 1000

    for _ in range(num_games):

        snake = prb.Snake(
            width=boardSize,
            height=boardSize
        )

        lifetime = 0

        while (
            not snake.isTerminal()
            and lifetime < max_steps
        ):

            action = learner.getMove(
                snake
            )

            snake.doMove(action)

            lifetime += 1

        total_score += snake.score

        total_lifetime += lifetime

    learner.epsilon = old_epsilon

    learner.setTrainingMode()

    return (

        total_score / num_games,

        total_lifetime / num_games

    )

# FIGHT CLUB TIME!
def run_complexity_study():

    print(
        "\n===== COMPLEXITY STUDY =====\n"
    )

    #
    # PONG
    #

    pong_levels = [

        ("Pong-1Ball", 1),
        ("Pong-3Ball", 3),
        ("Pong-5Ball", 5)

    ]

    for label, balls in pong_levels:

        print(
            f"\n--- {label} ---\n"
        )

        learner, history = train_pong(
            num_games=3000,
            eval_interval=300,
            numBalls=balls
        )

        tabular_perf = sum(
            history["win_rate"]
        ) / len(
            history["win_rate"]
        )
        
        learner, history = train_pong_approx(
            num_games=3000,
            eval_interval=300,
            numBalls=balls
        )

        approx_perf = sum(
            history["win_rate"]
        ) / len(
            history["win_rate"]
        )

        print(
            f"Tabular={tabular_perf:.3f} "
            f"Approx={approx_perf:.3f}"
        )

    #
    # SNAKE
    #

    snake_levels = [

        ("Snake-10", 10),
        ("Snake-15", 15),
        ("Snake-20", 20)

    ]

    for label, size in snake_levels:

        print(
            f"\n--- {label} ---\n"
        )

        learner, history = train_snake(
            num_games=3000,
            eval_interval=300,
            boardSize=size
        )

        tabular_perf = (
            history["avg_score"][-1]
        )

        learner, history = train_snake_approx(
            num_games=3000,
            eval_interval=300,
            boardSize=size
        )

        approx_perf = (
            history["avg_score"][-1]
        )

        print(
            f"Tabular={tabular_perf:.2f} "
            f"Approx={approx_perf:.2f}"
        )
        
def run_gridgario_study():
    #
    # GRIDGARIO
    #

    agar_levels = [

        ("Agar-5Food", 5),
        ("Agar-10Food", 10),
        ("Agar-20Food", 20)

    ]

    for label, foods in agar_levels:

        print(
            f"\n--- {label} ---\n"
        )

        learner, history = train_gridgario(
            num_games=3000,
            eval_interval=300,
            foodCount=foods,
            boardSize=20
        )

        tabular_avg = sum(
            history["win_rate"]
        ) / len(
            history["win_rate"]
        )

        learner, history = train_gridgario_approx(
            num_games=3000,
            eval_interval=300,
            foodCount=foods,
            boardSize=20
        )

        approx_avg = sum(
            history["win_rate"]
        ) / len(
            history["win_rate"]
        )

        print(
            f"Tabular={tabular_avg:.3f} "
            f"Approx={approx_avg:.3f}"
        )

if __name__ == "__main__":

    if 0 in compsToRun:
        compare_random_agents()

    if 1 in compsToRun:
        print("\n===== TICTACTOE TRAINING! =====\n")
        learner, history = train_tictactoe(
            num_games=10000,
            eval_interval=500
        )

        print("\n===== TICTACTOE HISTORY =====\n")

        for g, s, q, w in zip(
            history["games"],
            history["states"],
            history["avg_q"],
            history["win_rate"]
        ):

            print(
                f"Games:{g:5d} "
                f"States:{s:5d} "
                f"AvgQ:{q:.3f} "
                f"Win%:{w:.3f}"
            )

    if 2 in compsToRun:
        print("\n===== SNAKE TRAINING! =====\n")
        learner, history = train_snake(
            num_games=5000,
            eval_interval=250
        )

        print("\n===== SNAKE HISTORY =====\n")

        for g, s, score, life in zip(
            history["games"],
            history["states"],
            history["avg_score"],
            history["avg_lifetime"]
        ):

            print(
                f"Games:{g:5d} "
                f"States:{s:5d} "
                f"Score:{score:.2f} "
                f"Life:{life:.2f}"
            )
    if 3 in compsToRun:
        print(
            "\n===== PONG TRAINING! =====\n"
        )
    
        learner, history = train_pong(
            num_games=5000,
            eval_interval=250
        )
    
        print(
            "\n===== PONG HISTORY =====\n"
        )
    
        for g, s, w in zip(
            history["games"],
            history["states"],
            history["win_rate"]
        ):
            print(
                f"Games:{g:5d} "
                f"States:{s:5d} "
                f"WinRate:{w:.3f}"
            )
            
    if 4 in compsToRun:
    
        print(
            "\n===== GRIDGARIO TRAINING! =====\n"
        )
    
        learner, history = train_gridgario(
            num_games=5000,
            eval_interval=250
        )
    
        print(
            "\n===== GRIDGARIO HISTORY =====\n"
        )
    
        for g, s, q, w in zip(
            history["games"],
            history["states"],
            history["avg_q"],
            history["win_rate"]
        ):
    
            print(
                f"Games:{g:5d} "
                f"States:{s:5d} "
                f"AvgQ:{q:.3f} "
                f"WinRate:{w:.3f}"
            )

    if 5 in compsToRun:
    
        print(
            "\n===== APPROX GRIDGARIO =====\n"
        )
    
        learner, history = (
            train_gridgario_approx(
                num_games=5000,
                eval_interval=250
            )
        )
    
        print(
            "\n===== APPROX HISTORY =====\n"
        )
    
        for g, w, aw, wr in zip(
    
            history["games"],
    
            history["weights"],
    
            history["avg_weight"],
    
            history["win_rate"]
    
        ):
    
            print(
    
                f"Games:{g:5d} "
    
                f"Weights:{w:5d} "
    
                f"AvgW:{aw:.3f} "
    
                f"WinRate:{wr:.3f}"
    
            )
    
    if 6 in compsToRun:
    
        print(
            "\n===== APPROX PONG =====\n"
        )
    
        learner, history = (
            train_pong_approx(
                num_games=5000,
                eval_interval=250
            )
        )
    
        print(
            "\n===== APPROX PONG HISTORY =====\n"
        )
    
        for g, w, aw, wr in zip(
    
            history["games"],
    
            history["weights"],
    
            history["avg_weight"],
    
            history["win_rate"]
    
        ):
    
            print(
    
                f"Games:{g:5d} "
    
                f"Weights:{w:5d} "
    
                f"AvgW:{aw:.3f} "
    
                f"WinRate:{wr:.3f}"
    
            )

    if 7 in compsToRun:
    
        print(
            "\n===== APPROX SNAKE =====\n"
        )
    
        learner, history = (
            train_snake_approx(
                num_games=5000,
                eval_interval=250
            )
        )
    
        print(
            "\n===== APPROX SNAKE HISTORY =====\n"
        )
    
        for g, w, aw, s, l in zip(
    
            history["games"],
    
            history["weights"],
    
            history["avg_weight"],
    
            history["avg_score"],
    
            history["avg_lifetime"]
    
        ):
    
            print(
    
                f"Games:{g:5d} "
    
                f"Weights:{w:5d} "
    
                f"AvgW:{aw:.3f} "
    
                f"Score:{s:.2f} "
    
                f"Life:{l:.2f}"
    
            )
    
    if 8 in compsToRun:
    
        run_complexity_study()
        
        
    if 9 in compsToRun:
    
        run_gridgario_study()
