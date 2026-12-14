"""Xadrez: minimax com avaliação comum e três ordens de exploração."""
from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
import math

import chess
import chess.pgn

PAIRS = (("BFS", "BFS"), ("BFS", "DFS"), ("BFS", "A*"),
         ("DFS", "DFS"), ("DFS", "A*"), ("A*", "A*"))
PIECE_VALUES = {chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330,
                chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 0}


class SearchTimeout(Exception):
    pass


def evaluate(board: chess.Board, player: chess.Color) -> float:
    """Material + mobilidade simples, sempre vista do lado player."""
    score = 0
    for piece_type, value in PIECE_VALUES.items():
        score += value * (len(board.pieces(piece_type, player)) - len(board.pieces(piece_type, not player)))
    # Pequeno bónus de desenvolvimento/controlo central para desempatar posições.
    center = (chess.D4, chess.E4, chess.D5, chess.E5)
    for sq in center:
        piece = board.piece_at(sq)
        if piece:
            score += (12 if piece.color == player else -12)
    score += 2 * (board.legal_moves.count() if board.turn == player else -board.legal_moves.count())
    return float(score)


def ordered_moves(board: chess.Board, strategy: str, root_player: chess.Color, check_time=None) -> list[chess.Move]:
    if check_time:
        check_time()
    moves = list(board.legal_moves)
    moves.sort(key=lambda m: m.uci())
    if strategy == "BFS":
        # Ordem determinista das jogadas, com prioridade às casas centrais.
        return sorted(moves, key=lambda m: (abs(chess.square_file(m.to_square) - 3.5)
                                            + abs(chess.square_rank(m.to_square) - 3.5), m.uci()))
    if strategy == "DFS":
        return list(reversed(moves))
    if strategy == "A*":
        scored = []
        for move in moves:
            if check_time:
                check_time()
            board.push(move)
            value = evaluate(board, root_player)
            board.pop()
            scored.append((value, move))
        maximizing = board.turn == root_player
        scored.sort(key=lambda pair: ((-pair[0] if maximizing else pair[0]), pair[1].uci()))
        return [move for _, move in scored]
    raise ValueError(f"Estratégia desconhecida: {strategy}")


@dataclass
class ChessResult:
    strategy_1: str
    strategy_2: str
    white_player: int
    winner: int
    termination: str
    plies: int
    expanded: int
    completed_depth_total: int
    nodes_by_player: tuple[int, int]
    depths_by_player: tuple[int, int]
    seconds_by_player: tuple[float, float]
    turns_by_player: tuple[int, int]
    elapsed_seconds: float
    pgn: str


def choose_move(board: chess.Board, player: chess.Color, strategy: str,
                depth: int = 8, time_limit: float = 0.1) -> tuple[chess.Move, int, int]:
    deadline = perf_counter() + time_limit
    nodes = 0

    def check_time() -> None:
        if perf_counter() >= deadline:
            raise SearchTimeout

    fallback_moves = list(board.legal_moves)
    if not fallback_moves:
        raise ValueError("Não existem jogadas legais nesta posição")
    try:
        root_moves = ordered_moves(board, strategy, player, check_time)
    except SearchTimeout:
        return fallback_moves[0], nodes, 0
    best_move = root_moves[0]
    completed_depth = 0

    def minimax(remaining: int, alpha: float, beta: float) -> float:
        nonlocal nodes
        check_time()
        nodes += 1
        outcome = board.outcome(claim_draw=True)
        if outcome is not None:
            if outcome.winner is None:
                return 0.0
            return (100000.0 + remaining) if outcome.winner == player else (-100000.0 - remaining)
        if remaining == 0:
            return evaluate(board, player)
        maximizing = board.turn == player
        value = -math.inf if maximizing else math.inf
        for move in ordered_moves(board, strategy, player, check_time):
            board.push(move)
            try:
                child = minimax(remaining - 1, alpha, beta)
            finally:
                board.pop()
            if maximizing:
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
            for move in root_moves:
                check_time()
                board.push(move)
                try:
                    value = minimax(current_depth - 1, alpha, beta)
                finally:
                    board.pop()
                if value > iteration_value:
                    iteration_move, iteration_value = move, value
                alpha = max(alpha, iteration_value)
        except SearchTimeout:
            break
        best_move = iteration_move
        completed_depth = current_depth
    return best_move, nodes, completed_depth


