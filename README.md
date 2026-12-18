# Knapsack Algorithms

C++ implementation and benchmark suite for three families of knapsack algorithms:

- **0/1 knapsack**: bottom-up dynamic programming, top-down memoized dynamic programming, recursive DFS, iterative DFS, and breadth-first search
- **Fractional knapsack**: highest-value, lowest-weight, and highest-value-per-weight strategies
- **Data and reporting**: 15 item-count sizes, benchmark result CSVs, performance plots, and a LaTeX project report

## Repository layout

```text
knapsack/dynamic/       0/1 knapsack dynamic-programming implementations
knapsack/Exhaustive/    0/1 knapsack exhaustive-search implementations
FractionalKnapsack/     fractional knapsack strategies
include/                Shared result, benchmark, and dataset declarations
src/                    Shared benchmark and CSV dataset loader implementations
knapsack_dataset_students/  Input instances and items
result/data/            Generated benchmark measurements
result/graph/           Generated comparison plots
plot/knapsack/          Python plotting scripts
graph/                  Existing report/graph assets
report/                 LaTeX source and compiled project report
```

## Implemented algorithms

| Family | Make target | Implementation | Problem guarantee |
|---|---|---|---|
| Dynamic programming | `iterative` | 1-D bottom-up table | Exact for the 0/1 problem |
| Dynamic programming | `Recursive` | Memoized top-down search | Exact for the 0/1 problem |
| Exhaustive | `IterativeDFS` | Explicit DFS stack | Exact; exponential work |
| Exhaustive | `RecursiveDFS` | Recursive DFS | Exact; exponential work |
| Exhaustive | `BFS` | Breadth-first state search | Exact; exponential work |
| Fractional | `Strategy1` | Highest item value first | Greedy heuristic |
| Fractional | `Strategy2` | Lowest item weight first | Greedy heuristic |
| Fractional | `Strategy3` | Highest value/weight ratio first | Optimal for divisible items |

## Requirements

- A C++17 compiler (`g++` recommended)
- GNU Make
- Python 3 with `pandas` and `matplotlib` for plotting

Install the Python plotting dependencies with:

```bash
python3 -m pip install pandas matplotlib
```

## Dataset

The benchmark reads datasets from `knapsack_dataset_students/`. Each item-count directory contains:

- `instances_nNNNN.csv`: instance ID, family, item count, replicate, and capacity
- `items_nNNNN.csv`: instance ID, item index, weight, and profit/value

The included item-count sizes are:

```text
10, 20, 30, 50, 75, 100, 150, 250, 400, 650,
1000, 1600, 2500, 4000, 10000
```

## Build and run

Build every executable:

```bash
make all
```

Build and run one algorithm:

```bash
make iterative
make Recursive
make IterativeDFS
make RecursiveDFS
make BFS
make Strategy1
make Strategy2
make Strategy3
```

Build one family without running it:

```bash
make dynamic
make exhaustive
make fractional
```

Remove compiled binaries:

```bash
make clean
```

Executables are written to `build/`. The Makefile uses C++17 and optimization level `-O2`.

## Benchmarks and results

Running an algorithm benchmarks it across every instance in the dataset. Each run appends:

- `result/data/<algorithm>/instance.csv`: instance ID, algorithm, item count, repetition, execution time, total value, and total weight
- `result/data/<algorithm>/items.csv`: selected items and fractional selections

Execution time is measured around the algorithm call with `std::chrono::high_resolution_clock` and stored in nanoseconds. Dataset loading is outside the timed interval. The benchmark result files are append-only, so remove old algorithm directories before a clean rerun if duplicate historical measurements are unwanted.

## Generate plots

After producing benchmark CSV files, run:

```bash
python3 plot/knapsack/plot_results.py
```

The script generates per-algorithm plots and family/comparison plots under `result/graph/`, including execution time versus item count and knapsack capacity.

The compiled report is available as [`report/main.pdf`](report/main.pdf).

## Notes

- Bottom-up and memoized dynamic programming use integer conversions for item weights and capacity, consistent with the provided integer-valued dataset.
- The exhaustive implementations are impractical for large item counts because of exponential search.
- The project does not currently measure peak memory or CPU resource usage.

## Authors

- Miloudi Achour Abdelmalek
- Chekilah Mohamed Amine
- Mohammed Brahimi
- Mebarki Yacine
