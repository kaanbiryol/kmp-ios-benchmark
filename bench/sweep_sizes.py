#!/usr/bin/env python3
"""
Run a size sweep for generated sources and collect benchmark medians.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List


DEFAULT_SCENARIOS = [
    "swift_incremental",
    "kmm_incremental",
    "swift_incremental_public",
    "kmm_incremental_public",
    "swift_multimodule",
    "kmm_multimodule",
]


def run(cmd: List[str], repo_root: Path, env: dict | None = None) -> None:
    print(f"\n$ {' '.join(cmd)}")
    subprocess.run(cmd, cwd=repo_root, check=True, env=env)


def collect_medians(results_path: Path, scenarios: List[str]) -> Dict[str, float]:
    data = json.loads(results_path.read_text())
    results = {}
    for scenario_id in scenarios:
        scenario = data.get("scenarios", {}).get(scenario_id)
        if not scenario:
            raise RuntimeError(f"Scenario not found in results: {scenario_id}")
        results[scenario_id] = float(scenario["statistics"]["median"])
    return results


def ratio(kmm: float, swift: float) -> float:
    if swift == 0:
        return 0.0
    return kmm / swift


def linear_slope(xs: List[int], ys: List[float]) -> float:
    """Return slope (seconds per file) using least squares."""
    n = len(xs)
    if n < 2:
        return 0.0
    sum_x = sum(xs)
    sum_y = sum(ys)
    sum_xx = sum(x * x for x in xs)
    sum_xy = sum(x * y for x, y in zip(xs, ys))
    denom = (n * sum_xx) - (sum_x * sum_x)
    if denom == 0:
        return 0.0
    return ((n * sum_xy) - (sum_x * sum_y)) / denom


def write_markdown(
    output_path: Path,
    sizes: List[int],
    all_results: Dict[int, Dict[str, float]],
) -> None:
    lines = []
    lines.append("# Size Sweep (Incremental Scenarios)")
    lines.append("")
    lines.append("Each row is the median wall time for the scenario at that file count.")
    lines.append("")

    def add_table(title: str, swift_id: str, kmm_id: str) -> None:
        # Skip if any size is missing either scenario
        for size in sizes:
            if swift_id not in all_results[size] or kmm_id not in all_results[size]:
                lines.append(f"## {title}")
                lines.append("")
                lines.append(
                    f"_Skipped: missing results for {swift_id} or {kmm_id} at size {size}._"
                )
                lines.append("")
                return
        lines.append(f"## {title}")
        lines.append("")
        lines.append("| Files per module | iOS (Swift) | KMM | Slowdown |")
        lines.append("|:--|--:|--:|--:|")
        for size in sizes:
            swift_time = all_results[size][swift_id]
            kmm_time = all_results[size][kmm_id]
            lines.append(
                f"| {size} | {swift_time:.2f}s | {kmm_time:.2f}s | {ratio(kmm_time, swift_time):.2f}× |"
            )
        lines.append("")

    add_table("Single Module (Internal Change)", "swift_incremental", "kmm_incremental")
    add_table("Single Module (Public API Change)", "swift_incremental_public", "kmm_incremental_public")
    add_table("3-Module Cascade", "swift_multimodule", "kmm_multimodule")

    lines.append("## Scaling Summary (Slope)")
    lines.append("")
    lines.append("Slope is the linear fit in **seconds per 100 files** across the sweep.")
    lines.append("")
    lines.append("| Scenario | Swift slope | KMM slope | KMM/Swift |")
    lines.append("|:--|--:|--:|--:|")

    def add_slope_row(title: str, swift_id: str, kmm_id: str) -> None:
        for size in sizes:
            if swift_id not in all_results[size] or kmm_id not in all_results[size]:
                return
        xs = sizes
        swift_ys = [all_results[size][swift_id] for size in sizes]
        kmm_ys = [all_results[size][kmm_id] for size in sizes]
        swift_slope = linear_slope(xs, swift_ys) * 100.0
        kmm_slope = linear_slope(xs, kmm_ys) * 100.0
        slope_ratio = ratio(kmm_slope, swift_slope) if swift_slope != 0 else 0.0
        lines.append(
            f"| {title} | {swift_slope:.2f}s | {kmm_slope:.2f}s | {slope_ratio:.2f}× |"
        )

    add_slope_row("Single Module (Internal Change)", "swift_incremental", "kmm_incremental")
    add_slope_row("Single Module (Public API Change)", "swift_incremental_public", "kmm_incremental_public")
    add_slope_row("3-Module Cascade", "swift_multimodule", "kmm_multimodule")
    lines.append("")

    output_path.write_text("\n".join(lines))


def main() -> int:
    parser = argparse.ArgumentParser(description="Run size sweep benchmarks.")
    parser.add_argument(
        "--sizes",
        default="100,200,400",
        help="Comma-separated list of file counts per module (default: 100,200,400)",
    )
    parser.add_argument(
        "--scenarios",
        default=",".join(DEFAULT_SCENARIOS),
        help="Comma-separated scenario IDs to run (default: incremental set)",
    )
    parser.add_argument(
        "--trials",
        type=int,
        default=None,
        help="Override BENCH_NUM_TRIALS for this run",
    )
    parser.add_argument(
        "--warmup",
        type=int,
        default=None,
        help="Override BENCH_WARMUP_RUNS for this run",
    )
    parser.add_argument(
        "--skip-clean",
        action="store_true",
        help="Skip cleaning generated files before each size",
    )
    parser.add_argument(
        "--output",
        default="bench/results/size_sweep.md",
        help="Output markdown path",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[1]
    sizes = [int(s.strip()) for s in args.sizes.split(",") if s.strip()]
    scenarios = [s.strip() for s in args.scenarios.split(",") if s.strip()]

    all_results: Dict[int, Dict[str, float]] = {}
    python = sys.executable

    for size in sizes:
        print("\n" + "=" * 60)
        print(f"Size sweep: {size} files per module")
        print("=" * 60)

        if not args.skip_clean:
            run([python, "bench/generate_code.py", "--clean"], repo_root)

        run(
            [
                python,
                "bench/generate_code.py",
                "--swift-count",
                str(size),
                "--kotlin-count",
                str(size),
                "--multimodule",
                "--multimodule-count",
                str(size),
            ],
            repo_root,
        )

        run(["ruby", "bench/xcode/create_swift_single_project.rb"], repo_root)
        run(["ruby", "bench/xcode/create_swift_multi_project.rb"], repo_root)

        bench_cmd = [python, "bench/run_bench.py", "--scenarios", ",".join(scenarios)]
        if args.trials is not None:
            bench_cmd.extend(["--trials", str(args.trials)])
        if args.warmup is not None:
            bench_cmd.extend(["--warmup", str(args.warmup)])
        sweep_results_dir = repo_root / "bench" / "results" / "sweep" / str(size)
        sweep_results_dir.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ)
        env["BENCH_RESULTS_DIR"] = str(sweep_results_dir)
        run(bench_cmd, repo_root, env=env)

        results_path = sweep_results_dir / "results.json"
        all_results[size] = collect_medians(results_path, scenarios)

    output_path = Path(args.output)
    if not output_path.is_absolute():
        output_path = repo_root / output_path
    write_markdown(output_path, sizes, all_results)
    print(f"\nWrote: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
