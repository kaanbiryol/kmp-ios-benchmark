# iOS/KMM Build Benchmark Harness

Automated, repeatable build-time benchmark comparing Swift-only and Kotlin Multiplatform (KMM) iOS build pipelines.

## Overview

This benchmark harness measures and compares:

- **Swift-only pipeline**: Swift framework modules used by an iOS app
- **KMM pipeline**: Kotlin shared modules compiled to iOS frameworks, used by iOS app

It captures wall-clock build times, detailed metrics, and generates reproducible median-based results.

## Quick Start

```bash
# Run all scenarios with default settings (3 trials each)
python3 bench/run_bench.py

# Run only Swift scenarios
python3 bench/run_bench.py --scenarios swift_all

# Run only KMM scenarios  
python3 bench/run_bench.py --scenarios kmm_all

# Run specific scenarios
python3 bench/run_bench.py --scenarios swift_clean,kmm_clean,swift_multimodule

# Quick test with 1 trial
python3 bench/run_bench.py -n 1

# List all available scenarios
python3 bench/run_bench.py --list
```

Full pipeline (generate → xcodeproj → bench) plus size sweep (default enabled):

```bash
python3 bench/full_bench.py

# Disable size sweep
python3 bench/full_bench.py --no-sweep
```

## Scenarios

| ID | Name | Type | Description |
|----|------|------|-------------|
| swift_clean | iOS Clean Build | swift | Clean build of Swift-only pipeline |
| kmm_clean | KMM Clean Build | kmm | Gradle clean + iOS clean build |
| kmm_clean_cold | KMM Clean Build (Cold Daemon) | kmm | Cold Gradle daemon start → build from scratch |
| swift_incremental | iOS Incremental (Single Module) | swift | Swift module internal change |
| kmm_incremental | KMM Incremental (Single Module) | kmm | Kotlin internal change → rebuild framework → app |
| kmm_incremental_opt | KMM Incremental (Single Module, Native Incremental) | kmm | Kotlin internal change → rebuild framework with kotlin.incremental.native (experimental) |
| swift_incremental_public | iOS Incremental (Public API) | swift | Swift public API change → downstream recompile |
| kmm_incremental_public | KMM Incremental (Public API) | kmm | Kotlin public API change → full downstream recompile |
| swift_multimodule | iOS Incremental (3-Module Cascade) | swift_multimodule | Change leaf module → cascade rebuild |
| kmm_multimodule | KMM Incremental (3-Module Cascade) | kmm_multimodule | Change leaf module → cascade rebuild |
| swift_clean_release | iOS Clean Build (Release) | swift | Release mode Swift build |
| kmm_clean_release | KMM Clean Build (Release) | kmm | Release mode framework build |

### Scenario Filters

You can use these filters with `--scenarios`:

- `swift` - Single-module Swift scenarios
- `kmm` - Single-module KMM scenarios
- `swift_all` - All Swift scenarios including multi-module
- `kmm_all` - All KMM scenarios including multi-module
- `clean` - All clean build scenarios
- `incremental` - All incremental build scenarios
- `multimodule` - All multi-module scenarios

## Project Structure

