"""Calibrate the project agents against Stockfish's UCI_Elo-limited level."""

from __future__ import annotations

import argparse
import csv
import shutil
from pathlib import Path
from time import perf_counter

import chess
import chess.engine
import chess.pgn

from chess_game import choose_move


ROOT = Path(__file__).resolve().parent
ENGINE = ROOT / "wintrchess-local" / "client" / "public" / "engines" / "stockfish-17-lite-single.js"
AGENTS = ("BFS", "DFS", "A*")


def play_one(engine: chess.engine.SimpleEngine, agent: str, game_number: int,
             bot_white: bool, depth: int, time_limit: float, max_plies: int) -> tuple[dict, str]:
    board = chess.Board()
    game = chess.pgn.Game()
    bot_color = chess.WHITE if bot_white else chess.BLACK
    sf_color = not bot_color
    game.headers["Event"] = "Tema 4 - Calibração Elo vs Stockfish"
    game.headers["Round"] = f"{agent} vs Stockfish UCI_Elo 1320, jogo {game_number}"
    game.headers["White"] = f"{agent} (minimax)" if bot_white else "Stockfish 17 Lite (UCI_Elo 1320)"
    game.headers["Black"] = "Stockfish 17 Lite (UCI_Elo 1320)" if bot_white else f"{agent} (minimax)"
    game.headers["BotStrategy"] = agent
    game.headers["StockfishUciElo"] = "1320"
    game.headers["TimeLimitPerMove"] = f"{time_limit:.3f}s"
    game.headers["MaxSearchDepth"] = str(depth)

    node = game
    plies = 0
    started = perf_counter()
    while plies < max_plies and not board.is_game_over(claim_draw=True):
        if board.turn == bot_color:
            move, _, completed_depth = choose_move(board, board.turn, agent, depth, time_limit)
            node = node.add_variation(move)
            node.comment = f"{agent}; profundidade concluída {completed_depth}/{depth}"
        else:
            result = engine.play(board, chess.engine.Limit(time=time_limit))
            node = node.add_variation(result.move)
        board.push(node.move)
        plies += 1

    outcome = board.outcome(claim_draw=True)
    if outcome is None:
        bot_score, termination = 0.5, "ply_cap_draw"
    elif outcome.winner is None:
        bot_score, termination = 0.5, outcome.termination.name.lower()
    else:
        bot_score = 1.0 if outcome.winner == bot_color else 0.0
        termination = outcome.termination.name.lower()

    game.headers["Result"] = "1-0" if outcome and outcome.winner == chess.WHITE else (
        "0-1" if outcome and outcome.winner == chess.BLACK else "1/2-1/2"
    )
    row = {
        "agent": agent,
        "opponent": "Stockfish 17 Lite",
        "stockfish_uci_elo": 1320,
        "bot_colour": "white" if bot_white else "black",
        "result": game.headers["Result"],
        "bot_score": bot_score,
        "termination": termination,
        "plies": plies,
        "elapsed_seconds": round(perf_counter() - started, 3),
    }
    return row, game.accept(chess.pgn.StringExporter(headers=True, variations=False, comments=True))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--games-per-agent", type=int, default=12)
    parser.add_argument("--depth", type=int, default=8)
    parser.add_argument("--time-limit", type=float, default=0.1)
    parser.add_argument("--max-plies", type=int, default=180)
    parser.add_argument("--output", type=Path, default=ROOT / "resultados" / "calibracao_stockfish_1320.csv")
    parser.add_argument("--pgn", type=Path, default=ROOT / "resultados" / "calibracao_stockfish_1320.pgn")
    args = parser.parse_args()

    if args.games_per_agent < 2 or args.games_per_agent % 2:
        raise SystemExit("--games-per-agent deve ser um número par >= 2 para equilibrar as cores.")
    if not ENGINE.exists():
        raise SystemExit(f"Stockfish Lite não encontrado: {ENGINE}")
    node_path = shutil.which("node")
    if not node_path:
        raise SystemExit("Node.js não encontrado no PATH.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.pgn.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    pgn_text = []
    engine = chess.engine.SimpleEngine.popen_uci([node_path, str(ENGINE)])
    try:
        engine.configure({
            "Threads": 1,
            "Hash": 16,
            "UCI_LimitStrength": True,
            "UCI_Elo": 1320,
        })
        for agent in AGENTS:
            for game_number in range(1, args.games_per_agent + 1):
                # Alternate bot colour, with an equal count of White and Black.
                row, pgn = play_one(
                    engine, agent, game_number,
                    bot_white=(game_number % 2 == 1),
                    depth=args.depth,
                    time_limit=args.time_limit,
                    max_plies=args.max_plies,
                )
                rows.append(row)
                pgn_text.append(pgn)
                score_so_far = sum(r["bot_score"] for r in rows if r["agent"] == agent)
                print(
                    f"{agent}: jogo {game_number}/{args.games_per_agent}, "
                    f"resultado {row['result']}, pontuacao acumulada "
                    f"{score_so_far:g}/{game_number}",
                    flush=True,
                )
                engine.configure({"Clear Hash": True})
    finally:
        engine.quit()

    with args.output.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    args.pgn.write_text("\n\n".join(pgn_text) + "\n", encoding="utf-8")
    print(f"CSV: {args.output}")
    print(f"PGN: {args.pgn}")


if __name__ == "__main__":
    main()
