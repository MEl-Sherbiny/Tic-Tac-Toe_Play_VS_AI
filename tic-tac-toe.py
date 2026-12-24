import random
import time
import tkinter as tk

# ---------------- Constants ----------------
EMPTY = ""
HUMAN = "X"
AI = "O"
TIE = "tie"

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
    (0, 4, 8), (2, 4, 6),              # diagonals
]

ALGORITHMS = ["Minimax", "Alpha-Beta Pruning"]
DIFFICULTIES = ["Easy", "Medium", "Hard"]

# Search depth limit per difficulty (None = search the full game tree).
# Easy does not search at all: it plays a random legal move.
DEPTH_LIMIT = {"Medium": 2, "Hard": None}


def opponent(player):
    return HUMAN if player == AI else AI


def winner_of(board):
    """Return 'X', 'O', 'tie', or None if the game is still running."""
    for a, b, c in WIN_LINES:
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return board[a]
    if EMPTY not in board:
        return TIE
    return None


def winning_line(board):
    for line in WIN_LINES:
        a, b, c = line
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return line
    return None


# ---------------- Adversarial search ----------------
class AISearcher:
    """Implements Minimax and Alpha-Beta pruning and tracks search statistics."""

    def __init__(self):
        self.explored = 0   # number of game states visited
        self.pruned = 0     # number of cutoffs made by alpha-beta

    def choose_move(self, board, algorithm, depth_limit):
        self.explored = 0
        self.pruned = 0
        start = time.perf_counter()

        if algorithm == "Minimax":
            score, move = self.minimax(board, AI, 0, depth_limit)
        else:
            score, move = self.alphabeta(board, AI, 0, -float("inf"),
                                         float("inf"), depth_limit)

        elapsed = time.perf_counter() - start
        return move, score, elapsed

    # --- Minimax ---
    def minimax(self, board, player, depth, depth_limit):
        self.explored += 1

        terminal = self.terminal_score(board, depth)
        if terminal is not None:
            return terminal, None
        if depth_limit is not None and depth >= depth_limit:
            return self.heuristic(board), None

        maximizing = (player == AI)
        best_score = -float("inf") if maximizing else float("inf")
        best_move = None

        for i in range(9):
            if board[i] != EMPTY:
                continue
            board[i] = player
            score, _ = self.minimax(board, opponent(player), depth + 1, depth_limit)
            board[i] = EMPTY

            if (maximizing and score > best_score) or (not maximizing and score < best_score):
                best_score, best_move = score, i

        return best_score, best_move

    # --- Alpha-Beta pruning ---
    def alphabeta(self, board, player, depth, alpha, beta, depth_limit):
        self.explored += 1

        terminal = self.terminal_score(board, depth)
        if terminal is not None:
            return terminal, None
        if depth_limit is not None and depth >= depth_limit:
            return self.heuristic(board), None

        maximizing = (player == AI)
        best_score = -float("inf") if maximizing else float("inf")
        best_move = None

        for i in range(9):
            if board[i] != EMPTY:
                continue
            board[i] = player
            score, _ = self.alphabeta(board, opponent(player), depth + 1,
                                      alpha, beta, depth_limit)
            board[i] = EMPTY

            if maximizing:
                if score > best_score:
                    best_score, best_move = score, i
                alpha = max(alpha, best_score)
            else:
                if score < best_score:
                    best_score, best_move = score, i
                beta = min(beta, best_score)

            if beta <= alpha:          # remaining siblings cannot change the result
                self.pruned += 1
                break

        return best_score, best_move

    # --- Helpers ---
    @staticmethod
    def terminal_score(board, depth):
        """Score for finished games (prefers faster wins and slower losses)."""
        result = winner_of(board)
        if result == AI:
            return 10 - depth
        if result == HUMAN:
            return depth - 10
        if result == TIE:
            return 0
        return None

    @staticmethod
    def heuristic(board):
        """Evaluate an unfinished board by counting open lines for each side."""
        weights = {1: 1, 2: 10}
        score = 0
        for a, b, c in WIN_LINES:
            cells = (board[a], board[b], board[c])
            ai_n = cells.count(AI)
            human_n = cells.count(HUMAN)
            if human_n == 0 and ai_n:
                score += weights.get(ai_n, 0)
            elif ai_n == 0 and human_n:
                score -= weights.get(human_n, 0)
        return score


