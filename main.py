"""CLI para experiências reproduzíveis do Tema 4."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
from statistics import mean

from connect4 import PAIRS, play_game
from chess_game import PAIRS as CHESS_PAIRS, play_game as play_chess_game
from problems import GOAL, make_maze, make_puzzle, make_routes, puzzle_heuristic, puzzle_successors
from search import astar, bfs, dfs


def run_path_problems(instances: int, output: Path,
                      selected: set[str] | None = None) -> list[dict]:
    rows: list[dict] = []
    selected = selected or {"labirinto", "puzzle8", "rotas"}
    for i in range(instances):
        # Cada instância sobe um nível: grelha maior, mais passos de mistura,
        # ou grafo de rotas com mais cidades.
        maze_size = 8 + i
        cases = []
        if "labirinto" in selected:
            maze = make_maze(1000 + i, width=maze_size, height=maze_size)
            cases.append(("labirinto", maze.start, lambda s, p=maze: s == p.goal,
                          maze.successors, maze.heuristic))
        if "puzzle8" in selected:
            puzzle = make_puzzle(3000 + i, scramble_moves=8 + 2 * i)
            cases.append(("puzzle8", puzzle, lambda s: s == GOAL,
                          puzzle_successors, puzzle_heuristic))
        if "rotas" in selected:
            route_size = 3 + i // 4
            route = make_routes(2000 + i, rows=route_size, cols=route_size + 1)
            cases.append(("rotas", route.start, lambda s, p=route: s == p.goal,
                          route.successors, route.heuristic))
        for problem, start, goal, successors, heuristic in cases:
            for result in (bfs(start, goal, successors), dfs(start, goal, successors),
                           astar(start, goal, successors, heuristic)):
                rows.append({"problem": problem, "instance": i + 1, "difficulty": i + 1,
                             "algorithm": result.algorithm,
                             "found": result.found, "expanded": result.expanded,
                             "generated": result.generated,
                             "path_steps": max(0, len(result.path) - 1) if result.found else "",
                             "path_cost": result.cost if result.found else "",
                             "elapsed_seconds": f"{result.elapsed_seconds:.8f}"})
    return rows


def run_reference_path_problems(puzzle_instances: int, workbook_path: Path) -> list[dict]:
    """Use todas as instâncias oficiais disponíveis e manter o puzzle gerado do projeto."""
    from reference_data import load_reference_mazes, load_reference_routes

    rows = []

    def run_case(problem, instance_id, difficulty, start, goal, successors, heuristic,
                 source, ref_steps=None, ref_cost=None, ref_path=None):
        searches = (("BFS", lambda: bfs(start, goal, successors)),
                    ("DFS", lambda: dfs(start, goal, successors)),
                    ("A*", lambda: astar(start, goal, successors, heuristic)))
        for _, execute in searches:
            result = execute()
            rows.append({
                "problem": problem, "instance": instance_id, "difficulty": difficulty,
                "algorithm": result.algorithm, "found": result.found,
                "expanded": result.expanded, "generated": result.generated,
                "path_steps": max(0, len(result.path)-1) if result.found else "",
                "path_cost": result.cost if result.found else "",
                "elapsed_seconds": f"{result.elapsed_seconds:.8f}",
                "source": source,
                "reference_steps": "" if ref_steps is None else ref_steps,
                "reference_cost": "" if ref_cost is None else ref_cost,
                "reference_path": "" if ref_path is None else ref_path,
            })

    for item in load_reference_mazes(workbook_path):
        maze = item["maze"]
        run_case("labirinto", item["id"], item["difficulty"], maze.start,
                 lambda state, m=maze: state == m.goal, maze.successors, maze.heuristic,
                 "docente", item["reference_steps"], item["reference_cost"])

    for i in range(puzzle_instances):
        puzzle = make_puzzle(3000+i, scramble_moves=8+2*i)
        run_case("puzzle8", i+1, 8+2*i, puzzle, lambda state: state == GOAL,
                 puzzle_successors, puzzle_heuristic, "gerado_pelo_grupo")

    for item in load_reference_routes(workbook_path):
        route = item["route"]
        run_case("rotas", item["id"], item["difficulty"], route.start,
                 lambda state, r=route: state == r.goal, route.successors, route.heuristic,
                 "docente", item["reference_steps"], item["reference_cost"],
                 item["reference_path"])
    return rows


def run_tournaments(games_per_pair: int, depth: int, time_limit: float) -> list[dict]:
    rows = []
    for a, b in PAIRS:
        for repetition in range(games_per_pair):
            first = 1 if repetition % 2 == 0 else 2
            result = play_game(a, b, first, depth, time_limit)
            rows.append({"strategy_1": a, "strategy_2": b, "first_player": first,
                         "winner": result.winner,
                         "result": "draw" if result.winner == 0 else f"player_{result.winner}",
                         "plies": result.plies, "expanded": result.expanded,
                         "nodes_player_1": result.nodes_by_player[0],
                         "nodes_player_2": result.nodes_by_player[1],
                         "turns_player_1": result.turns_by_player[0],
                         "turns_player_2": result.turns_by_player[1],
                         "mean_depth_player_1": f"{result.depths_by_player[0] / max(1, result.turns_by_player[0]):.2f}",
                         "mean_depth_player_2": f"{result.depths_by_player[1] / max(1, result.turns_by_player[1]):.2f}",
                         "seconds_per_move_player_1": f"{result.seconds_by_player[0] / max(1, result.turns_by_player[0]):.6f}",
                         "seconds_per_move_player_2": f"{result.seconds_by_player[1] / max(1, result.turns_by_player[1]):.6f}",
                         "time_limit_seconds": time_limit,
                         "mean_completed_depth": f"{result.completed_depth_total / max(1, result.plies):.2f}",
                         "elapsed_seconds": f"{result.elapsed_seconds:.8f}"})
    return rows


def run_chess_tournaments(games_per_pair: int, depth: int, time_limit: float) -> tuple[list[dict], list[str]]:
    rows = []
    pgns = []
    for a, b in CHESS_PAIRS:
        for repetition in range(games_per_pair):
            white_player = 1 if repetition % 2 == 0 else 2
            result = play_chess_game(a, b, white_player, depth, time_limit,
                                     round_label=f"{a}-{b}, jogo {repetition + 1}")
            pgns.append(result.pgn)
            rows.append({"strategy_1": a, "strategy_2": b, "white_player": white_player,
                         "winner": result.winner,
                         "result": "draw" if result.winner == 0 else f"player_{result.winner}",
                         "termination": result.termination, "plies": result.plies,
                         "expanded": result.expanded,
                         "nodes_player_1": result.nodes_by_player[0],
                         "nodes_player_2": result.nodes_by_player[1],
                         "turns_player_1": result.turns_by_player[0],
                         "turns_player_2": result.turns_by_player[1],
                         "mean_depth_player_1": f"{result.depths_by_player[0] / max(1, result.turns_by_player[0]):.2f}",
                         "mean_depth_player_2": f"{result.depths_by_player[1] / max(1, result.turns_by_player[1]):.2f}",
                         "seconds_per_move_player_1": f"{result.seconds_by_player[0] / max(1, result.turns_by_player[0]):.6f}",
                         "seconds_per_move_player_2": f"{result.seconds_by_player[1] / max(1, result.turns_by_player[1]):.6f}",
                         "time_limit_seconds": time_limit,
                         "mean_completed_depth": f"{result.completed_depth_total / max(1, result.plies):.2f}",
                         "elapsed_seconds": f"{result.elapsed_seconds:.8f}"})
    return rows, pgns


def save_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if rows:
        with path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Comparação de estratégias para o Tema 4")
    parser.add_argument("--problem", choices=("all", "search", "maze", "puzzle", "routes", "connect4", "chess"), default="all")
    parser.add_argument("--instances", type=int, default=12, help="instâncias por problema de caminho")
    parser.add_argument("--reference-data", type=Path,
                        help="Excel do docente: usa os labirintos e consultas de rotas fornecidos")
    parser.add_argument("--games", type=int, default=10, help="jogos por par do torneio")
    parser.add_argument("--depth", type=int, default=8, help="profundidade máxima minimax no 4-em-linha")
    parser.add_argument("--chess-depth", type=int, default=8, help="profundidade máxima minimax no xadrez")
    parser.add_argument("--time-limit", type=float, default=0.1, help="segundos máximos por jogada no 4-em-linha")
    parser.add_argument("--chess-time-limit", type=float, default=0.1, help="segundos máximos por jogada no xadrez")
    parser.add_argument("--output", type=Path, default=Path("resultados"))
    args = parser.parse_args()
    if (args.instances < 1 or args.games < 1 or args.depth < 1 or args.chess_depth < 1
            or args.time_limit <= 0 or args.chess_time_limit <= 0):
        parser.error("instâncias, jogos, profundidades e limites de tempo têm de ser positivos")
    if args.problem in ("all", "search", "maze", "puzzle", "routes"):
        wanted = {"maze": "labirinto", "puzzle": "puzzle8", "routes": "rotas"}
        selected = ({wanted[args.problem]} if args.problem in wanted else
                    {"labirinto", "puzzle8", "rotas"})
        rows = (run_reference_path_problems(args.instances, args.reference_data)
                if args.reference_data else run_path_problems(args.instances, args.output, selected))
        save_csv(args.output / "procura.csv", rows)
        for problem in sorted({r["problem"] for r in rows}):
            for algorithm in ("BFS", "DFS", "A*"):
                subset = [r for r in rows if r["problem"] == problem and r["algorithm"] == algorithm]
                print(f"{problem:10} {algorithm:3} sucesso={sum(r['found'] for r in subset)}/{len(subset)} "
                      f"média_nós={mean(r['expanded'] for r in subset):.1f}")
    if args.problem in ("all", "connect4"):
        games = run_tournaments(args.games, args.depth, args.time_limit)
        save_csv(args.output / "4emlinha.csv", games)
        print(f"4-em-linha: {len(games)} jogos guardados em {args.output / '4emlinha.csv'}")
    if args.problem in ("all", "chess"):
        games, pgns = run_chess_tournaments(args.games, args.chess_depth, args.chess_time_limit)
        save_csv(args.output / "xadrez.csv", games)
        pgn_path = args.output / "xadrez.pgn"
        pgn_path.parent.mkdir(parents=True, exist_ok=True)
        pgn_path.write_text("\n\n".join(pgns) + "\n", encoding="utf-8")
        print(f"Xadrez: {len(games)} jogos guardados em {args.output / 'xadrez.csv'}")
        print(f"PGN: {pgn_path}")


if __name__ == "__main__":
    main()
