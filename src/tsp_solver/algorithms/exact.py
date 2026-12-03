"""Exact TSP algorithms."""

from __future__ import annotations

import itertools

import numpy as np

from tsp_solver.metrics import calculate_path_distance, measure_performance


@measure_performance
def brute_force(distance_matrix: np.ndarray) -> tuple[list[int], float]:
    """Solve TSP exactly by evaluating all permutations starting from city 0."""
    n = distance_matrix.shape[0]
    if n == 0:
        return [], float("inf")
    if n == 1:
        return [0], 0.0

    best_path: list[int] = []
    best_distance = float("inf")

    for perm in itertools.permutations(range(1, n)):
        path = [0, *perm]
        dist = calculate_path_distance(path, distance_matrix)
        if dist < best_distance:
            best_distance = dist
            best_path = path

    return best_path, best_distance
