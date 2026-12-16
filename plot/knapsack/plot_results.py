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
        capacity_col = _column_name(frame.columns, "capacity", "Capacity")
        frames.append(
            frame.rename(
                columns={instance_col: "InstanceID", capacity_col: "Capacity"}
            )[["InstanceID", "Capacity"]]
        )

    if not frames:
        raise ValueError("Source instance CSV files contain no capacity data")

    capacities = pd.concat(frames, ignore_index=True)
    capacities["InstanceID"] = capacities["InstanceID"].astype(str).str.strip()
    capacities["Capacity"] = pd.to_numeric(capacities["Capacity"], errors="raise")
    capacities = capacities.drop_duplicates()

    conflicting = capacities.groupby("InstanceID")["Capacity"].nunique()
    conflicting = conflicting[conflicting > 1]
    if not conflicting.empty:
        examples = ", ".join(conflicting.index.astype(str).tolist()[:5])
        raise ValueError(f"Conflicting capacities for InstanceID values: {examples}")

    return capacities.drop_duplicates(subset="InstanceID")


def _save_plot(
    data: pd.DataFrame,
    x_column: str,
    x_label: str,
    output: Path,
) -> None:
    summary = (
        data.groupby(x_column, as_index=False)["ExecutionTime_ms"]
        .mean()
        .sort_values(x_column)
    )

    fig, axis = plt.subplots(figsize=(9, 6))
    axis.plot(
        summary[x_column],
        summary["ExecutionTime_ms"],
        marker="o",
        markersize=3,
        linewidth=1.5,
    )
    axis.set_title(f"Execution time vs. {x_label.lower()}")
    axis.set_xlabel(x_label)
    axis.set_ylabel("Average execution time (ms)")
    axis.grid(True, linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(output, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {output}")


def plot_algorithm(algorithm_name: str) -> None:
    """Extract, clean, and plot the CSV belonging to one algorithm."""
    csv_path = RESULTS_DIR / algorithm_name / "instance.csv"
    if not csv_path.is_file():
        raise FileNotFoundError(
            f"No benchmark CSV found for {algorithm_name}: {csv_path}"
        )

    data = _read_benchmark_csv(csv_path)
    if data.empty:
        raise ValueError(f"Benchmark CSV contains no complete rows: {csv_path}")

    instance_col = _column_name(data.columns, "InstanceID", "instance_id")
    count_col = _column_name(data.columns, "NumberOfItems", "n")
    time_col = _column_name(data.columns, "ExecutionTime_ns", "ExecutionTime")
    data = data.rename(
        columns={
            instance_col: "InstanceID",
            count_col: "NumberOfItems",
            time_col: "ExecutionTime_ns",
        }
    )

    data["InstanceID"] = data["InstanceID"].astype(str).str.strip()
    data["NumberOfItems"] = pd.to_numeric(data["NumberOfItems"], errors="coerce")
    data["ExecutionTime_ns"] = pd.to_numeric(
        data["ExecutionTime_ns"], errors="coerce"
    )
    before_filter = len(data)
    data = data.dropna(subset=["InstanceID", "NumberOfItems", "ExecutionTime_ns"])
    removed_rows = before_filter - len(data)
    if removed_rows:
        print(
            f"{algorithm_name}: removed {removed_rows} row(s) without usable "
            "item-count or execution-time data."
        )
    if data.empty:
        raise ValueError(f"No plottable rows remain in {csv_path}")

    original_rows = len(data)
    data = data.drop_duplicates()
    print(
        f"{algorithm_name}: removed {original_rows - len(data)} exact duplicate "
        "row(s)."
    )

    data = data.merge(
        _load_capacities(),
        on="InstanceID",
        how="left",
        validate="many_to_one",
    )
    missing = data.loc[data["Capacity"].isna(), "InstanceID"].drop_duplicates()
    if not missing.empty:
        examples = ", ".join(missing.astype(str).tolist()[:5])
        raise ValueError(
            f"{algorithm_name}: no source capacity for {len(missing)} instance(s); "
            f"examples: {examples}"
        )

    data["ExecutionTime_ms"] = data["ExecutionTime_ns"] / 1_000_000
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


def plot_all_algorithms() -> None:
    algorithm_names = sorted(
        path.parent.name for path in RESULTS_DIR.glob("*/instance.csv")
    )
    if not algorithm_names:
        raise FileNotFoundError(f"No benchmark CSV files found in {RESULTS_DIR}")

    for algorithm_name in algorithm_names:
        plot_algorithm(algorithm_name)


if __name__ == "__main__":
    plot_all_algorithms()
