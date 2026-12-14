"""Estimate relative Elo ratings from the chess tournament CSV."""

from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path


def estimate_elo(rows: list[dict[str, str]]) -> tuple[dict[str, float], list[dict]]:
    agents = sorted({row[key] for row in rows for key in ("strategy_1", "strategy_2")})
    pair_data: dict[tuple[str, str], dict[str, float]] = defaultdict(
        lambda: {"games": 0, "score_a": 0.0, "wins_a": 0, "draws": 0, "wins_b": 0}
    )

    for row in rows:
        a, b = row["strategy_1"], row["strategy_2"]
        if a == b:
            continue  # Same-agent matches do not estimate a rating difference.
        key = tuple(sorted((a, b)))
        item = pair_data[key]
        item["games"] += 1
        outcome = row["result"]
        if outcome == "draw":
            item["score_a"] += 0.5
            item["draws"] += 1
        else:
            winner = a if outcome == "player_1" else b
            if winner == key[0]:
                item["score_a"] += 1
                item["wins_a"] += 1
            else:
                item["wins_b"] += 1

    # Maximum-likelihood fit to the Elo expected-score curve. Draws count as
    # half a point, which is the standard Elo scoring convention.
    anchor = agents[-1]
    free_agents = agents[:-1]
    ratings = {agent: 0.0 for agent in agents}
    k = math.log(10) / 400

    for _ in range(100):
        gradient = [0.0] * len(free_agents)
        information = [[0.0] * len(free_agents) for _ in free_agents]
        for (a, b), data in pair_data.items():
            n = data["games"]
            observed = data["score_a"] / n
            expected = 1 / (1 + math.exp(-k * (ratings[a] - ratings[b])))
            weight = n * expected * (1 - expected) * k * k
            delta = n * (observed - expected) * k
            if a != anchor:
                i = free_agents.index(a)
                gradient[i] += delta
                information[i][i] += weight
            if b != anchor:
                j = free_agents.index(b)
                gradient[j] -= delta
                information[j][j] += weight
            if a != anchor and b != anchor:
                i, j = free_agents.index(a), free_agents.index(b)
                information[i][j] -= weight
                information[j][i] -= weight

        # Solve the at-most-2D Newton system (three agents in this project).
        if len(free_agents) == 1:
            steps = [gradient[0] / information[0][0]]
        elif len(free_agents) == 2:
            h00, h01 = information[0]
            h10, h11 = information[1]
            determinant = h00 * h11 - h01 * h10
            steps = [
                (gradient[0] * h11 - gradient[1] * h01) / determinant,
                (gradient[1] * h00 - gradient[0] * h10) / determinant,
            ]
        else:
            raise ValueError("Este estimador espera no máximo três estratégias.")

        for agent, step in zip(free_agents, steps):
            ratings[agent] += step
        if sum(abs(step) for step in steps) < 1e-8:
            break

    mean_rating = sum(ratings.values()) / len(ratings)
    centered = {agent: ratings[agent] - mean_rating + 1200 for agent in agents}

    matchups = []
    for (a, b), data in sorted(pair_data.items()):
        n = data["games"]
        score_a = data["score_a"] / n
        expected_a = 1 / (1 + 10 ** ((centered[b] - centered[a]) / 400))
        matchups.append({
            "a": a, "b": b, **data,
            "score_a_rate": score_a,
            "expected_a_rate": expected_a,
        })
    return centered, matchups


