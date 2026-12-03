"""Unit tests for the tsp_solver package."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from tsp_solver.algorithms import (
    ant_colony_optimization,
    brute_force,
    genetic_algorithm,
    greedy_algorithm,
    nearest_neighbor,
    two_opt_approximation,
)
from tsp_solver.cli import main as cli_main
from tsp_solver.io import read_tsp_file
from tsp_solver.metrics import calculate_path_distance

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _assert_valid_tour(path: list[int], n: int) -> None:
    assert len(path) == n
    assert set(path) == set(range(n))


def test_read_tsp_file_10():
    matrix = read_tsp_file(DATA_DIR / "10.tsp")
    assert matrix.shape == (10, 10)
    assert np.allclose(matrix, matrix.T)
    assert np.all(np.diag(matrix) == 0)


def test_read_tsp_file_missing(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        read_tsp_file(tmp_path / "missing.tsp")


def test_read_tsp_file_invalid(tmp_path: Path):
    bad = tmp_path / "bad.tsp"
    bad.write_text("NAME: bad\n", encoding="utf-8")
    with pytest.raises(ValueError):
        read_tsp_file(bad)


def test_calculate_path_distance():
    mat = np.array(
        [
            [0, 2, 9],
            [2, 0, 6],
            [9, 6, 0],
        ],
        dtype=np.float64,
    )
    assert calculate_path_distance([0, 1, 2], mat) == 2 + 6 + 9


@pytest.mark.parametrize(
    "algo",
    [
        brute_force,
        greedy_algorithm,
        nearest_neighbor,
        two_opt_approximation,
    ],
)
def test_deterministic_algorithms_on_city_tsp(algo):
    matrix = read_tsp_file(DATA_DIR / "city.tsp")
    n = matrix.shape[0]
    (path, dist), elapsed, mem = algo(matrix)
    _assert_valid_tour(path, n)
    assert dist == pytest.approx(calculate_path_distance(path, matrix))
    assert elapsed >= 0.0
    assert mem >= 0.0


def test_metaheuristics_on_city_tsp():
    matrix = read_tsp_file(DATA_DIR / "city.tsp")
    n = matrix.shape[0]

    (aco_path, aco_dist), _, _ = ant_colony_optimization(
        matrix, num_iterations=10, num_ants=5, seed=42
    )
    _assert_valid_tour(aco_path, n)
    assert aco_dist > 0

    (ga_path, ga_dist), _, _ = genetic_algorithm(
        matrix, population_size=20, generations=15, elite_size=4, seed=42
    )
    _assert_valid_tour(ga_path, n)
    assert ga_dist > 0


def test_brute_force_is_optimal():
    matrix = read_tsp_file(DATA_DIR / "city.tsp")
    (_, bf_dist), _, _ = brute_force(matrix)
    (_, greedy_dist), _, _ = greedy_algorithm(matrix)
    (_, two_opt_dist), _, _ = two_opt_approximation(matrix)
    assert bf_dist <= greedy_dist
    assert bf_dist <= two_opt_dist


def test_cli_json_no_plot(capsys):
    exit_code = cli_main(
        [str(DATA_DIR / "city.tsp"), "-a", "greedy", "two_opt", "--no-plot", "--json"]
    )
    assert exit_code == 0
    captured = capsys.readouterr()
    assert '"name": "Greedy"' in captured.out
    assert '"name": "2-opt"' in captured.out


def test_read_tsp_file_rejects_huge_dimension(tmp_path: Path):
    bad = tmp_path / "huge.tsp"
    bad.write_text("DIMENSION: 999999\nEDGE_WEIGHT_SECTION\n0\n", encoding="utf-8")
    with pytest.raises(ValueError, match="exceeds maximum allowed"):
        read_tsp_file(bad)


def test_read_tsp_file_rejects_negative_weight(tmp_path: Path):
    bad = tmp_path / "neg.tsp"
    bad.write_text("DIMENSION: 2\nEDGE_WEIGHT_SECTION\n0\n-5 0\n", encoding="utf-8")
    with pytest.raises(ValueError, match="must be finite and >= 0"):
        read_tsp_file(bad)


def test_cli_missing_file_returns_nonzero(tmp_path: Path, capsys):
    exit_code = cli_main([str(tmp_path / "nonexistent.tsp"), "--no-plot"])
    assert exit_code == 1
    captured = capsys.readouterr()
    assert "Error:" in captured.err
