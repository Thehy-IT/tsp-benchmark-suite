"""TSP algorithm registry and exports."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np

from tsp_solver.algorithms.exact import brute_force
from tsp_solver.algorithms.heuristics import (
    greedy_algorithm,
    nearest_neighbor,
    two_opt_approximation,
)
from tsp_solver.algorithms.metaheuristics import (
    ant_colony_optimization,
    genetic_algorithm,
)


@dataclass(frozen=True, slots=True)
class AlgorithmSpec:
    """Metadata and callable for a registered TSP algorithm."""

    key: str
    display_name: str
    fn: Callable[[np.ndarray], tuple[tuple[list[int], float], float, float]]
    max_cities: int


ALGORITHMS: dict[str, AlgorithmSpec] = {
    "greedy": AlgorithmSpec("greedy", "Greedy", greedy_algorithm, max_cities=1000),
    "brute_force": AlgorithmSpec("brute_force", "Brute Force", brute_force, max_cities=11),
    "two_opt": AlgorithmSpec("two_opt", "2-opt", two_opt_approximation, max_cities=500),
    "aco": AlgorithmSpec("aco", "ACO", ant_colony_optimization, max_cities=150),
    "ga": AlgorithmSpec("ga", "Genetic Algorithm", genetic_algorithm, max_cities=150),
    "nearest_neighbor": AlgorithmSpec(
        "nearest_neighbor", "Nearest Neighbor", nearest_neighbor, max_cities=10000
    ),
}

__all__ = [
    "ALGORITHMS",
    "AlgorithmSpec",
    "ant_colony_optimization",
    "brute_force",
    "genetic_algorithm",
    "greedy_algorithm",
    "nearest_neighbor",
    "two_opt_approximation",
]
