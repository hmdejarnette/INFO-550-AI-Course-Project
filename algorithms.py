'''
This file will contain implementations of each algorithm/agent type.
'''
import random

class RandomAgent:
  def __str__(self):
    return "Random Agent"
  def getMove(self, problem):
    moves = problem.getLegalMoves()
    return moves[random.randrange(len(moves))]
  
class SnakeRandomAgent:
    def __str__(self):
      return "Snake Random Agent"
    def getMove(self, problem):
      moves = problem.getLegalMoves()
      return moves[random.randrange(len(moves))]


class TabularAgent:

    def __init__(
        self,
        alpha=0.1,
        gamma=0.95,
        epsilon=0.4
    ):

        self.qTable = {}

        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.learningEnabled = True

    def __str__(self):
        return "Tabular Q Agent"

    def getState(self, problem):
        return problem.getDiscreteFeatures()

    def initializeState(self, problem):
        state = self.getState(problem)

        if state not in self.qTable:

            self.qTable[state] = {}

            for move in problem.getLegalMoves():

                self.qTable[state][move] = 0.0

        return state

    def getMove(self, problem):
        state = self.initializeState(problem)
        legal_moves = problem.getLegalMoves()

        # Exploration
        if random.random() < self.epsilon:
            return random.choice(legal_moves)

        # Exploitation
        best_move = legal_moves[0]
        best_value = self.qTable[state][best_move]

        for move in legal_moves:
            if self.qTable[state][move] > best_value:
                best_move = move
                best_value = self.qTable[state][move]

        return best_move

    def update(
        self,
        state,
        action,
        next_state,
        reward,
        next_legal_moves
    ):

        if not self.learningEnabled:
            return

        if next_state not in self.qTable:
            self.qTable[next_state] = {}

            for move in next_legal_moves:

                self.qTable[next_state][move] = 0.0

        current_q = self.qTable[state][action]

        if len(next_legal_moves) > 0:
            max_future_q = max(
                self.qTable[next_state].values()
            )

        else:
            max_future_q = 0.0

        updated_q = current_q + self.alpha * (
            reward +
            self.gamma * max_future_q -
            current_q
        )

        self.qTable[state][action] = updated_q

    def setTrainingMode(self):
        self.learningEnabled = True

    def setEvaluationMode(self):
        self.learningEnabled = False

    def decayEpsilon(
        self,
        decayRate=0.9995,
        minimum=0.01
    ):

        self.epsilon = max(
            minimum,
            self.epsilon * decayRate
        )

    def getTableSize(self):
        return len(self.qTable)

    def getAverageQ(self):
        total = 0
        count = 0

        for state in self.qTable:

            for action in self.qTable[state]:

                total += self.qTable[state][action]
                count += 1

        if count == 0:
            return 0

        return total / count


# Human-readable names for approximate
# feature reporting.

GRIDGARIO_FEATURE_MAP = {

    0: "FoodDirection",
    1: "EnemyDirection",
    2: "EnemyDistance",
    3: "MassRelation",
    4: "RowQuadrant",
    5: "ColumnQuadrant"

}

PONG_FEATURE_MAP = {

    0: "BallDirection",
    1: "HorizontalDirection",
    2: "VerticalDirection",
    3: "DistanceBucket",
    4: "PaddleBucket"

}


class ApproximateAgent:

    def __init__(
        self,
        alpha=0.01,
        gamma=0.95,
        epsilon=0.1
    ):

        self.weights = {}

        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon

        self.learningEnabled = True

    def __str__(self):

        return "Approximate Q Agent"

    def setTrainingMode(self):

        self.learningEnabled = True

    def setEvaluationMode(self):

        self.learningEnabled = False

    def decayEpsilon(
        self,
        decayRate=0.9995,
        minimum=0.01
    ):

        self.epsilon = max(
            minimum,
            self.epsilon * decayRate
        )
        
    def getFeatures(
        self,
        problem,
        action
    ):
    
        state = problem.getDiscreteFeatures()
    
        features = {}
    
        #
        # Bias
        #
    
        features["bias"] = 1
    
        #
        # Individual feature terms
        #
    
        for i, value in enumerate(state):
    
            features[
                f"f{i}_{value}_a_{action}"
            ] = 1
    
        #
        # Pairwise interaction terms
        #
    
        for i in range(len(state)):
    
            for j in range(i + 1, len(state)):
    
                features[
                    f"f{i}_{state[i]}_"
                    f"f{j}_{state[j]}_"
                    f"a_{action}"
                ] = 1
    
        return features
  
    def getQValue(
        self,
        problem,
        action
    ):

        features = self.getFeatures(
            problem,
            action
        )

        q = 0

        for feature in features:

            if feature not in self.weights:

                self.weights[feature] = 0

            q += (
                self.weights[feature]
                *
                features[feature]
            )

        return q

    def getMove(self, problem):

        legal_moves = problem.getLegalMoves()

        if (
            random.random()
            <
            self.epsilon
        ):

            return random.choice(
                legal_moves
            )

        best_move = legal_moves[0]

        best_q = self.getQValue(
            problem,
            best_move
        )

        for move in legal_moves:

            q = self.getQValue(
                problem,
                move
            )

            if q > best_q:

                best_q = q

                best_move = move

        return best_move

    def update(
        self,
        problem,
        action,
        reward,
        next_problem
    ):

        if not self.learningEnabled:

            return

        current_q = self.getQValue(
            problem,
            action
        )

        future_q = 0

        if not next_problem.isTerminal():

            future_q = max(

                self.getQValue(
                    next_problem,
                    move
                )

                for move in
                next_problem.getLegalMoves()

            )

        difference = (reward + self.gamma * future_q - current_q)

        features = self.getFeatures(
            problem,
            action
        )

        for feature in features:
            if feature not in self.weights:
                self.weights[feature] = 0

            self.weights[feature] += (self.alpha * difference * features[feature])

    def getAverageWeight(self):
        if len(self.weights) == 0:

            return 0

        return sum( self.weights.values() ) / len(self.weights)

    def showWeights( self, featureMap=None):
    
        for feature, weight in sorted( self.weights.items() ):
    
            readable = feature
    
            if featureMap is not None:
    
                for idx, name in \
                    featureMap.items():
    
                    readable = readable.replace(
                        f"f{idx}_",
                        f"{name}_"
                    )
    
            print(
                f"{readable}: "
                f"{weight:.3f}"
            )

    def showFeatureImportance(
        self,
        featureMap
    ):
    
        importance = {}
    
        for feature, weight in self.weights.items():
    
            if feature == "bias":
    
                importance["Bias"] = (
                    importance.get("Bias", 0)
                    +
                    abs(weight)
                )
    
                continue
    
            tokens = []
    
            for idx, name in featureMap.items():
    
                if f"f{idx}_" in feature:
    
                    tokens.append(name)
    
            if len(tokens) == 0:
                continue
    
            key = " × ".join(
                sorted(tokens)
            )
    
            importance[key] = (
                importance.get(key, 0)
                +
                abs(weight)
            )
    
        print(
            "\n===== FEATURE IMPORTANCE =====\n"
        )
    
        for name, value in sorted(
            importance.items(),
            key=lambda x: x[1],
            reverse=True
        ):
    
            print(
                f"{name:<40}"
                f"{value:.3f}"
            )
