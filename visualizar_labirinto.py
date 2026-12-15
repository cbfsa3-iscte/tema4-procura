"""Cria um GIF comparativo da exploração de BFS, DFS e A* num labirinto."""
from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from problems import make_maze
from reference_data import load_reference_mazes
from search import astar, bfs, dfs

ROOT = Path(__file__).resolve().parent
COLORS = {
    "BFS": (62, 132, 201),
    "DFS": (238, 164, 71),
    "A*": (75, 166, 119),
}
BG = (248, 249, 251)
WALL = (50, 57, 68)
OPEN = (255, 255, 255)
START = (72, 173, 101)
GOAL = (220, 84, 84)
PATH = (247, 215, 83)
TEXT = (35, 40, 48)


def load_font(size: int, bold: bool = False):
    candidates = (["arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else
                  ["arial.ttf", "DejaVuSans.ttf"])
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render_frame(maze, traces, results, step: int, cell: int, padding: int, header: int,
                 panel_gap: int, footer: int) -> Image.Image:
    size = maze.width * cell
    panel_w = size + padding * 2
    panel_h = header + size + footer
    image = Image.new("RGB", (panel_w * 3 + panel_gap * 2, panel_h), BG)
    draw = ImageDraw.Draw(image)
    title_font = load_font(20, True)
    body_font = load_font(14)
    small_font = load_font(12)

    for index, (name, trace) in enumerate(traces.items()):
        x0 = index * (panel_w + panel_gap)
        bx = x0 + padding
        by = header
        expanded_count = min(step, len(trace))
        expanded = set(trace[:expanded_count])
        result = results[name]
        path = set(result.path) if result.found and expanded_count >= len(trace) else set()

        draw.text((x0 + panel_w / 2, 19), name, fill=COLORS[name], font=title_font, anchor="mt")
        draw.rounded_rectangle((bx - 2, by - 2, bx + size + 2, by + size + 2),
                               radius=5, fill=(220, 224, 230))
        for r in range(maze.height):
            for c in range(maze.width):
                coord = (r, c)
                x1, y1 = bx + c * cell, by + r * cell
                x2, y2 = x1 + cell - 1, y1 + cell - 1
                fill = WALL if coord in maze.walls else OPEN
                if coord in expanded:
                    fill = COLORS[name]
                if coord in path:
                    fill = PATH
                if coord == maze.start:
                    fill = START
                elif coord == maze.goal:
                    fill = GOAL
                draw.rectangle((x1, y1, x2, y2), fill=fill)

        finished = expanded_count >= len(trace)
        status = (f"Exploradas: {expanded_count}/{len(trace)}" if not finished else
                  f"Nós expandidos: {result.expanded}   |   Caminho: {max(0, len(result.path)-1)} passos")
        draw.text((x0 + panel_w / 2, by + size + 12), status,
                  fill=TEXT, font=small_font, anchor="mt")
        if finished:
            draw.text((x0 + panel_w / 2, by + size + 32), "Saída encontrada",
                      fill=TEXT, font=body_font, anchor="mt")
    return image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance", type=int, default=6,
                        help="índice da instância: 1–12 no gerador local ou 1–210 no Excel do docente")
    parser.add_argument("--reference-data", type=Path,
                        help="Excel do docente; permite animar os labirintos fornecidos")
    parser.add_argument("--output", type=Path,
                        default=ROOT / "resultados" / "graficos" / "labirinto_bfs_dfs_astar.gif")
    parser.add_argument("--fps", type=int, default=8, help="velocidade do GIF")
    args = parser.parse_args()
    if args.instance < 1:
        parser.error("--instance tem de ser pelo menos 1")
    if args.fps < 1:
        parser.error("--fps tem de ser pelo menos 1")

    if args.reference_data:
        reference_mazes = load_reference_mazes(args.reference_data)
        if args.instance > len(reference_mazes):
            parser.error(f"--instance tem de estar entre 1 e {len(reference_mazes)}")
        selected = reference_mazes[args.instance-1]
        maze = selected["maze"]
        instance_label = selected["id"]
    else:
        if args.instance > 12:
            parser.error("sem --reference-data, --instance tem de estar entre 1 e 12")
        size = 7 + args.instance
        maze = make_maze(999 + args.instance, width=size, height=size)
        instance_label = f"gerado {args.instance}"
    goal = lambda state: state == maze.goal
    traces: dict[str, list[tuple[int, int]]] = {name: [] for name in ("BFS", "DFS", "A*")}
    results = {
        "BFS": bfs(maze.start, goal, maze.successors, on_expand=traces["BFS"].append),
        "DFS": dfs(maze.start, goal, maze.successors, on_expand=traces["DFS"].append),
        "A*": astar(maze.start, goal, maze.successors, maze.heuristic,
                    on_expand=traces["A*"].append),
    }
    frame_count = max(len(trace) for trace in traces.values())
    size = max(maze.height, maze.width)
    cell = max(17, min(34, 400 // size))
    frames = [render_frame(maze, traces, results, step, cell, 22, 42, 18, 54)
              for step in range(1, frame_count + 1)]
    # Pausa no resultado final para facilitar a leitura do caminho encontrado.
    frames.extend([frames[-1]] * 10)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(args.output, save_all=True, append_images=frames[1:],
                   duration=1000 // args.fps, loop=0, optimize=True)
    print(f"GIF: {args.output}")
    print(f"Instancia {instance_label}: {maze.height}x{maze.width}; " + "; ".join(
        f"{name}: {results[name].expanded} nós, {len(results[name].path)-1} passos"
        for name in traces))


if __name__ == "__main__":
    main()
