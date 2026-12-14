"""4-em-linha com agentes minimax e diferentes políticas de exploração."""
from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
import math

ROWS, COLS = 6, 7
Board = tuple[tuple[int, ...], ...]
EMPTY: Board = tuple(tuple(0 for _ in range(COLS)) for _ in range(ROWS))
PAIRS = (("BFS", "BFS"), ("BFS", "DFS"), ("BFS", "A*"),
         ("DFS", "DFS"), ("DFS", "A*"), ("A*", "A*"))


class SearchTimeout(Exception):
    pass


def legal_moves(board: Board) -> list[int]:
    return [c for c in range(COLS) if board[0][c] == 0]


def play(board: Board, col: int, player: int) -> Board:
    rows = [list(row) for row in board]
    for r in range(ROWS - 1, -1, -1):
        if rows[r][col] == 0:
            rows[r][col] = player
            return tuple(tuple(row) for row in rows)
    raise ValueError("Coluna cheia")


def winner(board: Board) -> int:
    for r in range(ROWS):
        for c in range(COLS):
            p = board[r][c]
            if not p:
                continue
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                if all(0 <= r + i * dr < ROWS and 0 <= c + i * dc < COLS
                       and board[r + i * dr][c + i * dc] == p for i in range(4)):
                    return p
    return 0


def evaluate(board: Board, player: int) -> float:
    score = 3 * ([board[r][COLS // 2] for r in range(ROWS)].count(player)
                 - [board[r][COLS // 2] for r in range(ROWS)].count(3 - player))
    windows = []
    for r in range(ROWS):
        for c in range(COLS - 3):
            windows.append([board[r][c + i] for i in range(4)])
    for r in range(ROWS - 3):
        for c in range(COLS):
            windows.append([board[r + i][c] for i in range(4)])
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            windows.append([board[r + i][c + i] for i in range(4)])
            windows.append([board[r + 3 - i][c + i] for i in range(4)])
    weights = (0, 1, 8, 40, 100000)
    for w in windows:
        own, opp = w.count(player), w.count(3 - player)
        if own and not opp:
            score += weights[own]
        elif opp and not own:
            score -= weights[opp]
    return float(score)


def ordered_moves(board: Board, player: int, strategy: str, check_time=None) -> list[int]:
    if check_time:
        check_time()
    moves = legal_moves(board)
    center_first = sorted(moves, key=lambda c: (abs(COLS // 2 - c), c))
    if strategy == "BFS":
        return center_first
    if strategy == "DFS":
        return list(reversed(center_first))
    if strategy == "A*":
        # A* clássico não se aplica diretamente a um jogo adversarial.
        # O minimax usa a avaliação heurística para ordenar a exploração.
        scored = []
        for col in moves:
            if check_time:
                check_time()
            scored.append((-evaluate(play(board, col, player), player), abs(3 - col), col))
        return [col for _, _, col in sorted(scored)]
    raise ValueError(f"Estratégia desconhecida: {strategy}")


@dataclass
class GameResult:
    strategy_1: str
    strategy_2: str
    first_player: int
    winner: int
    plies: int
    expanded: int
    completed_depth_total: int
    nodes_by_player: tuple[int, int]
    depths_by_player: tuple[int, int]
    seconds_by_player: tuple[float, float]
    turns_by_player: tuple[int, int]
    elapsed_seconds: float


def choose_move(board: Board, player: int, strategy: str, depth: int = 8,
                time_limit: float = 0.1) -> tuple[int, int, int]:
    deadline = perf_counter() + time_limit
    nodes = 0

    def check_time() -> None:
        if perf_counter() >= deadline:
            raise SearchTimeout

    fallback_moves = legal_moves(board)
    if not fallback_moves:
        raise ValueError("Não existem jogadas legais nesta posição")
    try:
        root_moves = ordered_moves(board, player, strategy, check_time)
    except SearchTimeout:
        return fallback_moves[0], nodes, 0
    best_move = root_moves[0]
    completed_depth = 0

    def minimax(state: Board, turn: int, remaining: int, alpha: float, beta: float) -> float:
        nonlocal nodes
        check_time()
        nodes += 1
        won = winner(state)
        if won:
            return 100000.0 + remaining if won == player else -100000.0 - remaining
        moves = legal_moves(state)
        if not moves or remaining == 0:
            return evaluate(state, player)
        value = -math.inf if turn == player else math.inf
        for col in ordered_moves(state, turn, strategy, check_time):
            child = minimax(play(state, col, turn), 3 - turn, remaining - 1, alpha, beta)
            if turn == player:
                value = max(value, child)
                alpha = max(alpha, value)
            else:
                value = min(value, child)
                beta = min(beta, value)
            if alpha >= beta:
                break
        return value

    for current_depth in range(1, depth + 1):
        iteration_move, iteration_value = best_move, -math.inf
        alpha, beta = -math.inf, math.inf
        try:
            for col in root_moves:
                check_time()
                value = minimax(play(board, col, player), 3 - player, current_depth - 1, alpha, beta)
                if value > iteration_value:
                    iteration_move, iteration_value = col, value
                alpha = max(alpha, iteration_value)
        except SearchTimeout:
            break
        best_move = iteration_move
        completed_depth = current_depth
    return best_move, nodes, completed_depth


def play_game(strategy_1: str, strategy_2: str, first_player: int,
              depth: int = 8, time_limit: float = 0.1) -> GameResult:
    board, turn, plies, expanded = EMPTY, first_player, 0, 0
    depth_total = 0
    nodes_by_player = [0, 0]
    depths_by_player = [0, 0]
    seconds_by_player = [0.0, 0.0]
    turns_by_player = [0, 0]
    t0 = perf_counter()
    strategies = {1: strategy_1, 2: strategy_2}
    while plies < ROWS * COLS and not winner(board):
        move_started = perf_counter()
        col, nodes, completed_depth = choose_move(board, turn, strategies[turn], depth, time_limit)
        index = turn - 1
        expanded += nodes
        depth_total += completed_depth
        nodes_by_player[index] += nodes
        depths_by_player[index] += completed_depth
        seconds_by_player[index] += perf_counter() - move_started
        turns_by_player[index] += 1
        board = play(board, col, turn)
        plies += 1
        turn = 3 - turn
    return GameResult(strategy_1, strategy_2, first_player, winner(board), plies,
                      expanded, depth_total, tuple(nodes_by_player), tuple(depths_by_player),
                      tuple(seconds_by_player), tuple(turns_by_player), perf_counter() - t0)
