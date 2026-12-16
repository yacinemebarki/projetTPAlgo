import csv
import re
from functools import lru_cache
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = ROOT / "result" / "data"
GRAPHS_DIR = ROOT / "result" / "graph"


def _column_name(columns: pd.Index, *candidates: str) -> str:
    normalized = {str(column).strip().lower(): column for column in columns}
    for candidate in candidates:
        if candidate.lower() in normalized:
            return normalized[candidate.lower()]
    raise ValueError(f"Missing expected column; looked for: {', '.join(candidates)}")


def _read_benchmark_csv(path: Path) -> pd.DataFrame:
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.reader(file)
        try:
            header = next(reader)
        except StopIteration:
            return pd.DataFrame()

        rows = []
        for line in file:
            records = re.split(r"(?=KB\d{6},)", line.strip())
            for record in records:
                if not record:
                    continue
                fields = next(csv.reader([record]))
                # Plotting requires instance ID, algorithm, item count,
                # repetition, and execution time. Result columns after time
                # (value/weight) are not needed for either graph.
                if len(fields) >= 5:
                    rows.append((fields + [""] * len(header))[: len(header)])
    return pd.DataFrame(rows, columns=header)


@lru_cache(maxsize=1)
def _load_capacities() -> pd.DataFrame:
    roots = (
        ROOT / "knapsack_dataset_students",
        ROOT / "data set",
        ROOT.parent / "data set",
    )
    files = sorted(
        {
            path
            for root in roots
            if root.exists()
            for path in root.glob("knapsack_n*/instances_n*.csv")
        }
    )
    if not files:
        raise FileNotFoundError(
            "Could not find source instance CSVs (knapsack_n*/instances_n*.csv) "
            "in knapsack_dataset_students or data set directories."
        )

    frames = []
    for path in files:
        frame = pd.read_csv(path)
        if frame.empty:
            continue
        instance_col = _column_name(frame.columns, "instance_id", "InstanceID")
        family_col = _column_name(frame.columns, "family", "Family")
        count_col = _column_name(frame.columns, "n", "NumberOfItems")
        capacity_col = _column_name(frame.columns, "capacity", "Capacity")
        frames.append(
            frame.rename(
                columns={
                    instance_col: "InstanceID",
                    family_col: "Family",
                    count_col: "NumberOfItems",
                    capacity_col: "Capacity",
                }
            )[["InstanceID", "Family", "NumberOfItems", "Capacity"]]
        )

    if not frames:
        raise ValueError("Source instance CSV files contain no capacity data")

    capacities = pd.concat(frames, ignore_index=True)
    capacities["InstanceID"] = capacities["InstanceID"].astype(str).str.strip()
    capacities["Family"] = capacities["Family"].astype(str).str.strip()
    capacities["NumberOfItems"] = pd.to_numeric(
        capacities["NumberOfItems"], errors="raise"
    )
    capacities["Capacity"] = pd.to_numeric(capacities["Capacity"], errors="raise")
    capacities = capacities.drop_duplicates()

    for column in ("Family", "NumberOfItems", "Capacity"):
        conflicting = capacities.groupby("InstanceID")[column].nunique()
        conflicting = conflicting[conflicting > 1]
        if not conflicting.empty:
            examples = ", ".join(conflicting.index.astype(str).tolist()[:5])
            raise ValueError(
                f"Conflicting source {column} values for InstanceID values: {examples}"
            )

    return capacities.drop_duplicates(subset="InstanceID")


