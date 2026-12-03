"""Command-line interface for the TSP Solver."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from tsp_solver.algorithms import ALGORITHMS
from tsp_solver.io import read_tsp_file
from tsp_solver.metrics import BenchmarkResult
from tsp_solver.visualization import plot_benchmark_results


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tsp-solver",
        description="Benchmark exact, heuristic, and metaheuristic TSP algorithms.",
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="data/10.tsp",
        help="Path to input .tsp file (default: data/10.tsp)",
    )
    parser.add_argument(
        "-a",
        "--algorithms",
        nargs="+",
        choices=list(ALGORITHMS.keys()),
        default=list(ALGORITHMS.keys()),
        help="Algorithms to run (default: all)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="outputs/benchmark.png",
        help="Output path for comparison chart (default: outputs/benchmark.png)",
    )
    parser.add_argument(
        "--no-plot",
        action="store_true",
        help="Skip generating the comparison chart.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print benchmark results as JSON.",
    )
    return parser


def run_benchmark(
    input_path: str | Path,
    algorithm_keys: list[str],
    *,
    output_plot: str | Path | None = "outputs/benchmark.png",
    quiet: bool = False,
) -> list[BenchmarkResult]:
    """Run selected TSP algorithms on a .tsp file and return BenchmarkResult items."""
    distance_matrix = read_tsp_file(input_path)
    n = distance_matrix.shape[0]
    results: list[BenchmarkResult] = []

    if not quiet:
        print(f"Loaded {input_path} ({n} cities)")
        print("-" * 64)

    for key in algorithm_keys:
        spec = ALGORITHMS[key]
        if n > spec.max_cities:
            if not quiet:
                print(f"[SKIP] {spec.display_name}: n={n} exceeds limit ({spec.max_cities})")
            continue

        (path, dist), elapsed, mem = spec.fn(distance_matrix)
        res = BenchmarkResult(
            name=spec.display_name,
            path=path,
            distance=dist,
            execution_time_s=elapsed,
            memory_mb=mem,
        )
        results.append(res)
        if not quiet:
            print(
                f"[OK]   {res.name:<18} | dist={res.distance:<10.2f} "
                f"| time={res.execution_time_s:.6f}s | mem={res.memory_mb:.4f}MB"
            )

    if results and output_plot is not None:
        saved = plot_benchmark_results(results, output_plot)
        if not quiet:
            print(f"\nSaved chart to {saved}")

    return results


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        results = run_benchmark(
            args.input,
            args.algorithms,
            output_plot=None if args.no_plot else args.output,
            quiet=args.json,
        )
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = [
            {
                "name": r.name,
                "distance": r.distance,
                "execution_time_s": r.execution_time_s,
                "memory_mb": r.memory_mb,
                "path": r.path,
            }
            for r in results
        ]
        print(json.dumps(payload, indent=2))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
