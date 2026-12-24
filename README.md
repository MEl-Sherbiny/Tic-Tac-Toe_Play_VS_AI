# Tic-Tac-Toe_Play_VS_AI
Tic-Tac-Toe game where you play vs AI. The AI uses adversarial search, with Minimax and Alpha-Beta Pruning, and offers Easy, Medium, and Hard difficulty levels. The interface shows the AI's move, decision time, states explored, and pruned branches, so you can compare how the two algorithms behave.

# The Game !

A Tic-Tac-Toe (XO) game against the computer, written in Python with a Tkinter GUI. It is designed to show how a game AI searches for its moves, and lets you compare two search algorithms: **Minimax** and **Alpha-Beta Pruning**.

---

## Game Rules

- You play as **X**. The AI plays as **O**.
- X always moves first.
- The first player to complete a row, column, or diagonal wins. If the board fills up with no winner, the round is a draw.

---

## How the Board Is Stored

The board is a Python `list` of 9 cells, indexed 0 to 8:

```
0 | 1 | 2
---------
3 | 4 | 5
---------
6 | 7 | 8
```

Each cell holds `""` (empty), `"X"`, or `"O"`.

The constant `WIN_LINES` lists the 8 possible winning lines: 3 rows, 3 columns, and 2 diagonals.

---

## How a Winner Is Detected

`winner_of(board)` checks each of the 8 winning lines. If all three cells in a line are non-empty and identical, it returns that symbol. If no line is complete and the board is full, it returns `"tie"`. Otherwise it returns `None` (the game is still running).

`winning_line(board)` does the same check but returns the winning line itself, so the GUI can highlight it.

---

## The AI: Adversarial Search

The AI builds a **game tree**: each node is a board state, and each branch is a legal move. It assumes the opponent will play the best possible move and chooses the move that gives it the best guaranteed outcome.

### Minimax

- `minimax()` explores every legal move recursively until it reaches a terminal state (win, loss, or draw) or the depth limit.
- On the AI's turn it picks the **highest** score (maximizing). On the human's turn it assumes the human picks the **lowest** score (minimizing).
- Without optimizations, it visits every node in the tree, which makes it slow at full depth.

### Alpha-Beta Pruning

- Same logic as Minimax, with two extra bounds:
  - `alpha`: the best score the AI can already guarantee.
  - `beta`: the best score the human can already guarantee.
- When `beta <= alpha`, the remaining siblings cannot change the outcome, so the search **prunes** (skips) them.
- The chosen move is the same as Minimax, but far fewer states are explored.

### Terminal Scores

`terminal_score()` assigns values to finished games:

| Outcome | Score |
|---|---|
| AI wins | `10 - depth` |
| Human wins | `depth - 10` |
| Draw | `0` |

Winning sooner is worth more than winning later, and losing later is better than losing sooner. This makes the AI take the fastest win and delay an unavoidable loss.

### Heuristic Evaluation

When the search reaches the depth limit before the game ends, `heuristic()` estimates the board value:

- It looks at each of the 8 winning lines.
- A line containing only AI symbols scores `+1` for one symbol and `+10` for two.
- A line containing only human symbols scores `-1` for one symbol and `-10` for two.
- Mixed lines score `0`, since neither side can win on them.

---

## Difficulty Levels

| Level | Behavior |
|---|---|
| **Easy** | Picks a random empty cell. No search. |
| **Medium** | Searches to depth 2, then uses the heuristic. |
| **Hard** | Searches the full game tree to the end (no depth limit). |

The `DEPTH_LIMIT` dictionary controls this:

```python
DEPTH_LIMIT = {"Medium": 2, "Hard": None}
```

---

## The "AI Analysis" Panel

| Field | Meaning |
|---|---|
| **AI move** | The cell the AI chose, as row and column. |
| **Decision time** | How long the AI spent thinking, in milliseconds, measured with `time.perf_counter()`. |
| **States explored** | How many nodes the search visited. |
| **Pruned branches** | How many cutoffs Alpha-Beta made. |

Notes:
- With **Minimax**, pruning does not happen, so the field shows `n/a (Minimax)`.
- On **Easy**, no search runs, so the field shows `n/a (random)` and the time and state counts are zero.
- The stats reset at the start of each AI turn.

---

## Minimax vs Alpha-Beta at a Glance

| | Minimax | Alpha-Beta |
|---|---|---|
| Chosen move | Same | Same |
| States explored | More | Fewer |
| Decision time | Slower | Faster |
| Approximate complexity | O(b^d) | Best case O(b^(d/2)) |

(`b` is the branching factor, the number of moves per turn; `d` is the search depth.)

Try playing on **Hard**, switching between the two algorithms, and comparing the "States explored" and "Decision time" values.

---

## Code Structure

- `winner_of` and `winning_line`: win detection.
- `AISearcher`: contains Minimax, Alpha-Beta, and the statistics.
  - `choose_move`: entry point. Resets the stats and measures time.
  - `minimax` / `alphabeta`: the search itself.
  - `terminal_score` / `heuristic`: evaluation.
- `TicTacToeApp`: the GUI and game flow.
  - `on_cell_click`: records the human move, then schedules the AI turn 350 ms later so it feels like it is thinking.
  - `ai_turn`: chooses a move based on difficulty and updates the stats.
  - `check_round_end`: detects the end of a round and updates the score.

---

## Implementation Notes

- The AI turn is delayed with `root.after(350, ...)` so the interaction feels natural.
- While the AI is thinking, board buttons ignore clicks. The `ai_job` variable acts as a lock.
- **New Round** cancels any pending AI move before starting a fresh round.

---


## How to Run The Game ? 
in Linux and MacOS make sure that you have Python & tkinter for the UI<br>
### Step 1<br>
**Linux / Ubuntu - Debian**
```bash 
python3 -c "import tkinter; print(tkinter.TkVersion)"
```
if the output was "No module named 'tkinter'" go to step 2 if ypu have tkinter go to step 3<br>
<br>
### Step 2 <br>
Download tkinter
**Linux / Ubuntu - Debian**
```bash 
python3 -c "import tkinter; print(tkinter.TkVersion)"
```
---
### Step 3 <br>
Run these commands from inside the project folder, where `tic-tac-toe.py` is located. and Have Fun !!
**Linux / macOS**
```bash
python3 tic-tac-toe.py
```