```
kmp-ios-benchmark/
├── bench/                          # Benchmark harness
│   ├── run_bench.py               # Main entry point
│   ├── config.py                  # Configuration & scenarios
│   ├── toggles.py                 # Code toggle management
│   ├── metrics.py                 # Metrics parsing
│   ├── results/                   # Output directory
│   └── xcode/                     # Xcode project scripts
│
└── project/                        # Test project
    ├── BenchmarkAppSwiftSingle.xcodeproj  # Swift single-module (swift_clean, swift_incremental)
    ├── BenchmarkAppSwiftMulti.xcodeproj   # Swift multi-module (swift_multimodule)
    ├── BenchmarkAppKMM.xcodeproj          # KMM single-module (kmm_clean, kmm_incremental)
    ├── BenchmarkAppKMMMultiModule.xcodeproj # KMM multi-module (kmm_multimodule)
    ├── AppSwift/                   # App source (Swift single-module)
    ├── AppSwiftMulti/              # App source (Swift multi-module)
    ├── AppKMM/                     # App source (KMM single-module)
    ├── AppKMMMultiModule/          # App source (KMM multi-module)
    ├── Frameworks/                 # Pre-built KMM frameworks
    ├── swift/                      # Swift framework modules
    │   ├── SharedSwift/           # Single-module Swift
    │   ├── ModuleASwift/          # Multi-module: depends on B
    │   ├── ModuleBSwift/          # Multi-module: depends on C
    │   └── ModuleCSwift/          # Multi-module: leaf
    ├── kmp/                        # Kotlin Multiplatform modules
    │   ├── shared/                # Single-module KMM
    │   ├── moduleA/               # Multi-module: depends on B
    │   ├── moduleB/               # Multi-module: depends on C
    │   └── moduleC/               # Multi-module: leaf
    ├── gradlew                     # Gradle wrapper
    ├── build.gradle.kts
    └── settings.gradle.kts
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `BENCH_SWIFT_PROJECT` | `BenchmarkAppSwiftSingle.xcodeproj` | Swift single-module Xcode project |
| `BENCH_KMM_PROJECT` | `BenchmarkAppKMM.xcodeproj` | KMM single-module Xcode project |
| `BENCH_SWIFT_SCHEME` | `BenchmarkAppSwiftSingle` | Swift single-module scheme name |
| `BENCH_KMM_SCHEME` | `BenchmarkAppKMM` | KMM scheme name |
| `BENCH_SWIFT_MULTIMODULE_PROJECT` | `BenchmarkAppSwiftMulti.xcodeproj` | Swift multi-module Xcode project |
| `BENCH_SWIFT_MULTIMODULE_SCHEME` | `BenchmarkAppSwiftMulti` | Swift multi-module scheme name |
| `BENCH_KMM_MULTIMODULE_PROJECT` | `BenchmarkAppKMMMultiModule.xcodeproj` | KMM multi-module Xcode project |
| `BENCH_KMM_MULTIMODULE_SCHEME` | `BenchmarkAppKMMMultiModule` | KMM multi-module scheme name |
| `BENCH_SWIFT_MODULE_TARGET` | `SharedSwift` | Swift module target name |
| `BENCH_KMM_MODULE` | `:kmp:shared` | Gradle module path |
| `BENCH_KMM_FRAMEWORK_NAME` | `SharedKit` | KMM framework base name |
| `BENCH_CONFIGURATION` | `Debug` | Build configuration |
| `BENCH_DESTINATION` | `platform=iOS Simulator,name=iPhone 16,OS=18.4` | Xcode destination |
| `BENCH_DERIVED_DATA` | `./.derivedDataBench` | DerivedData path |
| `BENCH_KMM_OUTPUT_PATH` | `./project/Frameworks` | KMM framework output directory |
| `BENCH_NUM_TRIALS` | `3` | Number of trials per scenario |
| `BENCH_WARMUP_RUNS` | `0` | Warmup runs before measuring (set >0 to reduce noise) |
| `BENCH_RESULTS_DIR` | `./bench/results` | Output directory |
| `BENCH_SWIFT_TOGGLE_FILE` | `project/swift/SharedSwift/Sources/BenchToggle.swift` | Swift module toggle file |
| `BENCH_KOTLIN_TOGGLE_FILE` | `project/kmp/shared/src/commonMain/kotlin/com/example/shared/BenchToggle.kt` | Kotlin module toggle file |
| `BENCH_SWIFT_APP_TOGGLE_FILE` | `project/AppSwift/Sources/BenchToggle.swift` | Swift app toggle file |
| `BENCH_KMM_APP_TOGGLE_FILE` | `project/AppKMM/Sources/BenchToggle.swift` | KMM app toggle file |
| `BENCH_SWIFT_MODULEC_TOGGLE_FILE` | `project/swift/ModuleCSwift/Sources/BenchToggle.swift` | Swift ModuleC toggle file |
| `BENCH_KOTLIN_MODULEC_TOGGLE_FILE` | `project/kmp/moduleC/src/commonMain/kotlin/com/example/modulec/BenchToggle.kt` | Kotlin ModuleC toggle file |
| `BENCH_GRADLE_WRAPPER` | `./gradlew` | Gradle wrapper path (relative to `project/`) |
| `BENCH_PROJECT_DIR` | `project` | Directory containing Xcode/Gradle projects |

### Example Configuration

```bash
# Configure for your project
export BENCH_SWIFT_PROJECT="MyAppSwift.xcodeproj"
export BENCH_KMM_PROJECT="MyAppKMM.xcodeproj"
export BENCH_SWIFT_SCHEME="MyAppSwift"
export BENCH_KMM_SCHEME="MyAppKMM"
export BENCH_KMM_MODULE=":shared"
export BENCH_KMM_FRAMEWORK_NAME="SharedKit"
export BENCH_DESTINATION="platform=iOS Simulator,name=iPhone 16 Pro"

# Run benchmarks
python3 bench/run_bench.py
```

## Output

Results are saved to `./bench/results/`:

```
bench/results/
├── results.json          # Full results with all metrics
├── summary.md            # Human-readable summary table
└── raw/
    └── 20240115_143022/  # Timestamped raw logs
        ├── swift_clean_trial1_xcode.log
        ├── kmm_clean_trial1_gradle.log
        ├── kmm_clean_trial1_xcode.log
        └── ...
