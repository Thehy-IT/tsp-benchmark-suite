"""Backward-compatible entry point for running the TSP solver."""

from tsp_solver.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
