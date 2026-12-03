"""Constructive and local-search heuristic TSP algorithms."""

from __future__ import annotations

import numpy as np

from tsp_solver.metrics import calculate_path_distance, measure_performance


def _nearest_neighbor_tour(distance_matrix: np.ndarray, start: int = 0) -> list[int]:
    """Build a tour using the Nearest Neighbor rule from a given start city."""
    n = distance_matrix.shape[0]
    if n == 0:
        return []
    unvisited = set(range(n))
    unvisited.remove(start)
    path = [start]
    current = start

    while unvisited:
        next_city = min(unvisited, key=lambda c: distance_matrix[current, c])
        path.append(next_city)
        unvisited.remove(next_city)
        current = next_city

    return path


@measure_performance
def greedy_algorithm(distance_matrix: np.ndarray) -> tuple[list[int], float]:
    """Nearest-neighbor greedy heuristic starting from city 0."""
    path = _nearest_neighbor_tour(distance_matrix, start=0)
    return path, calculate_path_distance(path, distance_matrix)


@measure_performance
def nearest_neighbor(distance_matrix: np.ndarray) -> tuple[list[int], float]:
    """Multi-start Nearest Neighbor heuristic (falls back to 10 samples if n > 100)."""
    n = distance_matrix.shape[0]
    if n == 0:
        return [], float("inf")

    starts = range(n) if n <= 100 else np.linspace(0, n - 1, 10, dtype=int)
    best_path: list[int] = []
    best_distance = float("inf")

    for start in starts:
        path = _nearest_neighbor_tour(distance_matrix, start=int(start))
        dist = calculate_path_distance(path, distance_matrix)
        if dist < best_distance:
            best_distance = dist
            best_path = path

    return best_path, best_distance


@measure_performance
def two_opt_approximation(distance_matrix: np.ndarray) -> tuple[list[int], float]:
    """2-opt local search initialized with a Nearest Neighbor tour."""
    n = distance_matrix.shape[0]
    if n <= 3:
        path = list(range(n))
        return path, calculate_path_distance(path, distance_matrix)

    best_path = _nearest_neighbor_tour(distance_matrix, start=0)
    best_distance = calculate_path_distance(best_path, distance_matrix)

    improved = True
    while improved:
        improved = False
        for i in range(1, n - 1):
            for j in range(i + 1, n):
                if j - i == 1:
                    continue
                new_path = best_path[:i] + best_path[i:j][::-1] + best_path[j:]
                new_distance = calculate_path_distance(new_path, distance_matrix)
                if new_distance < best_distance:
                    best_path = new_path
                    best_distance = new_distance
                    improved = True
                    break
            if improved:
                break

    return best_path, best_distance
