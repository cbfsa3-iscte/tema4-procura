"""Gera gráficos SVG sem dependências externas, a partir dos CSVs de main.py."""
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from html import escape
from pathlib import Path
from statistics import mean

COLORS = {"BFS": "#3569a8", "DFS": "#e08b36", "A*": "#4a9b70"}


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def grouped_bars(path: Path, title: str, ylabel: str, labels: list[str],
                 series: list[tuple[str, list[float], str]]) -> None:
    width, height = 1000, 520
    left, right, top, bottom = 90, 30, 75, 100
    chart_w, chart_h = width - left - right, height - top - bottom
    maximum = max((max(values, default=0) for _, values, _ in series), default=1) or 1
    slot = chart_w / max(1, len(labels))
    bar_w = min(58, slot * .72 / max(1, len(series)))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             f'<text x="{width/2}" y="38" text-anchor="middle" font-family="Arial" font-size="23" font-weight="bold">{escape(title)}</text>',
             f'<text x="22" y="{top+chart_h/2}" transform="rotate(-90 22 {top+chart_h/2})" text-anchor="middle" font-family="Arial" font-size="15">{escape(ylabel)}</text>',
             f'<line x1="{left}" y1="{top+chart_h}" x2="{width-right}" y2="{top+chart_h}" stroke="#444"/>']
    for tick in range(6):
        value = maximum * tick / 5
        y = top + chart_h - chart_h * tick / 5
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" stroke="#ddd"/>')
        parts.append(f'<text x="{left-10}" y="{y+5:.1f}" text-anchor="end" font-family="Arial" font-size="12">{value:.0f}</text>')
    for i, label in enumerate(labels):
        group_w = bar_w * len(series)
        start_x = left + i * slot + (slot - group_w) / 2
        for j, (name, values, color) in enumerate(series):
            value = values[i] if i < len(values) else 0
            bar_h = chart_h * value / maximum
            x = start_x + j * bar_w
            y = top + chart_h - bar_h
            parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w-3:.1f}" height="{bar_h:.1f}" fill="{color}"><title>{escape(name)} — {escape(label)}: {value:.2f}</title></rect>')
        parts.append(f'<text x="{left+i*slot+slot/2:.1f}" y="{top+chart_h+24}" text-anchor="middle" font-family="Arial" font-size="13">{escape(label)}</text>')
    legend_x = left
    for name, _, color in series:
        parts.append(f'<rect x="{legend_x}" y="{height-32}" width="14" height="14" fill="{color}"/>')
        parts.append(f'<text x="{legend_x+20}" y="{height-20}" font-family="Arial" font-size="13">{escape(name)}</text>')
        legend_x += 120
    parts.append('</svg>')
    path.write_text("\n".join(parts), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Criar gráficos comparativos em SVG")
    parser.add_argument("--input", type=Path, default=Path("resultados"))
    parser.add_argument("--output", type=Path, default=Path("resultados/graficos"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = read_csv(args.input / "procura.csv")
    if rows:
        problems = sorted({r["problem"] for r in rows})
        algs = ("BFS", "DFS", "A*")
        expanded = [(a, [mean(int(r["expanded"]) for r in rows if r["problem"] == p and r["algorithm"] == a) for p in problems], COLORS[a]) for a in algs]
        grouped_bars(args.output / "nos_expandidos.svg", "Nós expandidos por algoritmo e problema", "Média de nós expandidos", problems, expanded)
        costs: dict[tuple[str, str], list[float]] = defaultdict(list)
        for row in rows:
            if row["path_cost"]:
                costs[(row["problem"], row["algorithm"])].append(float(row["path_cost"]))
        cost_series = [(a, [mean(costs[(p, a)]) if costs[(p, a)] else 0 for p in problems], COLORS[a]) for a in algs]
        grouped_bars(args.output / "custo_caminho.svg", "Custo médio dos caminhos encontrados", "Custo acumulado", problems, cost_series)

    games = read_csv(args.input / "4emlinha.csv")
    if games:
        totals = {s: {"Vitórias": 0, "Empates": 0, "Derrotas": 0} for s in COLORS}
        for row in games:
            a, b, result = row["strategy_1"], row["strategy_2"], row["result"]
            if result == "draw":
                totals[a]["Empates"] += 1
                totals[b]["Empates"] += 1
            elif result == "player_1":
                totals[a]["Vitórias"] += 1
                totals[b]["Derrotas"] += 1
            else:
                totals[a]["Derrotas"] += 1
                totals[b]["Vitórias"] += 1
        outcomes = (("Vitórias", "#4a9b70"), ("Empates", "#8b8b8b"), ("Derrotas", "#c85b56"))
        series = [(name, [totals[s][name] for s in COLORS], color) for name, color in outcomes]
        grouped_bars(args.output / "torneio_4emlinha.svg", "Resultados acumulados no torneio de 4-em-linha", "Resultados", list(COLORS), series)

    chess_games = read_csv(args.input / "xadrez.csv")
    if chess_games:
        totals = {s: {"Vitórias": 0, "Empates": 0, "Derrotas": 0} for s in COLORS}
        for row in chess_games:
            a, b, result = row["strategy_1"], row["strategy_2"], row["result"]
            if result == "draw":
                totals[a]["Empates"] += 1
                totals[b]["Empates"] += 1
            elif result == "player_1":
                totals[a]["Vitórias"] += 1
                totals[b]["Derrotas"] += 1
            else:
                totals[a]["Derrotas"] += 1
                totals[b]["Vitórias"] += 1
        outcomes = (("Vitórias", "#4a9b70"), ("Empates", "#8b8b8b"), ("Derrotas", "#c85b56"))
        series = [(name, [totals[s][name] for s in COLORS], color) for name, color in outcomes]
        grouped_bars(args.output / "torneio_xadrez.svg", "Resultados acumulados no torneio de xadrez", "Resultados", list(COLORS), series)

    game_rows = (("4-em-linha", read_csv(args.input / "4emlinha.csv")),
                 ("xadrez", read_csv(args.input / "xadrez.csv")))
    depth_series = []
    for strategy, color in COLORS.items():
        values = []
        for _, rows in game_rows:
            weighted_depth, total_turns = 0.0, 0
            for row in rows:
                for player_number in (1, 2):
                    if row[f"strategy_{player_number}"] == strategy:
                        turns = int(row[f"turns_player_{player_number}"])
                        weighted_depth += float(row[f"mean_depth_player_{player_number}"]) * turns
                        total_turns += turns
            values.append(weighted_depth / total_turns if total_turns else 0)
        depth_series.append((strategy, values, color))
    if any(rows for _, rows in game_rows):
        grouped_bars(args.output / "profundidade_media.svg", "Profundidade média concluída com o mesmo limite temporal", "Plies pesquisados", [name for name, _ in game_rows], depth_series)
    print(f"Gráficos guardados em {args.output}")


if __name__ == "__main__":
    main()