def play_game(strategy_1: str, strategy_2: str, white_player: int,
              depth: int = 8, time_limit: float = 0.1,
              max_plies: int = 180, round_label: str = "") -> ChessResult:
    board = chess.Board()
    pgn_game = chess.pgn.Game()
    # As brancas começam sempre; alternamos que agente fica com as brancas.
    players = ({chess.WHITE: 1, chess.BLACK: 2} if white_player == 1
               else {chess.WHITE: 2, chess.BLACK: 1})
    strategies = {chess.WHITE: strategy_1 if players[chess.WHITE] == 1 else strategy_2,
                  chess.BLACK: strategy_1 if players[chess.BLACK] == 1 else strategy_2}
    pgn_game.headers["Event"] = "Tema 4 - Torneio de Xadrez"
    pgn_game.headers["Site"] = "Local"
    pgn_game.headers["Round"] = round_label or f"{strategy_1}-{strategy_2}"
    pgn_game.headers["White"] = f"{strategies[chess.WHITE]} (minimax)"
    pgn_game.headers["Black"] = f"{strategies[chess.BLACK]} (minimax)"
    pgn_game.headers["WhiteStrategy"] = strategies[chess.WHITE]
    pgn_game.headers["BlackStrategy"] = strategies[chess.BLACK]
    pgn_game.headers["TimeLimitPerMove"] = f"{time_limit:.3f}s"
    pgn_game.headers["MaxSearchDepth"] = str(depth)
    pgn_node = pgn_game
    t0, expanded, plies, depth_total = perf_counter(), 0, 0, 0
    nodes_by_player = [0, 0]
    depths_by_player = [0, 0]
    seconds_by_player = [0.0, 0.0]
    turns_by_player = [0, 0]
    while plies < max_plies and not board.is_game_over(claim_draw=True):
        player = board.turn
        strategy = strategies[player]
        move_started = perf_counter()
        move, nodes, completed_depth = choose_move(board, player, strategy, depth, time_limit)
        move_elapsed = perf_counter() - move_started
        index = players[player] - 1
        expanded += nodes
        depth_total += completed_depth
        nodes_by_player[index] += nodes
        depths_by_player[index] += completed_depth
        seconds_by_player[index] += move_elapsed
        turns_by_player[index] += 1
        pgn_node = pgn_node.add_variation(move)
        pgn_node.comment = (f"Agent {players[player]} ({strategy}); profundidade concluída "
                            f"{completed_depth}/{depth}; nós expandidos {nodes}; "
                            f"tempo {move_elapsed:.4f}s")
        board.push(move)
        plies += 1
    outcome = board.outcome(claim_draw=True)
    if outcome is None:
        # Limite defensivo para manter a duração do torneio previsível.
        winner_id, termination = 0, "ply_cap_draw"
    elif outcome.winner is None:
        winner_id, termination = 0, outcome.termination.name.lower()
    else:
        winner_id = players[outcome.winner]
        termination = outcome.termination.name.lower()
    if winner_id == 0:
        pgn_result = "1/2-1/2"
    elif players[chess.WHITE] == winner_id:
        pgn_result = "1-0"
    else:
        pgn_result = "0-1"
    pgn_game.headers["Result"] = pgn_result
    pgn_game.headers["Termination"] = termination
    exporter = chess.pgn.StringExporter(headers=True, variations=False, comments=True)
    pgn_text = pgn_game.accept(exporter)
    return ChessResult(strategy_1, strategy_2, white_player, winner_id, termination,
                       plies, expanded, depth_total, tuple(nodes_by_player),
                       tuple(depths_by_player), tuple(seconds_by_player),
                       tuple(turns_by_player), perf_counter() - t0, pgn_text)
