"""
2048 Game Implementation
An implementation of the 2048 puzzle game with AI suggestions.

Author: José Illán Hernández
"""

import random
import copy
from typing import List, Optional, Tuple
from enum import Enum
import os
import json
from urllib import request, error


SAVE_FILE = "savegame.json"


class Direction(Enum):
    """Enumeration for move directions."""
    LEFT = "left"
    RIGHT = "right"
    UP = "up"
    DOWN = "down"


class GameStatus(Enum):
    """Enumeration for game status."""
    PLAYING = "playing"
    WON = "won"
    LOST = "lost"


class Board:
    """
    Manages the 2048 game board state and operations.

    The board is represented as a 2D list where None represents empty cells.
    """

    def __init__(self, size: int = 4):
        """
        Initialize a new game board.

        Args:
            size: The size of the square board (default 4x4)
        """
        self.size = size
        self.grid: List[List[Optional[int]]] = [[None] * size for _ in range(size)]
        self.score = 0

    def initialize(self) -> None:
        """
        Initialize the board with random tiles.
        Adds 2-4 tiles with value 2 at random positions.
        """
        self.grid = [[None] * self.size for _ in range(self.size)]
        self.score = 0
        num_initial_tiles = random.randint(2, 8)

        for _ in range(num_initial_tiles):
            self.add_random_tile(only_twos = True)

    def to_dict(self) -> dict:
        return {
            "score": self.score,
            "size": self.size,
            "grid": self.grid,
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Board':
        board = cls(size=data["size"])
        board.grid = data["grid"]
        board.score = data["score"]
        return board

    def add_random_tile(self, only_twos: bool = False) -> bool:
        """
        Add a random tile (2 or 4) to an empty cell.

        Args:
            only_twos: Boolean flag to determine if fill with only twos or twos and fours

        Returns:
            True if a tile was added, False if board is full
        """
        empty_cells = [(i, j) for i in range(self.size)
                       for j in range(self.size)
                       if self.grid[i][j] is None]

        if not empty_cells:
            return False

        row, col = random.choice(empty_cells)
        if only_twos:
            self.grid[row][col] = 2
        else:
            self.grid[row][col] = 2 if random.random() < 0.9 else 4
        return True

    def _merge_row_left(self, row: List[Optional[int]]) -> Tuple[List[Optional[int]], int]:
        """
        Merge a single row to the left.

        Args:
            row: The row to merge

        Returns:
            Tuple of (merged_row, points_earned)
        """
        # Remove None values
        non_null = [cell for cell in row if cell is not None]
        merged = []
        points = 0
        i = 0

        # Merge adjacent equal tiles
        while i < len(non_null):
            if i + 1 < len(non_null) and non_null[i] == non_null[i + 1]:
                merged_value = non_null[i] * 2
                merged.append(merged_value)
                points += merged_value
                i += 2
            else:
                merged.append(non_null[i])
                i += 1

        # Pad with None to maintain size
        merged.extend([None] * (self.size - len(merged)))
        return merged, points

    def move_left(self) -> Tuple[bool, int]:
        """
        Move all tiles left and merge.

        Returns:
            Tuple of (board_changed, points_earned)
        """
        new_grid = []
        total_points = 0
        changed = False

        for row in self.grid:
            merged_row, points = self._merge_row_left(row)
            new_grid.append(merged_row)
            total_points += points
            if merged_row != row:
                changed = True

        if changed:
            self.grid = new_grid
            self.score += total_points

        return changed, total_points

    def move_right(self) -> Tuple[bool, int]:
        """Move all tiles right and merge."""
        self._rotate_180()
        changed, points = self.move_left()
        self._rotate_180()
        return changed, points

    def move_down(self) -> Tuple[bool, int]:
        """Move all tiles down and merge."""
        self._rotate_clockwise()
        changed, points = self.move_left()
        self._rotate_counterclockwise()
        return changed, points

    def move_up(self) -> Tuple[bool, int]:
        """Move all tiles up and merge."""
        self._rotate_counterclockwise()
        changed, points = self.move_left()
        self._rotate_clockwise()
        return changed, points

    def _rotate_clockwise(self) -> None:
        """Rotate the grid 90 degrees clockwise."""
        self.grid = [[self.grid[self.size - 1 - j][i]
                      for j in range(self.size)]
                     for i in range(self.size)]

    def _rotate_counterclockwise(self) -> None:
        """Rotate the grid 90 degrees counterclockwise."""
        self.grid = [[self.grid[j][self.size - 1 - i]
                      for j in range(self.size)]
                     for i in range(self.size)]

    def _rotate_180(self) -> None:
        """Rotate the grid 180 degrees."""
        self.grid = [[self.grid[self.size - 1 - i][self.size - 1 - j]
                      for j in range(self.size)]
                     for i in range(self.size)]

    def can_move(self) -> bool:
        """
        Check if any move is possible.

        Returns:
            True if at least one move is possible
        """
        # Check for empty cells
        for row in self.grid:
            if None in row:
                return True

        # Check for adjacent equal tiles
        for i in range(self.size):
            for j in range(self.size):
                if j < self.size - 1 and self.grid[i][j] == self.grid[i][j + 1]:
                    return True
                if i < self.size - 1 and self.grid[i][j] == self.grid[i + 1][j]:
                    return True

        return False

    def has_won(self, target: int = 2048) -> bool:
        """
        Check if the target tile has been reached.

        Args:
            target: The winning tile value (default 2048)

        Returns:
            True if target tile exists on board
        """
        return any(target in row for row in self.grid)

    def clone(self) -> 'Board':
        """Create a deep copy of the board."""
        new_board = Board(self.size)
        new_board.grid = copy.deepcopy(self.grid)
        new_board.score = self.score
        return new_board

    def __str__(self) -> str:
        """String representation of the board."""
        lines = []
        for row in self.grid:
            formatted_row = [str(cell if cell else '.').rjust(5) for cell in row]
            lines.append(''.join(formatted_row))
        return '\n'.join(lines)


class AI:
    """
    AI player for suggesting optimal moves.

    Uses a heuristic-based approach to evaluate board states:
    - Prioritizes keeping high values in corners
    - Maximizes empty cells
    - Considers monotonicity
    """

    @staticmethod
    def evaluate_board(board: Board) -> float:
        """
        Evaluate the quality of a board state.

        Higher scores indicate better board positions.

        Args:
            board: The board to evaluate

        Returns:
            A numerical score representing board quality
        """
        score = 0.0

        # Count empty cells (more is better)
        empty_cells = sum(row.count(None) for row in board.grid)
        score += empty_cells * 100

        # Reward high values in corners
        corners = [
            board.grid[0][0],
            board.grid[0][board.size - 1],
            board.grid[board.size - 1][0],
            board.grid[board.size - 1][board.size - 1]
        ]
        max_tile = max((cell for row in board.grid for cell in row if cell), default=0)

        for corner in corners:
            if corner == max_tile:
                score += max_tile * 10

        # Reward monotonicity (tiles decreasing in one direction)
        for i in range(board.size):
            for j in range(board.size - 1):
                if board.grid[i][j] and board.grid[i][j + 1]:
                    if board.grid[i][j] > board.grid[i][j + 1]:
                        score += board.grid[i][j] - board.grid[i][j + 1]

        # Add current score
        score += board.score

        return score

    @staticmethod
    def suggest_move(board: Board) -> Optional[Direction]:
        """
        Suggest the best move for the current board state.

        Args:
            board: The current game board

        Returns:
            The suggested direction, or None if no moves possible
        """
        best_move = None
        best_score = float('-inf')

        for direction in Direction:
            test_board = board.clone()

            # Try the move
            if direction == Direction.LEFT:
                changed, _ = test_board.move_left()
            elif direction == Direction.RIGHT:
                changed, _ = test_board.move_right()
            elif direction == Direction.UP:
                changed, _ = test_board.move_up()
            else:  # DOWN
                changed, _ = test_board.move_down()

            if not changed:
                continue

            # Evaluate the resulting board
            eval_score = AI.evaluate_board(test_board)

            if eval_score > best_score:
                best_score = eval_score
                best_move = direction

        return best_move


class ClaudeHintProvider:
    @staticmethod
    def suggest_move(board: Board) -> Optional[Direction]:
        prompt = {
            "board": board.grid,
            "score": board.score,
            "valid_moves": [d.value for d in Direction]
        }

        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            return None

        body = {
            "model": "claude-3-5-sonnet-latest",
            "max_tokens": 20,
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "You are helping in a 2048 game. "
                        "Given this board state, respond with exactly one word: "
                        "left, right, up, down or None "
                        "respond None only in the case where no movents are possible "
                        f"State: {json.dumps(prompt)}"
                    )
                }
            ]
        }

        req = request.Request(
            "https://api.anthropic.com/v1/messages",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01"
            },
            method="POST"
        )

        try:
            with request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                text = data["content"][0]["text"].strip().lower()

            for d in Direction:
                if text == d.value:
                    return d
        except (error.HTTPError, error.URLError, json.JSONDecodeError, KeyError, IndexError):
            return None
        return None


