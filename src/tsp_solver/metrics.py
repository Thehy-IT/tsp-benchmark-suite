"""Distance calculation and performance measurement utilities."""

from __future__ import annotations

import functools
import os
import time
from dataclasses import dataclass
from typing import Callable, TypeVar

import numpy as np
import psutil

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class BenchmarkResult:
    """Result of running a single TSP algorithm."""

    name: str
    path: list[int]
    distance: float
    execution_time_s: float
    memory_mb: float


def calculate_path_distance(path: list[int], distance_matrix: np.ndarray) -> float:
    """Calculate the total closed-tour distance for a given city permutation."""
    n = len(path)
    if n == 0:
        return float("inf")
    if n == 1:
        return 0.0

    total = sum(float(distance_matrix[path[i], path[i + 1]]) for i in range(n - 1))
    total += float(distance_matrix[path[-1], path[0]])
    return total


def measure_performance(func: Callable[..., T]) -> Callable[..., tuple[T, float, float]]:
    """Decorator that measures execution time (seconds) and RSS memory delta (MB)."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> tuple[T, float, float]:
        process = psutil.Process(os.getpid())
        mem_before = process.memory_info().rss / (1024 * 1024)
        start = time.perf_counter()

        result = func(*args, **kwargs)

        elapsed = time.perf_counter() - start
        mem_after = process.memory_info().rss / (1024 * 1024)
        mem_used = max(0.0, mem_after - mem_before)
        return result, elapsed, mem_used

    return wrapper