```

### Sample Results

From a run on Apple M4 Pro with Xcode 26.0:

| Scenario | iOS-only | KMM | Overhead |
|:---------|:--------:|:---:|:---------|
| **Clean Build** | 8.7s | 17.6s | +102% |
| **Incremental (Single Module)** | 3.3s | 9.0s | +169% |
| **Incremental (3-Module Cascade)** | 1.1s | 7.0s | +527% |

Key insights:
- KMM adds ~8-9s Gradle overhead for clean builds
- Incremental KMM builds dominated by Kotlin compilation (~6-7s)
- Xcode rebuild time is similar for both pipelines once frameworks are built

## How It Works

### Build Process

1. **Xcode builds** (Swift-only and KMM app): Uses `xcodebuild` with controlled DerivedData path; code signing is disabled for all benchmark builds to avoid local signing overhead
2. **KMM builds**: 
   - Runs Gradle task (e.g., `linkDebugFrameworkIosSimulatorArm64`)
   - Copies framework to expected location
   - Runs `xcodebuild`

### Clean vs Hot Cache Behavior

- **Clean scenarios** clear DerivedData plus Xcode ModuleCache and project-local intermediates (e.g., `project/build`, `project/Frameworks`).
- **Clean KMM runs** keep dependency/tool caches (shared `GRADLE_USER_HOME`, `KONAN_DATA_DIR`) but disable build/config caches via `--no-build-cache --no-configuration-cache`.
- **Cold KMM runs** stop the Gradle daemon but keep dependency/tool caches (no cache isolation).
- **Incremental/hot scenarios** keep default caches and can reuse the warmed Gradle daemon.

### Incremental Build Testing

For incremental builds, the harness:
1. Builds the project in "state A" (baseline)
2. Applies a code toggle to switch to "state B"
3. Measures the rebuild time
4. Restores the code back to "state A"

State B can include a `__BENCH_TIMESTAMP__` placeholder, which the harness replaces
per run to prevent Gradle build-cache hits on identical inputs while keeping
normal incremental caches (daemon, dependency caches, DerivedData) hot.

Toggle files contain markers like:
```swift
// BENCH_TOGGLE_START:swift_internal
// BENCH_STATE_A
private let benchConstant = 42
// BENCH_STATE_B
// private let benchConstant = __BENCH_TIMESTAMP__
// BENCH_TOGGLE_END:swift_internal
```

### Multi-Module Cascade

The multi-module scenarios (`swift_multimodule`, `kmm_multimodule`) test dependency cascade rebuilds:

```
ModuleA (top) → depends on → ModuleB → depends on → ModuleC (leaf)
```

Changing ModuleC triggers rebuilds up the chain.

### Noise Reduction

- Optional warmup builds before measuring (disabled by default; not included in stats)
- Multiple trials with median-based reporting
- Controlled DerivedData location
- Gradle daemon pre-warmed before benchmarks
- Git-based toggle restoration

### Metrics Captured

**xcodebuild:**
- Total wall time
- Swift compile time (when available)
- Link time (when available)
- Swift files compiled count

**Gradle:**
- Total wall time
- Task execution count
- Up-to-date/cached task count
- Kotlin compile time (when available)

## Requirements

- macOS with Xcode installed
- Python 3.8+
- Gradle 8.5+ (wrapper included)
- JDK 17+ (for Kotlin compilation)
- Git (for toggle restoration)

## Troubleshooting

### "No Xcode project detected"

Set the project paths explicitly:
```bash
export BENCH_SWIFT_PROJECT="path/to/YourAppSwift.xcodeproj"
export BENCH_KMM_PROJECT="path/to/YourAppKMM.xcodeproj"
```

### Gradle build fails

Ensure you're in the project directory and Gradle wrapper works:
```bash
cd project
./gradlew help
```

Common issues:
- Missing JDK: Install JDK 17+ and set `JAVA_HOME`
- Network issues: Gradle needs to download dependencies on first run

### Gradle task not found

The harness auto-detects Gradle tasks. If detection fails, check:
```bash
cd project
./gradlew :kmp:shared:tasks --all | grep -i framework
```

### Simulator not available

Change the destination:
```bash
export BENCH_DESTINATION="platform=iOS Simulator,name=iPhone 15"
# Or for generic:
export BENCH_DESTINATION="generic/platform=iOS Simulator"
```

### Toggle not applying

Ensure:
1. Toggle file exists at the specified path
2. Markers are formatted exactly as shown
3. File path is relative to repo root

## Advanced Usage

### Running Subsets

```bash
# Only clean builds
python3 bench/run_bench.py --scenarios clean

# Only incremental builds
python3 bench/run_bench.py --scenarios incremental

# Only multi-module scenarios
python3 bench/run_bench.py --scenarios multimodule

# Specific combination
python3 bench/run_bench.py --scenarios swift_clean,kmm_incremental_opt,swift_multimodule
```

### Size Sweep (100/200/400 files)

```bash
python3 bench/sweep_sizes.py

# Custom sweep sizes
python3 bench/sweep_sizes.py --sizes 50,100,200
```

This will regenerate sources, update Xcode projects, run the incremental scenarios,
and write a combined report to `bench/results/size_sweep.md`.

For full pipeline runs, use `--sweep-sizes` to override sizes (e.g.,
`python3 bench/full_bench.py --sweep-sizes 50,100,200`).

### Custom Trial Count

```bash
# Quick test run
python3 bench/run_bench.py --trials 1 --warmup 0

# High-precision run
python3 bench/run_bench.py --trials 10 --warmup 2
```

### CI Integration

```bash
#!/bin/bash
set -euo pipefail

# Run benchmarks
python3 bench/run_bench.py --trials 5

# Check results
cat bench/results/summary.md

# Parse JSON for automated checks
jq '.scenarios.swift_clean.statistics.median' bench/results/results.json
```

## License

MIT
