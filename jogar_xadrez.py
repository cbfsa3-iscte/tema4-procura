"""Play a terminal chess game against one of the project's search agents."""

from __future__ import annotations

import argparse
import chess
import chess.pgn
from pathlib import Path

from chess_game import choose_move


def show_board(board: chess.Board) -> None:
    print("\n  a b c d e f g h")
    for rank in range(7, -1, -1):
        cells = []
        for file in range(8):
            piece = board.piece_at(chess.square(file, rank))
            cells.append(piece.symbol() if piece else ".")
        print(f"{rank + 1} " + " ".join(cells) + f" {rank + 1}")
    print("  a b c d e f g h\n")


def parse_human_move(board: chess.Board, text: str) -> chess.Move:
    try:
        return board.parse_san(text)
    except ValueError:
        try:
            move = chess.Move.from_uci(text)
        except ValueError as exc:
            raise ValueError("Usa notação SAN (ex.: Nf3) ou UCI (ex.: g1f3).") from exc
        if move not in board.legal_moves:
            raise ValueError("Essa jogada não é legal nesta posição.")
        return move


def main() -> None:
    parser = argparse.ArgumentParser(description="Joga xadrez contra um agente do projeto Tema 4.")
    parser.add_argument("--bot", choices=("BFS", "DFS", "A*"), default="A*",
                        help="agente de procura contra o qual jogar (predefinição: A*)")
    parser.add_argument("--side", choices=("white", "black"), default="white",
                        help="cor do jogador humano (predefinição: white)")
    parser.add_argument("--time-limit", type=float, default=0.1,
                        help="orçamento em segundos por jogada do bot (predefinição: 0.1)")
    parser.add_argument("--depth", type=int, default=8,
                        help="profundidade máxima do bot (predefinição: 8)")
    parser.add_argument("--pgn", type=Path, default=None,
                        help="caminho opcional para guardar a partida em PGN")
    args = parser.parse_args()
    if args.time_limit <= 0 or args.depth < 1:
        parser.error("--time-limit e --depth têm de ser positivos")

    human_color = chess.WHITE if args.side == "white" else chess.BLACK
    bot_color = not human_color
    board = chess.Board()
    game = chess.pgn.Game()
    game.headers["Event"] = "Tema 4 - Jogo contra agente de procura"
    game.headers["White"] = "Jogador humano" if human_color else f"{args.bot} (minimax)"
    game.headers["Black"] = f"{args.bot} (minimax)" if human_color else "Jogador humano"
    game.headers["BotStrategy"] = args.bot
    game.headers["BotTimeLimitPerMove"] = f"{args.time_limit:.3f}s"
    game.headers["BotMaxSearchDepth"] = str(args.depth)

    print(f"A jogar contra {args.bot} (minimax), limite {args.time_limit:g}s por lance.")
    print("Escreve um lance em SAN (e4, Nf3, O-O) ou UCI (e2e4). Escreve 'sair' para terminar.")
    node = game
    show_board(board)

    while not board.is_game_over(claim_draw=True):
        if board.turn == bot_color:
            san = board.san
            move, nodes, completed_depth = choose_move(
                board, board.turn, args.bot, args.depth, args.time_limit
            )
            move_san = san(move)
            node = node.add_variation(move)
            node.comment = f"{args.bot}; profundidade {completed_depth}/{args.depth}; nós {nodes}"
            print(f"{args.bot}: {move_san} (profundidade {completed_depth}, {nodes} nós)")
            board.push(move)
            show_board(board)
            continue

        try:
            text = input("A tua jogada: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nPartida interrompida.")
            break
        if text.lower() in {"sair", "quit", "exit", "resign", "desisto"}:
            print("Partida terminada pelo jogador.")
            break
        try:
            move = parse_human_move(board, text)
        except ValueError as exc:
            print(f"Jogada inválida: {exc}")
            continue
        san = board.san(move)
        node = node.add_variation(move)
        board.push(move)
        print(f"Jogador: {san}")
        show_board(board)

    outcome = board.outcome(claim_draw=True)
    if outcome:
        if outcome.winner is None:
            game.headers["Result"] = "1/2-1/2"
            print(f"Empate ({outcome.termination.name.lower()}).")
        elif outcome.winner == human_color:
            game.headers["Result"] = "1-0" if human_color else "0-1"
            print("Ganhaste!")
        else:
            game.headers["Result"] = "0-1" if human_color else "1-0"
            print(f"{args.bot} ganhou.")
    else:
        game.headers["Result"] = "*"

    if args.pgn:
        args.pgn.parent.mkdir(parents=True, exist_ok=True)
        args.pgn.write_text(
            game.accept(chess.pgn.StringExporter(headers=True, variations=False, comments=True)),
            encoding="utf-8",
        )
        print(f"PGN guardado em: {args.pgn}")


if __name__ == "__main__":
    main()
