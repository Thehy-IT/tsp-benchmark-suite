"""Metaheuristic TSP algorithms (Ant Colony Optimization and Genetic Algorithm)."""

from __future__ import annotations

import random

import numpy as np

from tsp_solver.metrics import calculate_path_distance, measure_performance


@measure_performance
def ant_colony_optimization(
    distance_matrix: np.ndarray,
    *,
    num_ants: int | None = None,
    num_iterations: int = 50,
    alpha: float = 1.0,
    beta: float = 2.0,
    evaporation_rate: float = 0.5,
    q: float = 100.0,
    seed: int | None = None,
) -> tuple[list[int], float]:
    """Solve TSP using Ant Colony Optimization (ACO)."""
    n = distance_matrix.shape[0]
    if n == 0:
        return [], float("inf")
    if n == 1:
        return [0], 0.0

    rng = np.random.default_rng(seed)
    ants = num_ants if num_ants is not None else min(n, 20)

    pheromone = np.ones((n, n), dtype=np.float64)
    heuristic = np.zeros((n, n), dtype=np.float64)
    with np.errstate(divide="ignore", invalid="ignore"):
        heuristic = np.where(distance_matrix > 0, 1.0 / distance_matrix, 0.0)

    best_path: list[int] = []
    best_distance = float("inf")

    for _ in range(num_iterations):
        all_paths: list[list[int]] = []
        all_distances: list[float] = []

        for _ in range(ants):
            start = int(rng.integers(0, n))
            path = [start]
            visited = {start}
            current = start

            for _ in range(n - 1):
                candidates = [c for c in range(n) if c not in visited]
                weights = np.array(
                    [
                        (pheromone[current, c] ** alpha) * (heuristic[current, c] ** beta)
                        for c in candidates
                    ],
                    dtype=np.float64,
                )
                total_w = float(weights.sum())
                if total_w <= 0.0 or np.isnan(total_w):
                    next_city = int(rng.choice(candidates))
                else:
                    probs = weights / total_w
                    next_city = int(rng.choice(candidates, p=probs))
                path.append(next_city)
                visited.add(next_city)
                current = next_city

            dist = calculate_path_distance(path, distance_matrix)
            all_paths.append(path)
            all_distances.append(dist)
            if dist < best_distance:
                best_distance = dist
                best_path = path

        pheromone *= 1.0 - evaporation_rate
        for path, dist in zip(all_paths, all_distances):
            if dist <= 0:
                continue
            deposit = q / dist
            for i in range(n - 1):
                pheromone[path[i], path[i + 1]] += deposit
            pheromone[path[-1], path[0]] += deposit

    return best_path, best_distance


def _ordered_crossover(parent1: list[int], parent2: list[int], rng: random.Random) -> list[int]:
    """Perform Ordered Crossover (OX) between two parent tours."""
    n = len(parent1)
    start, end = sorted(rng.sample(range(n), 2))
    child: list[int | None] = [None] * n
    child[start:end] = parent1[start:end]
    used = set(parent1[start:end])

    p2_idx = 0
    for i in range(n):
        if child[i] is None:
            while parent2[p2_idx] in used:
                p2_idx += 1
            child[i] = parent2[p2_idx]
            used.add(parent2[p2_idx])

    return [c for c in child if c is not None]


@measure_performance
def genetic_algorithm(
    distance_matrix: np.ndarray,
    *,
    population_size: int = 100,
    generations: int = 100,
    mutation_rate: float = 0.05,
    elite_size: int = 20,
    seed: int | None = None,
) -> tuple[list[int], float]:
    """Solve TSP using a Genetic Algorithm with Ordered Crossover and swap mutation."""
    n = distance_matrix.shape[0]
    if n == 0:
        return [], float("inf")
    if n == 1:
        return [0], 0.0

    rng = random.Random(seed)
    base = list(range(n))
    population = [rng.sample(base, n) for _ in range(population_size)]

    best_path: list[int] = []
    best_distance = float("inf")

    for _ in range(generations):
        scored = [(path, calculate_path_distance(path, distance_matrix)) for path in population]
        scored.sort(key=lambda item: item[1])

        if scored[0][1] < best_distance:
            best_path = scored[0][0].copy()
            best_distance = scored[0][1]

        next_gen = [path.copy() for path, _ in scored[:elite_size]]
        pool = [path for path, _ in scored[: max(2, population_size // 2)]]

        while len(next_gen) < population_size:
            p1, p2 = rng.sample(pool, 2)
            child = _ordered_crossover(p1, p2, rng)
            if rng.random() < mutation_rate and n >= 2:
                i, j = rng.sample(range(n), 2)
                child[i], child[j] = child[j], child[i]
            next_gen.append(child)

        population = next_gen

    return best_path, best_distance
