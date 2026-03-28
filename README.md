# KMP iOS Build Benchmark

Automated, repeatable build-time benchmarks comparing Swift-only and Kotlin Multiplatform (KMM) iOS build pipelines.

## What's Inside

- `bench/`: Benchmark harness, scenarios, and results output.
- `project/`: Sample Swift and KMM projects used by the harness.
- `bench/xcode/`: Scripts to generate Xcode projects for the sample apps.

## Quick Start

```bash
# Run the full pipeline (generate → xcodeproj → bench)
python3 bench/full_bench.py

# Run all scenarios with default settings
python3 bench/run_bench.py
```

Results are written to `bench/results/`.

## Results

Median of 3 trials per scenario.

| Tool | Version |
|:-----|:--------|
| Kotlin | 2.3.0 |
| Gradle | 8.5 |
| Xcode | 26.0.1 |
| macOS | 26.2 |
| Hardware | Apple M4 Pro, 48 GB RAM |

### Build Time Comparison

| Scenario | Swift | KMM | Overhead |
|:---------|------:|----:|:---------|
| Clean Build | 9.18s | 13.96s | +52% |
| Clean Build (Cold Daemon) | - | 22.54s | +146% vs Swift clean |
| Incremental (Single Module) | 3.19s | 10.36s | +225% |
| Incremental (Public API Change) | 3.27s | 9.40s | +187% |
| Incremental (3-Module Cascade) | 7.88s | 19.00s | +141% |
| Clean Build (Release) | 15.48s | 40.54s | +162% |

### How Overhead Scales with Module Size

Incremental single-module rebuild times across different project sizes:

| Modules | Swift | KMM | Overhead |
|--------:|------:|----:|:---------|
| 100 | 2.84s | 6.92s | +144% |
| 200 | 3.19s | 9.32s | +192% |
| 400 | 4.90s | 15.68s | +220% |

KMM overhead grows disproportionately with module size - Gradle/Kotlin Native linking time dominates, while the Xcode portion of KMM builds stays roughly constant (~2s).

### Binary Size

| Config | Swift App | KMM App | KMM Framework |
|:-------|----------:|--------:|---------------:|
| Debug (single module) | 6.6 MB | 12.1 MB | 36.4 MB |
| Release (single module) | 4.4 MB | 9.9 MB | 20.3 MB |
| Debug (3 modules) | 19.5 MB | 22.9 MB | - |

Full results with per-trial breakdowns, methodology, and configuration details are in [`bench/results/summary.md`](bench/results/summary.md). Scaling sweep results are in [`bench/results/sweep/`](bench/results/sweep/).

## License

MIT