# ---------------- GUI ----------------
class TicTacToeApp:
    DEFAULT_BG = "#f0f0f0"
    WIN_BG = "#a5d6a7"
    HUMAN_COLOR = "#8f1cbd"
    AI_COLOR = "#c68f28"

    def __init__(self, root):
        self.root = root
        root.title("Tic-Tac-Toe vs AI")
        root.resizable(False, False)

        self.searcher = AISearcher()
        self.board = [EMPTY] * 9
        self.round_over = False
        self.ai_job = None
        self.scores = {"human": 0, "ai": 0, "draw": 0}

        self.algorithm_var = tk.StringVar(value="Alpha-Beta Pruning")
        self.difficulty_var = tk.StringVar(value="Hard")

        self._build_scoreboard()
        self._build_controls()
        self._build_board()
        self._build_info_panel()
        self._build_footer()

        self.new_round()

    # ----- layout -----
    def _build_scoreboard(self):
        self.score_label = tk.Label(self.root, font=("Arial", 12, "bold"), pady=6)
        self.score_label.pack()

    def _build_controls(self):
        frame = tk.Frame(self.root)
        frame.pack(pady=4)

        tk.Label(frame, text="Algorithm:", font=("Arial", 10)).grid(row=0, column=0, padx=4)
        tk.OptionMenu(frame, self.algorithm_var, *ALGORITHMS).grid(row=0, column=1, padx=4)

        tk.Label(frame, text="Difficulty:", font=("Arial", 10)).grid(row=0, column=2, padx=4)
        tk.OptionMenu(frame, self.difficulty_var, *DIFFICULTIES).grid(row=0, column=3, padx=4)

    def _build_board(self):
        frame = tk.Frame(self.root)
        frame.pack(pady=8)

        self.buttons = []
        for i in range(9):
            btn = tk.Button(frame, text="", font=("Arial", 28, "bold"),
                            width=3, height=1, bg=self.DEFAULT_BG,
                            command=lambda i=i: self.on_cell_click(i))
            btn.grid(row=i // 3, column=i % 3, padx=3, pady=3)
            self.buttons.append(btn)

    def _build_info_panel(self):
        frame = tk.LabelFrame(self.root, text="AI Analysis", font=("Arial", 10, "bold"),
                              padx=10, pady=6)
        frame.pack(fill="x", padx=12)

        self.status_var = tk.StringVar()
        tk.Label(frame, textvariable=self.status_var, font=("Arial", 13, "bold"),
                 pady=4).grid(row=0, column=0, columnspan=2, sticky="w")

        self.info_vars = {
            "move": tk.StringVar(value="-"),
            "time": tk.StringVar(value="-"),
            "explored": tk.StringVar(value="-"),
            "pruned": tk.StringVar(value="-"),
        }
        rows = [
            ("AI move:", "move"),
            ("Decision time:", "time"),
            ("States explored:", "explored"),
            ("Pruned branches:", "pruned"),
        ]
        for r, (text, key) in enumerate(rows, start=1):
            tk.Label(frame, text=text, font=("Arial", 10)).grid(row=r, column=0, sticky="w", pady=1)
            tk.Label(frame, textvariable=self.info_vars[key], font=("Arial", 10, "bold")).grid(
                row=r, column=1, sticky="w", padx=10)

    def _build_footer(self):
        frame = tk.Frame(self.root)
        frame.pack(pady=10)
        tk.Button(frame, text="New Round", font=("Arial", 11), width=12,
                  command=self.new_round).grid(row=0, column=0, padx=4)
        tk.Button(frame, text="Reset Score", font=("Arial", 11), width=12,
                  command=self.reset_score).grid(row=0, column=1, padx=4)
        tk.Button(frame, text="Quit", font=("Arial", 11), width=8,
                  command=self.root.destroy).grid(row=0, column=2, padx=4)

    # ----- game flow -----
    def on_cell_click(self, i):
        if self.round_over or self.board[i] != EMPTY or self.ai_job is not None:
            return

        self.make_move(i, HUMAN)
        if self.check_round_end():
            return

        self.status_var.set("AI is thinking...")
        self.ai_job = self.root.after(350, self.ai_turn)

    def ai_turn(self):
        self.ai_job = None
        if self.round_over:
            return

        empty_cells = [i for i in range(9) if self.board[i] == EMPTY]

        if self.difficulty_var.get() == "Easy":
            move = random.choice(empty_cells)
            self.show_ai_stats(move, elapsed=0.0, explored=0, pruned=0,
                               note="random (no search)")
        else:
            depth_limit = DEPTH_LIMIT[self.difficulty_var.get()]
            move, _, elapsed = self.searcher.choose_move(
                self.board, self.algorithm_var.get(), depth_limit)
            self.show_ai_stats(move, elapsed, self.searcher.explored,
                               self.searcher.pruned,
                               note=self.algorithm_var.get()
                               if self.algorithm_var.get() == "Minimax" else None)

        self.make_move(move, AI)
        if not self.check_round_end():
            self.status_var.set("Your turn (X)")

    def make_move(self, i, player):
        self.board[i] = player
        color = self.HUMAN_COLOR if player == HUMAN else self.AI_COLOR
        self.buttons[i].config(text=player, fg=color, disabledforeground=color,
                               state="disabled")

    def show_ai_stats(self, move, elapsed, explored, pruned, note=None):
        row, col = divmod(move, 3)
        self.info_vars["move"].set(f"row {row + 1}, column {col + 1}")
        self.info_vars["time"].set(f"{elapsed * 1000:.2f} ms")
        self.info_vars["explored"].set(f"{explored:,}")

        if note == "random (no search)":
            self.info_vars["pruned"].set("n/a (random)")
        elif self.algorithm_var.get() == "Minimax":
            self.info_vars["pruned"].set("n/a (Minimax)")
        else:
            self.info_vars["pruned"].set(f"{pruned:,}")

    def check_round_end(self):
        result = winner_of(self.board)
        if result is None:
            return False

        self.round_over = True
        line = winning_line(self.board)
        if line:
            for i in line:
                self.buttons[i].config(bg=self.WIN_BG)

        if result == HUMAN:
            self.scores["human"] += 1
            message = "You win! 🎉"
        elif result == AI:
            self.scores["ai"] += 1
            message = "AI wins! 🤖"
        else:
            self.scores["draw"] += 1
            message = "It's a draw! 🤝"

        self.status_var.set(message)
        self.update_score_label()
        return True

    def new_round(self):
        if self.ai_job is not None:
            self.root.after_cancel(self.ai_job)
            self.ai_job = None

        self.board = [EMPTY] * 9
        self.round_over = False

        for btn in self.buttons:
            btn.config(text="", state="normal", bg=self.DEFAULT_BG)

        for var in self.info_vars.values():
            var.set("-")

        self.status_var.set("Your turn (X)")
        self.update_score_label()

    def reset_score(self):
        self.scores = {"human": 0, "ai": 0, "draw": 0}
        self.new_round()

    def update_score_label(self):
        s = self.scores
        self.score_label.config(
            text=f"You (X): {s['human']}    AI (O): {s['ai']}    Draws: {s['draw']}")


if __name__ == "__main__":
    root = tk.Tk()
    TicTacToeApp(root)
    root.mainloop()