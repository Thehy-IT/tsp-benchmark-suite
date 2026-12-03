"""Visualization utilities for TSP benchmark results."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from tsp_solver.metrics import BenchmarkResult


def plot_benchmark_results(
    results: list[BenchmarkResult],
    output_path: str | Path = "outputs/benchmark.png",
) -> Path:
    """Plot distance, execution time, and memory usage for benchmarked algorithms."""
    if not results:
        raise ValueError("Cannot plot empty benchmark results.")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    names = [r.name for r in results]
    distances = [r.distance for r in results]
    times = [r.execution_time_s for r in results]
    memories = [r.memory_mb for r in results]

    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    fig.suptitle("TSP Algorithm Benchmark Comparison", fontsize=14, fontweight="bold")

    panels = [
        (axes[0], distances, "Total Distance", "Distance", "#2563eb"),
        (axes[1], times, "Execution Time", "Seconds", "#16a34a"),
        (axes[2], memories, "Memory Delta (RSS)", "MB", "#dc2626"),
    ]

    for ax, values, title, ylabel, color in panels:
        bars = ax.bar(names, values, color=color, alpha=0.85)
        ax.set_title(title)
        ax.set_ylabel(ylabel)
        ax.tick_params(axis="x", rotation=30)
        for bar, val in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height(),
                f"{val:.2f}",
                ha="center",
                va="bottom",
                fontsize=8,
            )

    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out