def _save_plot(
    data: pd.DataFrame,
    x_column: str,
    x_label: str,
    output: Path,
    title: str | None = None,
    compare: bool = False,
) -> None:
    fig, axis = plt.subplots(figsize=(9, 6))
    if compare:
        for algorithm, algorithm_data in data.groupby("Algorithm", sort=True):
            summary = (
                algorithm_data.groupby(x_column, as_index=False)["ExecutionTime_ns"]
                .mean()
                .sort_values(x_column)
            )
            axis.plot(
                summary[x_column],
                summary["ExecutionTime_ns"],
                marker="o",
                markersize=3,
                linewidth=1.5,
                label=algorithm,
            )
        axis.legend(title="Algorithm")
    else:
        summary = (
            data.groupby(x_column, as_index=False)["ExecutionTime_ns"]
            .mean()
            .sort_values(x_column)
        )
        axis.plot(
            summary[x_column],
            summary["ExecutionTime_ns"],
            marker="o",
            markersize=3,
            linewidth=1.5,
        )
    axis.set_title(title or f"Execution time vs. {x_label.lower()} (log scale)")
    axis.set_xlabel(x_label)
    axis.set_ylabel("Average execution time (ns)")
    # Runtime measurements span several orders of magnitude, so a log scale
    # keeps smaller algorithm timings visible beside outliers.
    axis.set_yscale("symlog", linthresh=1, base=10)
    axis.grid(True, linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(output, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {output}")


def _load_algorithm_data(algorithm_name: str) -> pd.DataFrame:
    csv_path = RESULTS_DIR / algorithm_name / "instance.csv"
    if not csv_path.is_file():
        raise FileNotFoundError(
            f"No benchmark CSV found for {algorithm_name}: {csv_path}"
        )

    data = _read_benchmark_csv(csv_path)
    if data.empty:
        raise ValueError(f"Benchmark CSV contains no complete rows: {csv_path}")

    instance_col = _column_name(data.columns, "InstanceID", "instance_id")
    time_col = _column_name(data.columns, "ExecutionTime_ns", "ExecutionTime")
    data = data.rename(
        columns={
            instance_col: "InstanceID",
            time_col: "ExecutionTime_ns",
        }
    )

    data["InstanceID"] = data["InstanceID"].astype(str).str.strip()
    data["ExecutionTime_ns"] = pd.to_numeric(
        data["ExecutionTime_ns"], errors="coerce"
    )
    before_filter = len(data)
    data = data.dropna(subset=["InstanceID", "ExecutionTime_ns"])
    removed_rows = before_filter - len(data)
    if removed_rows:
        print(
            f"{algorithm_name}: removed {removed_rows} row(s) without usable "
            "instance ID or execution-time data."
        )
    if data.empty:
        raise ValueError(f"No plottable rows remain in {csv_path}")

    data["Algorithm"] = algorithm_name
    original_rows = len(data)
    data = data.drop_duplicates()
    print(
        f"{algorithm_name}: removed {original_rows - len(data)} exact duplicate "
        "row(s)."
    )

    # The source instance metadata is authoritative for both item count and capacity.
    data = data.drop(columns=["NumberOfItems"], errors="ignore").merge(
        _load_capacities(),
        on="InstanceID",
        how="left",
        validate="many_to_one",
    )
    missing = data.loc[
        data["NumberOfItems"].isna() | data["Capacity"].isna(), "InstanceID"
    ].drop_duplicates()
    if not missing.empty:
        examples = ", ".join(missing.astype(str).tolist()[:5])
        raise ValueError(
            f"{algorithm_name}: no source metadata for {len(missing)} instance(s); "
            f"examples: {examples}"
        )

    return data


def plot_family_comparisons(algorithm_names: list[str]) -> None:
    """Save per-family plots, keeping 0-1 and fractional algorithms separate."""
    if not algorithm_names:
        raise ValueError("Provide at least one algorithm name to compare.")

    data = pd.concat(
        [_load_algorithm_data(name) for name in algorithm_names],
        ignore_index=True,
    )
    fractional_algorithms = {"Strategy1", "Strategy2", "Strategy3"}
    algorithm_groups = {
        "0-1": [name for name in algorithm_names if name not in fractional_algorithms],
        "fractional": [
            name for name in algorithm_names if name in fractional_algorithms
        ],
    }

    for problem_type, group_algorithms in algorithm_groups.items():
        if not group_algorithms:
            continue
        problem_data = data.loc[data["Algorithm"].isin(group_algorithms)]
        type_dir = GRAPHS_DIR / "families" / problem_type
        type_dir.mkdir(parents=True, exist_ok=True)

        for family in sorted(problem_data["Family"].unique()):
            family_data = problem_data.loc[problem_data["Family"] == family]
            _save_plot(
                family_data,
                "NumberOfItems",
                "Number of items",
                type_dir / f"{family}_time_vs_number_of_items.png",
                title=(
                    f"{family} ({problem_type}): average execution time "
                    "vs. number of items"
                ),
                compare=True,
            )


def plot_algorithm(algorithm_name: str) -> None:
    """Extract, clean, and plot the CSV belonging to one algorithm."""
    data = _load_algorithm_data(algorithm_name)
    graph_dir = GRAPHS_DIR / algorithm_name
    graph_dir.mkdir(parents=True, exist_ok=True)

    _save_plot(
        data,
        "NumberOfItems",
        "Number of items",
        graph_dir / "time_vs_number_of_items.png",
    )
    _save_plot(
        data,
        "Capacity",
        "Knapsack capacity",
        graph_dir / "time_vs_capacity.png",
    )


def compare_algorithms(algorithm_names: list[str]) -> None:
    """Plot item-count and capacity comparisons for a list of algorithms."""
    if len(algorithm_names) < 2:
        raise ValueError("Provide at least two algorithm names to compare.")

    frames = [_load_algorithm_data(name) for name in algorithm_names]
    data = pd.concat(frames, ignore_index=True)
    comparison_dir = GRAPHS_DIR / "comparisons"
    comparison_dir.mkdir(parents=True, exist_ok=True)
    group_name = "_vs_".join(algorithm_names)

    _save_plot(
        data,
        "NumberOfItems",
        "Number of items",
        comparison_dir / f"{group_name}_time_vs_number_of_items.png",
        title=f"Execution time vs. number of items: {', '.join(algorithm_names)}",
        compare=True,
    )
    _save_plot(
        data,
        "Capacity",
        "Knapsack capacity",
        comparison_dir / f"{group_name}_time_vs_capacity.png",
        title=f"Execution time vs. capacity: {', '.join(algorithm_names)}",
        compare=True,
    )


def plot_all_algorithms() -> None:
    algorithm_names = sorted(
        path.parent.name for path in RESULTS_DIR.glob("*/instance.csv")
    )
    if not algorithm_names:
        raise FileNotFoundError(f"No benchmark CSV files found in {RESULTS_DIR}")

    for algorithm_name in algorithm_names:
        plot_algorithm(algorithm_name)

    compare_algorithms(["BFS", "IterativeDFS", "RecursiveDFS"])
    compare_algorithms(["iterative", "Recursive"])
    compare_algorithms(["Strategy1", "Strategy2", "Strategy3"])
    plot_family_comparisons(algorithm_names)


if __name__ == "__main__":
    plot_all_algorithms()
