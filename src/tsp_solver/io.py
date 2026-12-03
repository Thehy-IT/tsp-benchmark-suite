"""I/O utilities for reading TSPLIB (.tsp) files."""

from __future__ import annotations

from pathlib import Path

import numpy as np

MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB DoS guard
MAX_DIMENSION = 20_000  # Prevent OOM on huge matrix allocation


def read_tsp_file(file_path: str | Path) -> np.ndarray:
    """Read a TSPLIB file in LOWER_DIAG_ROW format and return a symmetric distance matrix.

    Args:
        file_path: Path to the .tsp file.

    Returns:
        A 2D square numpy array of shape (n, n) with float64 distances.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If DIMENSION or EDGE_WEIGHT_SECTION is missing or malformed.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"TSP file not found: {path}")
    if path.stat().st_size > MAX_FILE_SIZE_BYTES:
        raise ValueError(f"TSP file exceeds maximum allowed size ({MAX_FILE_SIZE_BYTES} bytes).")

    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()

    dimension: int | None = None
    edge_section_idx: int | None = None

    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("DIMENSION"):
            parts = stripped.split(":", 1)
            if len(parts) != 2:
                raise ValueError(f"Malformed DIMENSION line: {line!r}")
            dimension = int(parts[1].strip())
        elif stripped == "EDGE_WEIGHT_SECTION":
            edge_section_idx = idx + 1
            break

    if dimension is None or dimension <= 0:
        raise ValueError("Missing or invalid DIMENSION in TSP file.")
    if dimension > MAX_DIMENSION:
        raise ValueError(f"DIMENSION {dimension} exceeds maximum allowed ({MAX_DIMENSION}).")
    if edge_section_idx is None:
        raise ValueError("Missing EDGE_WEIGHT_SECTION in TSP file.")

    distance_matrix = np.zeros((dimension, dimension), dtype=np.float64)
    row_idx = 0
    col_idx = 0

    for line in lines[edge_section_idx:]:
        stripped = line.strip()
        if not stripped or stripped == "EOF":
            break
        for token in stripped.split():
            if row_idx >= dimension:
                break
            value = float(token)
            if not np.isfinite(value) or value < 0:
                raise ValueError(f"Invalid edge weight {token!r}: must be finite and >= 0.")
            distance_matrix[row_idx, col_idx] = value
            distance_matrix[col_idx, row_idx] = value
            col_idx += 1
            if col_idx > row_idx:
                row_idx += 1
                col_idx = 0

    if row_idx < dimension:
        raise ValueError(
            f"Incomplete EDGE_WEIGHT_SECTION: expected {dimension} rows, parsed {row_idx}."
        )

    return distance_matrix
