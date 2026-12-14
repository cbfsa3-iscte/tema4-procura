"""Compare chess tournament results at two per-move budgets."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path


AGENTS = ("BFS", "DFS", "A*")


def load(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def summarize(rows: list[dict[str, str]]) -> tuple[dict, dict, dict, float]:
    turns = Counter()
    depth_sum = Counter()
    nodes = Counter()
    thinking_time = Counter()
    cross_results = {agent: Counter() for agent in AGENTS}
    matchups: dict[tuple[str, str], Counter] = defaultdict(Counter)

    for row in rows:
        a, b = row["strategy_1"], row["strategy_2"]
        if a != b:
            key = (a, b)
            outcome = row["result"]
            if outcome == "draw":
                matchups[key]["draws"] += 1
                for agent in (a, b):
                    cross_results[agent]["draws"] += 1
            else:
                winner = a if outcome == "player_1" else b
                matchups[key]["wins_a" if winner == a else "wins_b"] += 1
                cross_results[winner]["wins"] += 1
                loser = b if winner == a else a
                cross_results[loser]["losses"] += 1

        for index, agent in ((1, a), (2, b)):
            count = int(row[f"turns_player_{index}"])
            turns[agent] += count
            depth_sum[agent] += float(row[f"mean_depth_player_{index}"]) * count
            nodes[agent] += int(row[f"nodes_player_{index}"])
            thinking_time[agent] += float(row[f"seconds_per_move_player_{index}"]) * count

    metrics = {
        agent: {
            "depth": depth_sum[agent] / turns[agent],
            "nodes_per_turn": nodes[agent] / turns[agent],
            "seconds_per_turn": thinking_time[agent] / turns[agent],
            "cross_score": (
                cross_results[agent]["wins"] + 0.5 * cross_results[agent]["draws"]
            ) / sum(cross_results[agent].values()),
            "cross_results": cross_results[agent],
        }
        for agent in AGENTS
    }
    elapsed = sum(float(row["elapsed_seconds"]) for row in rows)
    return metrics, matchups, cross_results, elapsed


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", type=Path, default=Path("resultados/xadrez.csv"))
    parser.add_argument("--extra-time", type=Path, default=Path("resultados/xadrez_1s/xadrez.csv"))
    parser.add_argument("--output", type=Path,
                        default=Path("resultados/comparacao_xadrez_0.1s_1s.md"))
    args = parser.parse_args()

    baseline = load(args.baseline)
    extra = load(args.extra_time)
    base_metrics, base_matches, _, base_elapsed = summarize(baseline)
    extra_metrics, extra_matches, _, extra_elapsed = summarize(extra)

    lines = [
        "# Comparação do torneio de xadrez: 0,1 s vs 1 s por jogada", "",
        f"- Partidas por condição: {len(baseline)} e {len(extra)}",
        f"- Tempo total medido: {base_elapsed / 60:.1f} min a 0,1 s; "
        f"{extra_elapsed / 60:.1f} min a 1 s ({extra_elapsed / base_elapsed:.1f}×).",
        "- Todos os pares e alternâncias de cor foram repetidos; profundidade máxima 8.", "",
        "## Profundidade e resultados contra estratégias diferentes", "",
        "| Bot | Profundidade (0,1 s) | Profundidade (1 s) | Variação | Nós/turno (0,1 s) | Nós/turno (1 s) | W-D-L (0,1 s) | Pontuação (0,1 s) | W-D-L (1 s) | Pontuação (1 s) | Variação da pontuação |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for agent in AGENTS:
        m0, m1 = base_metrics[agent], extra_metrics[agent]
        r0, r1 = m0["cross_results"], m1["cross_results"]
        wdl0 = f"{r0['wins']}-{r0['draws']}-{r0['losses']}"
        wdl1 = f"{r1['wins']}-{r1['draws']}-{r1['losses']}"
        score0, score1 = m0["cross_score"], m1["cross_score"]
        lines.append(
            f"| {agent} | {m0['depth']:.2f} | {m1['depth']:.2f} | "
            f"+{m1['depth'] - m0['depth']:.2f} | {m0['nodes_per_turn']:.0f} | "
            f"{m1['nodes_per_turn']:.0f} | {wdl0} | {score0:.1%} | "
            f"{wdl1} | {score1:.1%} | {(score1 - score0) * 100:+.1f} pp |"
        )

    lines += [
        "", "## Confrontos diretos (vitórias da estratégia 1 – empates – vitórias da estratégia 2)", "",
        "| Par | 0,1 s | 1 s |", "|---|---:|---:|",
    ]
    for pair in (("BFS", "DFS"), ("BFS", "A*"), ("DFS", "A*")):
        out = []
        for table in (base_matches, extra_matches):
            c = table[pair]
            out.append(f"{c['wins_a']}-{c['draws']}-{c['wins_b']}")
        lines.append(f"| {pair[0]} vs {pair[1]} | {out[0]} | {out[1]} |")

    lines += [
        "", "## Leitura", "",
        "A* teve o maior aumento médio de profundidade e melhorou a pontuação contra os "
        "outros dois agentes. BFS também aumentou a profundidade e melhorou ligeiramente. "
        "DFS pesquisou mais fundo, mas a sua pontuação contra os outros caiu neste conjunto.",
        "Cada agente disputou 20 jogos contra estratégias diferentes em cada condição; são "
        "amostras pequenas. Os resultados mostram o que aconteceu nestas partidas e não "
        "demonstram que a ordem de exploração produzirá o mesmo efeito noutros jogos, "
        "limites de tempo ou posições iniciais.",
        "A coluna de pontuação atribui 1 ponto à vitória e 0,5 ao empate, contando apenas "
        "partidas entre estratégias diferentes. A profundidade média usa todos os jogos e "
        "pondera cada média pelo número de turnos do agente.", "",
    ]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Comparison: {args.output}")
    print(f"Tempo total: {base_elapsed / 60:.1f} min vs {extra_elapsed / 60:.1f} min")
    for agent in AGENTS:
        print(
            f"{agent}: depth {base_metrics[agent]['depth']:.2f} -> "
            f"{extra_metrics[agent]['depth']:.2f}; score cross "
            f"{base_metrics[agent]['cross_score']:.1%} -> {extra_metrics[agent]['cross_score']:.1%}"
        )


if __name__ == "__main__":
    main()
