"""Modelos deterministas de labirinto, puzzle 8 e planeamento de rotas."""
from __future__ import annotations

from dataclasses import dataclass
import random

Coord = tuple[int, int]
Puzzle = tuple[int, ...]


@dataclass
class Maze:
    width: int
    height: int
    walls: frozenset[Coord]
    start: Coord
    goal: Coord

    def successors(self, p: Coord):
        r, c = p
        for q in ((r - 1, c), (r, c - 1), (r, c + 1), (r + 1, c)):
            if 0 <= q[0] < self.height and 0 <= q[1] < self.width and q not in self.walls:
                yield q, 1.0

    def heuristic(self, p: Coord) -> float:
        return abs(p[0] - self.goal[0]) + abs(p[1] - self.goal[1])


def make_maze(seed: int, width: int = 14, height: int = 14, wall_rate: float = .22) -> Maze:
    rng = random.Random(seed)
    start, goal = (0, 0), (height - 1, width - 1)
    walls = {(r, c) for r in range(height) for c in range(width)
             if (r, c) not in (start, goal) and rng.random() < wall_rate}
    # Keep a guaranteed route along the top row and rightmost column.
    guaranteed_path = {(0, c) for c in range(width)} | {(r, width - 1) for r in range(height)}
    walls.difference_update(guaranteed_path)
    return Maze(width, height, frozenset(walls), start, goal)


GOAL: Puzzle = (1, 2, 3, 4, 5, 6, 7, 8, 0)


def puzzle_successors(state: Puzzle):
    z = state.index(0)
    r, c = divmod(z, 3)
    for rr, cc in ((r - 1, c), (r, c - 1), (r, c + 1), (r + 1, c)):
        if 0 <= rr < 3 and 0 <= cc < 3:
            j = rr * 3 + cc
            nxt = list(state)
            nxt[z], nxt[j] = nxt[j], nxt[z]
            yield tuple(nxt), 1.0


def puzzle_heuristic(state: Puzzle) -> float:
    total = 0
    for i, tile in enumerate(state):
        if tile:
            goal_i = tile - 1
            r, c = divmod(i, 3)
            gr, gc = divmod(goal_i, 3)
            total += abs(r - gr) + abs(c - gc)
    return float(total)


def make_puzzle(seed: int, scramble_moves: int = 12) -> Puzzle:
    rng = random.Random(seed)
    state = GOAL
    previous = None
    for _ in range(scramble_moves):
        options = [s for s, _ in puzzle_successors(state) if s != previous]
        previous, state = state, rng.choice(options)
    return state


@dataclass
class RouteMap:
    coordinates: dict[str, tuple[float, float]]
    edges: dict[str, list[tuple[str, float]]]
    start: str
    goal: str
    geographic: bool = False

    def successors(self, city: str):
        yield from sorted(self.edges[city])

    def heuristic(self, city: str) -> float:
        x, y = self.coordinates[city]
        gx, gy = self.coordinates[self.goal]
        if self.geographic:
            from math import asin, cos, radians, sin, sqrt
            lat1, lat2 = radians(x), radians(gx)
            dlat, dlon = lat2-lat1, radians(gy-y)
            hav = sin(dlat/2)**2 + cos(lat1)*cos(lat2)*sin(dlon/2)**2
            return 6371.0 * 2 * asin(sqrt(hav))
        return ((x - gx) ** 2 + (y - gy) ** 2) ** .5


def make_routes(seed: int, rows: int = 5, cols: int = 6) -> RouteMap:
    rng = random.Random(seed)
    coords = {f"C{r}_{c}": (float(c), float(r)) for r in range(rows) for c in range(cols)}
    edges = {k: [] for k in coords}
    for r in range(rows):
        for c in range(cols):
            a = f"C{r}_{c}"
            for rr, cc in ((r + 1, c), (r, c + 1)):
                if rr < rows and cc < cols:
                    b = f"C{rr}_{cc}"
                    cost = ((coords[a][0] - coords[b][0]) ** 2 + (coords[a][1] - coords[b][1]) ** 2) ** .5
                    cost += rng.uniform(0, .35)
                    edges[a].append((b, cost))
                    edges[b].append((a, cost))
    return RouteMap(coords, edges, "C0_0", f"C{rows-1}_{cols-1}")
