"""Implementações simples e instrumentadas de BFS, DFS e A*."""
from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
from typing import Callable, Generic, Hashable, Iterable, TypeVar
import heapq
from collections import deque

S = TypeVar("S", bound=Hashable)


@dataclass
class SearchResult(Generic[S]):
    algorithm: str
    found: bool
    path: list[S]
    cost: float
    expanded: int
    generated: int
    elapsed_seconds: float


def _result(name: str, start: S, goal: Callable[[S], bool], successors,
            heuristic: Callable[[S], float] | None = None,
            mode: str = "bfs", max_expansions: int = 250_000,
            on_expand: Callable[[S], None] | None = None) -> SearchResult[S]:
    t0 = perf_counter()
    parent: dict[S, S | None] = {start: None}
    distance: dict[S, float] = {start: 0.0}
    expanded = generated = 0

    def finish(state: S | None) -> SearchResult[S]:
        path: list[S] = []
        if state is not None:
            cur: S | None = state
            while cur is not None:
                path.append(cur)
                cur = parent[cur]
            path.reverse()
        return SearchResult(name, state is not None, path,
                            distance.get(state, float("inf")) if state is not None else float("inf"),
                            expanded, generated, perf_counter() - t0)

    if goal(start):
        return finish(start)
    if mode == "bfs":
        frontier = deque([start])
        while frontier and expanded < max_expansions:
            state = frontier.popleft()
            expanded += 1
            if on_expand:
                on_expand(state)
            for nxt, step_cost in successors(state):
                generated += 1
                if nxt in parent:
                    continue
                parent[nxt] = state
                distance[nxt] = distance[state] + step_cost
                if goal(nxt):
                    return finish(nxt)
                frontier.append(nxt)
        return finish(None)
    if mode == "dfs":
        frontier = [start]
        while frontier and expanded < max_expansions:
            state = frontier.pop()
            expanded += 1
            if on_expand:
                on_expand(state)
            children = list(successors(state))
            generated += len(children)
            for nxt, step_cost in reversed(children):
                if nxt in parent:
                    continue
                parent[nxt] = state
                distance[nxt] = distance[state] + step_cost
                if goal(nxt):
                    return finish(nxt)
                frontier.append(nxt)
        return finish(None)
    if mode != "astar" or heuristic is None:
        raise ValueError("Modo de procura inválido ou heurística ausente")
    counter = 0
    frontier_heap: list[tuple[float, int, S]] = [(heuristic(start), counter, start)]
    closed: set[S] = set()
    while frontier_heap and expanded < max_expansions:
        _, _, state = heapq.heappop(frontier_heap)
        if state in closed:
            continue
        if goal(state):
            return finish(state)
        closed.add(state)
        expanded += 1
        if on_expand:
            on_expand(state)
        for nxt, step_cost in successors(state):
            generated += 1
            new_cost = distance[state] + step_cost
            if new_cost >= distance.get(nxt, float("inf")):
                continue
            distance[nxt] = new_cost
            parent[nxt] = state
            counter += 1
            heapq.heappush(frontier_heap, (new_cost + heuristic(nxt), counter, nxt))
    return finish(None)


def bfs(start: S, goal: Callable[[S], bool], successors, max_expansions: int = 250_000,
        on_expand: Callable[[S], None] | None = None):
    return _result("BFS", start, goal, successors, mode="bfs", max_expansions=max_expansions,
                   on_expand=on_expand)


def dfs(start: S, goal: Callable[[S], bool], successors, max_expansions: int = 250_000,
        on_expand: Callable[[S], None] | None = None):
    return _result("DFS", start, goal, successors, mode="dfs", max_expansions=max_expansions,
                   on_expand=on_expand)


def astar(start: S, goal: Callable[[S], bool], successors, heuristic: Callable[[S], float],
          max_expansions: int = 250_000, on_expand: Callable[[S], None] | None = None):
    return _result("A*", start, goal, successors, heuristic, "astar", max_expansions,
                   on_expand=on_expand)
