# TSP Solver & Benchmark Suite

Giải pháp bài toán **Người bán hàng lưu động (Traveling Salesperson Problem - TSP)** được thiết kế theo chuẩn kỹ thuật phần mềm chuyên nghiệp: kiến trúc module hóa (`src/` layout), kiểm soát đầu vào & bảo mật, giao diện dòng lệnh (CLI), đo lường hiệu năng (thời gian & bộ nhớ RSS), trực quan hóa kết quả và kiểm thử tự động.

---

## Mục lục

- [Kiến trúc dự án](#kiến-trúc-dự-án)
- [Bảo mật & Kiểm soát đầu vào](#bảo-mật--kiểm-soát-đầu-vào)
- [Cài đặt](#cài-đặt)
- [Hướng dẫn sử dụng](#hướng-dẫn-sử-dụng)
- [Thuật toán hỗ trợ](#thuật-toán-hỗ-trợ)
- [Kiểm thử & Chất lượng mã nguồn](#kiểm-thử--chất-lượng-mã-nguồn)

---

## Kiến trúc dự án

```text
├── data/                        # Dữ liệu đầu vào TSPLIB (.tsp, LOWER_DIAG_ROW)
├── outputs/                     # Thư mục lưu biểu đồ so sánh (.png, ignored bởi git)
├── src/tsp_solver/              # Package chính
│   ├── algorithms/
│   │   ├── __init__.py          # Registry & giới hạn an toàn cho từng thuật toán
│   │   ├── exact.py             # Brute Force (tìm nghiệm tối ưu toàn cục)
│   │   ├── heuristics.py        # Greedy, Multi-start Nearest Neighbor, 2-opt
│   │   └── metaheuristics.py    # Ant Colony Optimization (ACO), Genetic Algorithm (GA)
│   ├── cli.py                   # CLI (argparse) với JSON output & error handling
│   ├── io.py                    # Parser TSPLIB với validation & DoS/OOM guards
│   ├── metrics.py               # Tính khoảng cách tour & decorator đo hiệu năng
│   └── visualization.py         # Vẽ biểu đồ so sánh bằng matplotlib (Agg backend)
├── tests/
│   └── test_tsp_solver.py       # Bộ unit & integration tests (pytest)
├── main.py                      # Entry point tương thích ngược
├── pyproject.toml               # Cấu hình PEP 621, dependencies, pytest & ruff
└── .gitignore                   # Loại trừ môi trường ảo, cache và file output
```

---

## Bảo mật & Kiểm soát đầu vào

- **Chống OOM / DoS khi đọc file**: Giới hạn kích thước file tối đa `50 MB` (`MAX_FILE_SIZE_BYTES`) và số thành phố tối đa `20,000` (`MAX_DIMENSION`) trước khi cấp phát ma trận khoảng cách.
- **Xác thực dữ liệu nghiêm ngặt**: Kiểm tra sự tồn tại của `DIMENSION`, `EDGE_WEIGHT_SECTION`, từ chối trọng số âm, `NaN`, hoặc `Inf` (`np.isfinite(value) and value >= 0`).
- **Xử lý lỗi an toàn ở CLI**: Bắt các ngoại lệ (`FileNotFoundError`, `ValueError`, `OSError`), in thông báo rõ ràng ra `stderr` và trả về exit code `1` thay vì lộ stack trace.
- **Không hardcode secrets / Không thực thi lệnh ngoài**: Toàn bộ xử lý thuần túy trên dữ liệu cục bộ, không gọi shell hay eval.

---

## Cài đặt

Yêu cầu **Python >= 3.10**. Khuyến nghị sử dụng virtual environment:

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

pip install -e ".[dev]"
```

---

## Hướng dẫn sử dụng

Chạy qua lệnh `tsp-solver` (sau khi cài đặt) hoặc `python main.py`:

```bash
# Chạy tất cả thuật toán phù hợp trên data/10.tsp và lưu biểu đồ
tsp-solver data/10.tsp

# Chọn thuật toán cụ thể và xuất kết quả JSON (không vẽ biểu đồ)
tsp-solver data/city.tsp -a greedy two_opt aco --no-plot --json

# Chỉ định đường dẫn lưu biểu đồ
tsp-solver data/50.tsp -o outputs/50_benchmark.png
```

### Tùy chọn CLI

| Tham số | Mô tả | Mặc định |
| --- | --- | --- |
| `input` | Đường dẫn tới file `.tsp` | `data/10.tsp` |
| `-a`, `--algorithms` | Danh sách thuật toán cần chạy | Tất cả |
| `-o`, `--output` | Đường dẫn file ảnh biểu đồ đầu ra | `outputs/benchmark.png` |
| `--no-plot` | Bỏ qua bước tạo biểu đồ | `False` |
| `--json` | Xuất kết quả dạng JSON ra `stdout` | `False` |

---

## Thuật toán hỗ trợ

| Key | Tên hiển thị | Nhóm | Giới hạn mặc định (`n`) |
| --- | --- | --- | --- |
| `greedy` | Greedy | Heuristic | `1000` |
| `nearest_neighbor` | Nearest Neighbor (Multi-start) | Heuristic | `10000` |
| `two_opt` | 2-opt | Local Search | `500` |
| `brute_force` | Brute Force | Exact | `11` |
| `aco` | ACO (Ant Colony Optimization) | Metaheuristic | `150` |
| `ga` | Genetic Algorithm | Metaheuristic | `150` |

---

## Kiểm thử & Chất lượng mã nguồn

```bash
# Chạy toàn bộ unit & integration tests
pytest

# Kiểm tra lint & format với ruff
ruff check src tests main.py
```
