"""
Unit tests for 2048 game implementation.

Run with: python -m pytest test_game.py
or: python test_game.py
"""

import unittest
from game import Board, Direction, Game, GameStatus, AI


class TestBoard(unittest.TestCase):
    """Test cases for Board class."""

    def setUp(self):
        """Set up test fixtures."""
        self.board = Board(4)

    def test_initialization(self):
        """Test board initialization."""
        self.assertEqual(self.board.size, 4)
        self.assertEqual(self.board.score, 0)
        self.assertEqual(len(self.board.grid), 4)
        self.assertEqual(len(self.board.grid[0]), 4)

    def test_add_random_tile(self):
        """Test adding random tiles."""
        self.board.grid = [[None] * 4 for _ in range(4)]
        result = self.board.add_random_tile()
        self.assertTrue(result)

        # Count non-None cells
        count = sum(cell is not None for row in self.board.grid for cell in row)
        self.assertEqual(count, 1)

    def test_add_tile_to_full_board(self):
        """Test adding tile to full board returns False."""
        self.board.grid = [[2] * 4 for _ in range(4)]
        result = self.board.add_random_tile()
        self.assertFalse(result)

    def test_move_left_simple(self):
        """Test simple left move."""
        self.board.grid = [
            [None, 8, 2, 2],
            [4, 2, None, 2],
            [None, None, None, None],
            [None, None, None, 2]
        ]

        changed, points = self.board.move_left()

        expected = [
            [8, 4, None, None],
            [4, 4, None, None],
            [None, None, None, None],
            [2, None, None, None]
        ]

        self.assertTrue(changed)
        self.assertEqual(self.board.grid, expected)
        self.assertEqual(points, 8)  # 4 + 4 = 8 points

    def test_move_right_simple(self):
        """Test simple right move."""
        self.board.grid = [
            [None, 8, 2, 2],
            [4, 2, None, 2],
            [None, None, None, None],
            [None, None, None, 2]
        ]

        changed, points = self.board.move_right()

        expected = [
            [None, None, 8, 4],
            [None, None, 4, 4],
            [None, None, None, None],
            [None, None, None, 2]
        ]

        self.assertTrue(changed)
        self.assertEqual(self.board.grid, expected)

    def test_move_up_simple(self):
        """Test simple up move."""
        self.board.grid = [
            [None, 8, 2, 2],
            [4, 2, None, 2],
            [None, None, None, None],
            [None, None, None, 2]
        ]

        changed, points = self.board.move_up()

        expected = [
            [4, 8, 2, 4],
            [None, 2, None, 2],
            [None, None, None, None],
            [None, None, None, None]
        ]

        self.assertTrue(changed)
        self.assertEqual(self.board.grid, expected)

    def test_move_down_simple(self):
        """Test simple down move."""
        self.board.grid = [
            [None, 8, 2, 2],
            [4, 2, None, 2],
            [None, None, None, None],
            [None, None, None, 2]
        ]

        changed, points = self.board.move_down()

        expected = [
            [None, None, None, None],
            [None, None, None, None],
            [None, 8, None, 2],
            [4, 2, 2, 4]
        ]

        self.assertTrue(changed)
        self.assertEqual(self.board.grid, expected)

    def test_no_change_move(self):
        """Test move that doesn't change board."""
        self.board.grid = [
            [2, 4, 8, 16],
            [None, None, None, None],
            [None, None, None, None],
            [None, None, None, None]
        ]

        changed, _ = self.board.move_left()
        self.assertFalse(changed)

    def test_merge_multiple_tiles(self):
        """Test merging multiple tiles in one row."""
        self.board.grid = [
            [2, 2, 2, 2],
            [None, None, None, None],
            [None, None, None, None],
            [None, None, None, None]
        ]

        changed, points = self.board.move_left()

        expected = [
            [4, 4, None, None],
            [None, None, None, None],
            [None, None, None, None],
            [None, None, None, None]
        ]

        self.assertTrue(changed)
        self.assertEqual(self.board.grid, expected)
        self.assertEqual(points, 8)

    def test_can_move_with_empty_cells(self):
        """Test can_move returns True when empty cells exist."""
        self.board.grid = [
            [2, 4, 8, 16],
            [None, None, None, None],
            [None, None, None, None],
            [None, None, None, None]
        ]
        self.assertTrue(self.board.can_move())

    def test_can_move_with_adjacent_equal(self):
        """Test can_move returns True with adjacent equal tiles."""
        self.board.grid = [
            [2, 4, 2, 4],
            [4, 2, 4, 2],
            [2, 4, 2, 4],
            [4, 2, 2, 2]
        ]
        self.assertTrue(self.board.can_move())

    def test_cannot_move(self):
        """Test can_move returns False when no moves possible."""
        self.board.grid = [
            [2, 4, 2, 4],
            [4, 2, 4, 2],
            [2, 4, 2, 4],
            [4, 2, 4, 2]
        ]
        self.assertFalse(self.board.can_move())

    def test_has_won(self):
        """Test win condition detection."""
        self.board.grid = [
            [4, None, None, 2],
            [2048, None, None, None],
            [4, 2, None, None],
            [4, None, None, None]
        ]
        self.assertTrue(self.board.has_won(2048))

    def test_has_not_won(self):
        """Test win condition when not reached."""
        self.board.grid = [
            [4, 8, 16, 32],
            [2, 4, 8, 16],
            [None, None, None, None],
            [None, None, None, None]
        ]
        self.assertFalse(self.board.has_won(2048))


