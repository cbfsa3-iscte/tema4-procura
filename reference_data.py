"""Leitura das instâncias de labirinto e rotas fornecidas na folha do docente."""
from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

from problems import Maze, RouteMap


def load_reference_mazes(path: Path) -> list[dict]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    if "Labirintos" not in workbook.sheetnames:
        raise ValueError("O ficheiro não contém a folha 'Labirintos'.")
    sheet = workbook["Labirintos"]
    headers = next(sheet.iter_rows(values_only=True))
    mazes = []
    for values in sheet.iter_rows(min_row=2, values_only=True):
        row = dict(zip(headers, values))
        lines = str(row["grelha"]).split("|")
        height, width = len(lines), len(lines[0])
        if any(len(line) != width for line in lines):
            raise ValueError(f"Grelha irregular em {row['id_labirinto']}.")
        walls = set()
        start = goal = None
        for r, line in enumerate(lines):
            for c, cell in enumerate(line):
                if cell == "#":
                    walls.add((r, c))
                elif cell == "S":
                    start = (r, c)
                elif cell == "G":
                    goal = (r, c)
        if start is None or goal is None:
            raise ValueError(f"Início ou objetivo ausente em {row['id_labirinto']}.")
        mazes.append({
            "id": row["id_labirinto"], "difficulty": row["comprimento_caminho_otimo"],
            "maze": Maze(width, height, frozenset(walls), start, goal),
            "reference_steps": int(row["comprimento_caminho_otimo"]),
            "reference_cost": float(row["comprimento_caminho_otimo"]),
        })
    workbook.close()
    return mazes


def load_reference_routes(path: Path) -> list[dict]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    required = {"Cidades", "Trocos_Estrada", "Consultas_Rota"}
    if not required.issubset(workbook.sheetnames):
        raise ValueError("Faltam folhas de cidades, estradas ou consultas no ficheiro.")
    city_sheet = workbook["Cidades"]
    city_headers = next(city_sheet.iter_rows(values_only=True))
    coordinates = {}
    for values in city_sheet.iter_rows(min_row=2, values_only=True):
        row = dict(zip(city_headers, values))
        coordinates[row["cidade"]] = (float(row["latitude"]), float(row["longitude"]))

    edges = {city: [] for city in coordinates}
    road_sheet = workbook["Trocos_Estrada"]
    road_headers = next(road_sheet.iter_rows(values_only=True))
    for values in road_sheet.iter_rows(min_row=2, values_only=True):
        row = dict(zip(road_headers, values))
        a, b = row["cidade_a"], row["cidade_b"]
        cost = float(row["distancia_estrada_km"])
        edges[a].append((b, cost))
        edges[b].append((a, cost))

    query_sheet = workbook["Consultas_Rota"]
    query_headers = next(query_sheet.iter_rows(values_only=True))
    queries = []
    for values in query_sheet.iter_rows(min_row=2, values_only=True):
        row = dict(zip(query_headers, values))
        route = RouteMap(coordinates, edges, row["origem"], row["destino"], geographic=True)
        queries.append({
            "id": row["id_consulta"], "difficulty": row["dificuldade"], "route": route,
            "reference_steps": int(row["n_trocos_otimo"]),
            "reference_cost": float(row["custo_otimo_km"]),
            "reference_path": row["caminho_otimo"],
        })
    workbook.close()
    return queries