class Game:
    """
    Main game controller for 2048.

    Manages game state, user interaction, and game flow.
    """

    def __init__(self, size: int = 4, win_target: int = 2048, hint_provider: str = "heuristic"):
        """
        Initialize a new game.

        Args:
            size: Board size (default 4x4)
            win_target: Tile value needed to win (default 2048)
        """
        self.board = Board(size)
        self.win_target = win_target
        self.status = GameStatus.PLAYING
        self.ai = AI()
        self.hint_provider = hint_provider

    def to_dict(self) -> dict:
        return {
            "board": self.board.to_dict(),
            "win_target": self.win_target,
            "status": self.status.value,
            "hint_provider": self.hint_provider,
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Game':
        game = cls(
            size=data["board"]["size"],
            win_target=data["win_target"],
            hint_provider=data.get("hint_provider", "heuristic")
        )
        game.board = Board.from_dict(data["board"])
        game.status = GameStatus(data["status"])
        return game

    def save_to_file(self, path: str = SAVE_FILE) -> None:
        """Save game to file."""
        with open(path, "w", encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load_from_file(cls, path: str = SAVE_FILE) -> 'Game':
        """Load game from file."""
        with open(path, "r", encoding='utf-8') as f:
            data = json.load(f)
        return cls.from_dict(data)

    @classmethod
    def load_or_create(cls, path: str = SAVE_FILE, **kwargs) -> 'Game':
        if os.path.exists(path):
            print("\n---> LOADING LAST GAME!!")
            return cls.load_from_file(path)
        game = cls(**kwargs)
        game.start()
        game.save_to_file()
        return game


    def start(self) -> None:
        """Start a new game."""
        self.board.initialize()
        self.status = GameStatus.PLAYING

    def move(self, direction: Direction) -> bool:
        """
        Execute a move in the specified direction.

        Args:
            direction: The direction to move

        Returns:
            True if the move was valid and changed the board
        """
        if self.status != GameStatus.PLAYING:
            return False

        # Execute move based on direction
        move_map = {
            Direction.LEFT: self.board.move_left,
            Direction.RIGHT: self.board.move_right,
            Direction.UP: self.board.move_up,
            Direction.DOWN: self.board.move_down
        }

        changed, _ = move_map[direction]()

        if changed:
            self.save_to_file()
            # Add new tile after successful move
            self.board.add_random_tile()

            # Check game status
            if self.board.has_won(self.win_target):
                self.status = GameStatus.WON
            elif not self.board.can_move():
                self.status = GameStatus.LOST

        return changed

    def get_ai_suggestion(self) -> Optional[Direction]:
        """
        Get AI suggestion for the best move.

        Returns:
            Suggested direction or None if no moves available
        """
        if self.hint_provider == "claude":
            suggestion = ClaudeHintProvider.suggest_move(self.board)
            if suggestion is not None:
                return suggestion
        return self.ai.suggest_move(self.board)

    def __str__(self) -> str:
        """String representation of the game state."""
        return f"Score: {self.board.score}\nStatus: {self.status.value}\n\n{self.board}"


def play_cli():
    """Command-line interface for playing 2048."""
    def print_commands():
        """Print the available commands."""
        print("=" * 50)
        print("\nCommands:")
        print("  w/up           - Move up")
        print("  s/down         - Move down")
        print("  a/left         - Move left")
        print("  d/right        - Move right")
        print("  h/hint         - Get AI suggestion")
        print("  c/commands     - Show the commands")
        print("  n/new          - Start new game")
        print("  q/quit         - Quit game")
        print("=" * 50)

    print("=" * 50)
    print("Welcome to 2048!")
    print_commands()

    # If hint provider is not provided, uses Heuristic by default.
    # game = Game(hint_provider="claude")
    # game.start()
    game = Game.load_or_create()

    command_map = {
        'w': Direction.UP, 'up': Direction.UP,
        's': Direction.DOWN, 'down': Direction.DOWN,
        'a': Direction.LEFT, 'left': Direction.LEFT,
        'd': Direction.RIGHT, 'right': Direction.RIGHT
    }

    while True:
        print(f"\n{game}\n")

        if game.status != GameStatus.PLAYING:
            if game.status == GameStatus.WON:
                print("CONGRATULATIONS! You reached 2048!")
            else:
                print("GAME OVER! No more moves available.")

            play_again = input("\nPlay again? (y/n): ").lower()
            if play_again == 'y':
                game = Game()
                game.start()
                continue
            else:
                break

        command = input("Enter command: ").lower().strip()

        if command in ['q', 'quit']:
            print("Sad to see you going. It was too difficult for you? ;)")
            break
        elif command in ['c', 'commands']:
            print_commands()
        elif command in ['n', 'new']:
            game = Game()
            game.start()
            print("New game started!")
        elif command in ['h', 'hint']:
            suggestion = game.get_ai_suggestion()
            if suggestion:
                print(f"AI suggests: {suggestion.value.upper()}")
            else:
                print("No moves available!")
        elif command in command_map:
            direction = command_map[command]
            if not game.move(direction):
                print("Invalid move! Try another direction.")
        else:
            print("Invalid command! Try again.")


if __name__ == "__main__":
    play_cli()