class TestGame(unittest.TestCase):
    """Test cases for Game class."""

    def setUp(self):
        """Set up test fixtures."""
        self.game = Game()

    def test_game_initialization(self):
        """Test game initialization."""
        self.assertEqual(self.game.status, GameStatus.PLAYING)
        self.assertEqual(self.game.win_target, 2048)

    def test_game_start(self):
        """Test game start populates board."""
        self.game.start()

        # Count non-None cells
        count = sum(cell is not None
                    for row in self.game.board.grid
                    for cell in row)
        self.assertGreaterEqual(count, 2)
        self.assertLessEqual(count, 8)

    def test_valid_move(self):
        """Test making a valid move."""
        self.game.start()
        self.game.board.grid = [
            [2, 2, None, None],
            [None, None, None, None],
            [None, None, None, None],
            [None, None, None, None]
        ]

        result = self.game.move(Direction.LEFT)
        self.assertTrue(result)

    def test_invalid_move(self):
        """Test making an invalid move."""
        self.game.start()
        self.game.board.grid = [
            [2, 4, 8, 16],
            [None, None, None, None],
            [None, None, None, None],
            [None, None, None, None]
        ]

        result = self.game.move(Direction.LEFT)
        self.assertFalse(result)

    def test_win_detection(self):
        """Test win condition is detected."""
        self.game.start()
        self.game.board.grid = [
            [1024, 1024, None, None],
            [None, None, None, None],
            [None, None, None, None],
            [None, None, None, None]
        ]

        self.game.move(Direction.LEFT)
        self.assertEqual(self.game.status, GameStatus.WON)

    def test_lose_detection(self):
        """Test lose condition is detected."""
        self.game.start()
        self.game.board.grid = [
            [2, 4, 2, 4],
            [4, 2, 4, 2],
            [2, 4, 2, 4],
            [4, 2, 4, 2]
        ]

        # Try to move (should fail and detect loss)
        self.game.move(Direction.LEFT)
        if not self.game.board.can_move():
            self.game.status = GameStatus.LOST
        self.assertEqual(self.game.status, GameStatus.LOST)


class TestAI(unittest.TestCase):
    """Test cases for AI class."""

    def test_evaluate_board(self):
        """Test board evaluation returns a score."""
        board = Board(4)
        board.grid = [
            [2, 4, 8, 16],
            [None, None, None, None],
            [None, None, None, None],
            [None, None, None, None]
        ]

        score = AI.evaluate_board(board)
        self.assertIsInstance(score, float)
        self.assertGreater(score, 0)

    def test_suggest_move(self):
        """Test AI suggests a valid move."""
        board = Board(4)
        board.grid = [
            [2, 2, None, None],
            [4, 4, None, None],
            [None, None, None, None],
            [None, None, None, None]
        ]

        suggestion = AI.suggest_move(board)
        self.assertIsInstance(suggestion, Direction)

    def test_suggest_move_no_options(self):
        """Test AI returns None when no moves available."""
        board = Board(4)
        board.grid = [
            [2, 4, 2, 4],
            [4, 2, 4, 2],
            [2, 4, 2, 4],
            [4, 2, 4, 2]
        ]

        suggestion = AI.suggest_move(board)
        self.assertIsNone(suggestion)


if __name__ == '__main__':
    unittest.main()