# 2048 Game Implementation

A Python implementation of the 2048 puzzle game with AI suggestions.

![](sample-game.gif)

## Requirements

- Python 3.8 or higher
- No external dependencies required for core game
- Optional: `pytest` for running tests

## Installation

```bash
# No installation needed

# Optional: Install pytest for testing
pip install pytest
```

## Project Structure

```
2048-game/
├── game.py           # Main game implementation
├── test_game.py      # Unit tests
└── README.md         # Docs
```

## Usage




```bash
python game.py
```

### Controls

- `w` or `up` - Move tiles up
- `s` or `down` - Move tiles down
- `a` or `left` - Move tiles left
- `d` or `right` - Move tiles right
- `h` or `hint` - Get AI suggestion
- `c` or `commands` - Show the commands
- `n` or `new` - Start a new game
- `q` or `quit` - Quit the game



## Running Tests

Run all unit tests:

```bash
# Using pytest (recommended)
pytest test_game.py -v

# Using unittest
python -m unittest test_game.py

# Or run the test file directly
python test_game.py
```

## Architecture

### Class Structure

**Board**
- Manages the 4x4 game grid
- Handles tile movements and merging
- Provides board state queries (can_move, has_won)

**Game**
- Main game controller
- Manages game flow and status (playing/won/lost)
- Coordinates board operations

**AI**
- Evaluates board positions using heuristics
- Suggests optimal moves based on:
  - Empty cell count
  - High tile positioning
  - Board monotonicity
  - Current score

**Direction** (Enum)
- LEFT, RIGHT, UP, DOWN

**GameStatus** (Enum)
- PLAYING, WON, LOST

## Design Decisions

### 1. Board Representation
- Uses `None` for empty cells rather than 0

### 2. Move Implementation
- Implemented only `move_left()` with rotation
- All other directions use rotation + move_left + reverse rotation
- Reduces code duplication and potential bugs

### 3. AI Strategy
The AI uses a heuristic evaluation function that considers:
- **Empty cells**: More empty cells = more flexibility
- **Corner strategy**: Keeps highest tile in a corner
- **Monotonicity**: Prefers tiles arranged in descending order
- **Score**: Considers current game score

This approach is computationally efficient while providing good suggestions.


## Assumptions

1. **Initial tiles**: 2-8 random tiles with value 2 are placed at start
2. **New tiles**: 90% chance of 2, 10% chance of 4 after each move
3. **Win condition**: Reaching 2048 (customizable)
4. **Board size**: 4x4 (customizable in code)
5. **No undo**: Game doesn't support move undo (as per original)


## Author

José Illán Hernández  

Date: April 2026

---