def fit_anchored_elo(rows: list[dict[str, str]], calibration: list[dict[str, str]],
                     reference_rating: float = 1320) -> tuple[dict[str, float], list[dict]]:
    agents = sorted({row[key] for row in rows for key in ("strategy_1", "strategy_2")})
    reference = "Stockfish Lite (UCI_Elo 1320)"
    pairs: dict[tuple[str, str], dict[str, float]] = defaultdict(
        lambda: {"games": 0, "score_a": 0.0, "wins_a": 0, "draws": 0, "wins_b": 0}
    )

    for row in rows:
        a, b = row["strategy_1"], row["strategy_2"]
        if a == b:
            continue
        key = tuple(sorted((a, b)))
        data = pairs[key]
        data["games"] += 1
        if row["result"] == "draw":
            data["score_a"] += 0.5
            data["draws"] += 1
        else:
            winner = a if row["result"] == "player_1" else b
            if winner == key[0]:
                data["score_a"] += 1
                data["wins_a"] += 1
            else:
                data["wins_b"] += 1

    for row in calibration:
        agent = row["agent"]
        key = tuple(sorted((agent, reference)))
        data = pairs[key]
        data["games"] += 1
        score = float(row["bot_score"])
        data["score_a"] += score if key[0] == agent else 1 - score
        if score == 0.5:
            data["draws"] += 1
        elif score == 1:
            (data.__setitem__("wins_a", data["wins_a"] + 1) if key[0] == agent
             else data.__setitem__("wins_b", data["wins_b"] + 1))
        else:
            (data.__setitem__("wins_b", data["wins_b"] + 1) if key[0] == agent
             else data.__setitem__("wins_a", data["wins_a"] + 1))

    free = agents
    ratings = {agent: reference_rating for agent in agents}
    ratings[reference] = reference_rating
    k = math.log(10) / 400

    def solve(matrix: list[list[float]], vector: list[float]) -> list[float]:
        augmented = [row[:] + [vector[i]] for i, row in enumerate(matrix)]
        size = len(vector)
        for column in range(size):
            pivot = max(range(column, size), key=lambda row: abs(augmented[row][column]))
            augmented[column], augmented[pivot] = augmented[pivot], augmented[column]
            divisor = augmented[column][column]
            for j in range(column, size + 1):
                augmented[column][j] /= divisor
            for row in range(size):
                if row == column:
                    continue
                factor = augmented[row][column]
                for j in range(column, size + 1):
                    augmented[row][j] -= factor * augmented[column][j]
        return [augmented[i][size] for i in range(size)]

    for _ in range(100):
        gradient = [0.0] * len(free)
        information = [[0.0] * len(free) for _ in free]
        for (a, b), data in pairs.items():
            n = data["games"]
            observed = data["score_a"] / n
            expected = 1 / (1 + math.exp(-k * (ratings[a] - ratings[b])))
            weight = n * expected * (1 - expected) * k * k
            delta = n * (observed - expected) * k
            ia = free.index(a) if a in free else None
            ib = free.index(b) if b in free else None
            if ia is not None:
                gradient[ia] += delta
                information[ia][ia] += weight
            if ib is not None:
                gradient[ib] -= delta
                information[ib][ib] += weight
            if ia is not None and ib is not None:
                information[ia][ib] -= weight
                information[ib][ia] -= weight
        steps = solve(information, gradient)
        for agent, step in zip(free, steps):
            ratings[agent] += step
        if sum(abs(step) for step in steps) < 1e-8:
            break

    summary = []
    for (a, b), data in sorted(pairs.items()):
        n = data["games"]
        observed = data["score_a"] / n
        expected = 1 / (1 + 10 ** ((ratings[b] - ratings[a]) / 400))
        summary.append({"a": a, "b": b, **data,
                        "score_a_rate": observed, "expected_a_rate": expected})
    return ratings, summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("resultados/xadrez.csv"))
    parser.add_argument("--calibration", type=Path, default=Path("resultados/calibracao_stockfish_1320.csv"))
    parser.add_argument("--output", type=Path, default=Path("resultados/elo_xadrez.md"))
    args = parser.parse_args()
    with args.input.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    with args.calibration.open(encoding="utf-8-sig", newline="") as file:
        calibration = list(csv.DictReader(file))

    relative_ratings, matchups = estimate_elo(rows)
    anchored_ratings, anchored_matchups = fit_anchored_elo(rows, calibration)
    reference = "Stockfish Lite (UCI_Elo 1320)"
    direct_scores: dict[str, list[float]] = defaultdict(list)
    for row in calibration:
        direct_scores[row["agent"]].append(float(row["bot_score"]))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Estimativa Elo — torneio de xadrez", "",
        "## Elo ancorado no Stockfish Lite", "",
        "| Estratégia | Elo conjunto estimado | Pontuação vs SF 1320 | Elo direto vs SF 1320 | Jogos vs SF |",
        "|---|---:|---:|---:|---:|",
    ]
    for agent in sorted((name for name in anchored_ratings if name != reference),
                        key=lambda name: -anchored_ratings[name]):
        scores = direct_scores[agent]
        score_rate = sum(scores) / len(scores)
        direct_rating = (
            1320 + 400 * math.log10(score_rate / (1 - score_rate))
            if 0 < score_rate < 1 else float("nan")
        )
        lines.append(
            f"| {agent} (minimax) | {anchored_ratings[agent]:.0f} | "
            f"{score_rate:.1%} | {direct_rating:.0f} | {len(scores)} |"
        )
    lines += [
        "", "O **Elo conjunto** ajusta ao mesmo tempo os 30 jogos entre bots e os 36 jogos "
        "contra Stockfish, fixando o adversário de referência em UCI_Elo 1320. O **Elo direto** "
        "usa apenas a pontuação desse bot nas 12 partidas contra a referência.",
        "", "## Comparação com os confrontos entre bots", "",
        "| Confronto | Pontuação observada A | Previsão Elo conjunto A | Jogos |",
        "|---|---:|---:|---:|",
    ]
    for item in anchored_matchups:
        if item["b"] == "Stockfish Lite (UCI_Elo 1320)":
            continue
        lines.append(
            f"| {item['a']} vs {item['b']} | {item['score_a_rate']:.0%} | "
            f"{item['expected_a_rate']:.0%} | {item['games']} |"
        )
    lines += ["", "## Elo relativo sem adversário de referência", "",
              "| Estratégia | Elo relativo |", "|---|---:|"]
    for agent, rating in sorted(relative_ratings.items(), key=lambda item: -item[1]):
        lines.append(f"| {agent} (minimax) | {rating:.0f} |")
    lines += [
        "", "## Resultados usados", "",
        "| Confronto | Vitórias A | Empates | Vitórias B | Pontuação A | Elo esperado A | Jogos |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for item in matchups:
        score_percent = 100 * item["score_a_rate"]
        expected_percent = 100 * item["expected_a_rate"]
        lines.append(
            f"| {item['a']} vs {item['b']} | {item['wins_a']} | {item['draws']} | "
            f"{item['wins_b']} | {score_percent:.0f}% | {expected_percent:.0f}% | {item['games']} |"
        )
    lines += [
        "", "## Interpretação", "",
        "O Elo direto dá a cada bot uma estimativa própria a partir de 12 jogos, mas tem "
        "incerteza elevada. O Elo conjunto também usa os resultados entre bots e pode, por "
        "isso, deslocar a estimativa individual para melhor satisfazer todos os confrontos.",
        "As pontuações observadas não são perfeitamente transitivas. As diferenças entre "
        "o resultado observado e a previsão mostram o ruído dos torneios pequenos.",
        "Stockfish Lite UCI_Elo 1320 é a referência de calibração interna, não o Stockfish "
        "completo de uma lista de engines. Estes valores não são ratings oficiais nem "
        "comparáveis diretamente com Elo humano/FIDE. Dependem da versão Lite, limite de "
        "0,1 s por jogada, avaliador e máquina usada.", "",
    ]
    args.output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Estimativas: {args.output}")
    for agent, rating in sorted(anchored_ratings.items(), key=lambda item: -item[1]):
        if agent == reference:
            continue
        print(f"{agent}: {rating:.0f}")


if __name__ == "__main__":
    main()
