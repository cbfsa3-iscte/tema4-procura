"""Analyze PGNs locally with WintrChess's Stockfish and original classifier."""

from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import chess
import chess.engine
import chess.pgn


ROOT = Path(__file__).resolve().parent
DEFAULT_PGN = ROOT / "resultados" / "xadrez.pgn"
DEFAULT_CSV = ROOT / "resultados" / "xadrez_analise_local.csv"
ENGINE = ROOT / "wintrchess-local" / "client" / "public" / "engines" / "stockfish-17-lite-single.js"
CLASSIFIER = ROOT / "wintrchess_classify.mjs"
WINTRCHESS_ENGINE_NAME = "stockfish-17-lite-single.js"


def expected_points(cp: float) -> float:
    # Same logistic expected-score curve used by WintrChess.
    return 1 / (1 + math.exp(max(-700, min(700, -0.0035 * cp))))


def score_cp(info: dict, pov: chess.Color) -> float:
    score = info["score"].pov(pov)
    if score.is_mate():
        # Keep mate scores outside ordinary centipawn ranges, preserving sign.
        return 100000.0 if score.mate() > 0 else -100000.0
    return float(score.score() or 0)


def to_engine_lines(infos: list[dict], board: chess.Board) -> list[dict]:
    lines = []
    for index, info in enumerate(infos, start=1):
        score = info["score"].pov(chess.WHITE)
        if score.is_mate():
            evaluation = {"type": "mate", "value": score.mate() or 0}
        else:
            evaluation = {"type": "centipawn", "value": score.score() or 0}

        pv_board = board.copy()
        moves = []
        for move in info.get("pv", []):
            if move not in pv_board.legal_moves:
                break
            moves.append({"uci": move.uci(), "san": pv_board.san(move)})
            pv_board.push(move)

        lines.append({
            "evaluation": evaluation,
            "source": WINTRCHESS_ENGINE_NAME,
            "depth": int(info.get("depth", 0)),
            "index": index,
            "moves": moves,
        })

    # WintrChess expects at least one evaluation for terminal positions.
    if not lines:
        value = 0 if board.is_checkmate() else 0
        lines.append({
            "evaluation": {"type": "mate", "value": value} if board.is_checkmate()
                else {"type": "centipawn", "value": 0},
            "source": WINTRCHESS_ENGINE_NAME,
            "depth": 0,
            "index": 1,
            "moves": [],
        })
    return lines


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pgn", type=Path, default=DEFAULT_PGN)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--depth", type=int, default=12)
    args = parser.parse_args()

    if not ENGINE.exists():
        raise SystemExit(f"Stockfish WASM não encontrado: {ENGINE}")
    if not args.pgn.exists():
        raise SystemExit(f"PGN não encontrado: {args.pgn}")

    args.csv.parent.mkdir(parents=True, exist_ok=True)
    fields = ["game", "white", "black", "result", "ply", "move_number", "side",
              "move", "best_move_before", "eval_before_cp", "eval_after_cp",
              "expected_points_loss", "classification", "opening", "depth"]
    count_games = 0
    count_moves = 0

    # Resolving node through PATH allows python-chess to manage the UCI process.
    import shutil
    node = shutil.which("node")
    if not node:
        raise SystemExit("Node.js não encontrado no PATH.")

    all_rows: list[dict] = []
    analyzed_games: list[dict] = []
    with chess.engine.SimpleEngine.popen_uci([node, str(ENGINE)]) as engine, \
            args.pgn.open(encoding="utf-8-sig", errors="replace") as pgn_file:
        game_index = 0
        while game := chess.pgn.read_game(pgn_file):
            game_index += 1
            count_games += 1
            board = game.board()
            start_infos = engine.analyse(board, chess.engine.Limit(depth=args.depth), multipv=2)
            if not isinstance(start_infos, list):
                start_infos = [start_infos]
            root = {
                "id": f"g{game_index}-root", "mainline": True,
                "state": {"fen": board.fen(), "engineLines": to_engine_lines(start_infos, board)},
                "children": [],
            }
            current_node = root
            for ply, move in enumerate(game.mainline_moves(), start=1):
                if board.is_game_over():
                    break
                mover = board.turn
                mover_name = "white" if mover == chess.WHITE else "black"
                move_number = board.fullmove_number
                san = board.san(move)
                before_infos = start_infos
                before_info = before_infos[0]
                before_cp = score_cp(before_info, mover)
                best_uci = before_info.get("pv", [None])[0]
                best_san = board.san(best_uci) if best_uci is not None else ""
                board.push(move)
                after_infos = engine.analyse(board, chess.engine.Limit(depth=args.depth), multipv=2) \
                    if not board.is_game_over() else []
                if not isinstance(after_infos, list):
                    after_infos = [after_infos]
                after_cp = score_cp(after_infos[0], mover) if after_infos else (
                    100000.0 if board.is_checkmate() and mover == chess.WHITE else
                    (-100000.0 if board.is_checkmate() else before_cp)
                )
                loss = max(0.0, expected_points(before_cp) - expected_points(after_cp))
                row = {
                    "game": game_index,
                    "white": game.headers.get("White", ""),
                    "black": game.headers.get("Black", ""),
                    "result": game.headers.get("Result", "*"),
                    "ply": ply,
                    "move_number": move_number,
                    "side": mover_name,
                    "move": san,
                    "best_move_before": best_san,
                    "eval_before_cp": round(before_cp, 1),
                    "eval_after_cp": round(after_cp, 1),
                    "expected_points_loss": round(loss, 4),
                    "depth": args.depth,
                }
                all_rows.append(row)
                child = {
                    "id": f"g{game_index}-{ply}", "mainline": True,
                    "state": {
                        "fen": board.fen(),
                        "move": {"san": san, "uci": move.uci()},
                        "moveColour": mover_name,
                        "engineLines": to_engine_lines(after_infos, board),
                    },
                    "children": [],
                }
                current_node["children"].append(child)
                current_node = child
                start_infos = after_infos
                count_moves += 1
            analyzed_games.append(root)
            print(f"Jogo {game_index}: {game.headers.get('White', '?')} vs {game.headers.get('Black', '?')} ({game.headers.get('Result', '*')}) — {count_moves} lances analisados", flush=True)

    if not CLASSIFIER.exists():
        raise SystemExit(f"Classificador local não encontrado: {CLASSIFIER}")
    with tempfile.TemporaryDirectory(prefix="wintrchess-analysis-", dir=args.csv.parent) as temp_dir:
        input_path = Path(temp_dir) / "games.json"
        output_path = Path(temp_dir) / "labels.json"
        input_path.write_text(json.dumps(analyzed_games), encoding="utf-8")
        subprocess.run([node, str(CLASSIFIER), str(input_path), str(output_path)], check=True)
        labels_by_game = json.loads(output_path.read_text(encoding="utf-8"))

    for row in all_rows:
        move_label = labels_by_game[row["game"] - 1][row["ply"] - 1]
        row["classification"] = move_label.get("classification") or "unclassified"
        row["opening"] = move_label.get("opening") or ""

    with args.csv.open("w", newline="", encoding="utf-8-sig") as out_file:
        writer = csv.DictWriter(out_file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"Concluído: {count_games} jogos, {count_moves} lances. CSV: {args.csv}")

    # Create a compact report-ready summary from the generated move table.
    per_game: dict[str, Counter[str]] = defaultdict(Counter)
    all_labels: Counter[str] = Counter()
    with args.csv.open(encoding="utf-8-sig", newline="") as analyzed_file:
        for row in csv.DictReader(analyzed_file):
            per_game[row["game"]][row["classification"]] += 1
            all_labels[row["classification"]] += 1

    summary_path = args.csv.with_name(args.csv.stem + "_resumo.md")
    labels = ["brilliant", "critical", "best", "excellent", "okay", "inaccuracy",
              "mistake", "blunder", "risky", "forced", "theory", "unclassified"]
    lines = [
        "# Análise local dos jogos de xadrez", "",
        f"- Jogos analisados: {count_games}",
        f"- Lances analisados: {count_moves}",
        f"- Motor: Stockfish 17 Lite (WASM), profundidade {args.depth}",
        "- Classificações Brilliant, Critical, Best, Excellent, Okay, Inaccuracy, Mistake, Blunder, Risky, Forced e Theory calculadas pelo classificador original do WintrChess.",
        "- ‘Great’ não é uma categoria do WintrChess; a categoria próxima é ‘Critical’.",
        "- O motor fornece até duas linhas por posição, necessárias para avaliar movimentos críticos.",
        "- Resultados dependem da profundidade e da versão Lite do Stockfish; não equivalem "
        "aos rótulos do Chess.com.", "",
        "## Totais", "", "| Categoria | Lances |", "|---|---:|",
    ]
    for label in labels:
        lines.append(f"| {label} | {all_labels[label]} |")
    lines += ["", "## Por jogo", "", "| Jogo | Brilliant | Critical | Best | Excellent | Okay | Inaccuracy | Mistake | Blunder | Risky | Forced | Theory |", "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for game_number in sorted(per_game, key=int):
        counts = per_game[game_number]
        lines.append("| " + " | ".join([game_number] + [str(counts[label]) for label in labels]) + " |")
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Resumo: {summary_path}")


if __name__ == "__main__":
    main()
