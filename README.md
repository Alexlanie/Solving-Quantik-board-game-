# Solving Quantik (Board Game)

In this repository, I explain how to solve the abstract strategy board game **Quantik** and provide a simple Python program to find the best move from any given position.

## Overview

The main file of this repository is **`easy_quantik_solve.py`**, which uses a precomputed database (`solve.db`) to solve a Quantik position.

## Setup

1. Download the **`solve.db`** database from this repository.
2. Place `solve.db` in the **same folder** as `easy_quantik_solve.py`.
3. Run `easy_quantik_solve.py` (or import the `solution` function into your own script).

## Usage

To find the best move for a given position, call `solution(board, player)`:

- **`player`**: A one-letter string: `'W'` for White or `'B'` for Black.
- **`board`**: A `4×4` list of lists representing the grid. Empty squares are `'00'`. Replace occupied squares with the piece code followed by the player code:
  - **Pieces**: `'K'` (Cube), `'C'` (Cylinder), `'S'` (Sphere), `'P'` (Pyramid)
  - **Players**: `'W'` (White), `'B'` (Black)

Example of an empty board:

```python
board = [
    ["00", "00", "00", "00"],
    ["00", "00", "00", "00"],
    ["00", "00", "00", "00"],
    ["00", "00", "00", "00"],
]

move = solution(board, "W")
