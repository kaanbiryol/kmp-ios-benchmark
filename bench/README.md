# iOS/KMM Build Benchmark Harness

Automated, repeatable build-time benchmark comparing Swift-only and Kotlin Multiplatform (KMM) iOS build pipelines.

## Overview

This benchmark harness measures and compares:

- **Swift-only pipeline**: A Swift framework/module used by an iOS app
- **KMM pipeline**: Kotlin shared module compiled to iOS framework, used by iOS app

It captures wall-clock build times, detailed metrics, and generates reproducible median-based results.

## Quick Start

```bash
# Run all scenarios with default settings (7 trials each)
python bench/run_bench.py

# Run only Swift scenarios
python bench/run_bench.py --scenarios swift

# Run only KMM scenarios  
python bench/run_bench.py --scenarios kmm

# Run specific scenarios
python bench/run_bench.py --scenarios S1,S5,S9

# Use 5 trials instead of 7
python bench/run_bench.py --trials 5

# List all available scenarios
python bench/run_bench.py --list
```

## Scenarios

| ID | Name | Description |
|----|------|-------------|
| S1 | Swift Clean Build | Clean build of Swift-only pipeline |
| S2 | Swift Incremental iOS-Only | Touch only iOS app file, rebuild |
| S3 | Swift Incremental Internal | Swift module internal change |
| S4 | Swift Incremental Public API | Swift module public API change |
| S5 | KMM Clean Build E2E | Clean Gradle + iOS build |
| S6 | KMM Incremental iOS-Only | iOS-only change (no Gradle) |
| S7 | KMM Incremental Internal | Kotlin internal change |
| S8 | KMM Incremental Public API | Kotlin public API change |
| S9 | KMM XCFramework Packaging | Assemble full XCFramework |

### Scenario Filters

You can use these filters with `--scenarios`:

- `swift` - All Swift-only scenarios (S1-S4)
- `kmm` - All KMM scenarios (S5-S9)
- `clean` - All clean build scenarios (S1, S5)
- `incremental` - All incremental build scenarios

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `BENCH_WORKSPACE` | auto-detect | Path to .xcworkspace or .xcodeproj |
| `BENCH_IOS_SCHEME` | `App` | Xcode scheme name |
| `BENCH_SWIFT_MODULE_TARGET` | `SharedSwift` | Swift module target name |
| `BENCH_KMM_MODULE` | `:shared` | Gradle module path |
| `BENCH_KMM_FRAMEWORK_NAME` | `SharedKit` | KMM framework base name |
| `BENCH_CONFIGURATION` | `Debug` | Build configuration |
| `BENCH_DESTINATION` | `platform=iOS Simulator,name=iPhone 15` | Xcode destination |
| `BENCH_DERIVED_DATA` | `./.derivedDataBench` | DerivedData path |
| `BENCH_NUM_TRIALS` | `7` | Number of trials per scenario |
| `BENCH_WARMUP_RUNS` | `1` | Warmup runs before measuring |
| `BENCH_RESULTS_DIR` | `./bench-results` | Output directory |

### Example Configuration

```bash
# Configure for your project
export BENCH_WORKSPACE="MyApp.xcworkspace"
export BENCH_IOS_SCHEME="MyApp"
export BENCH_SWIFT_MODULE_TARGET="CoreModule"
export BENCH_KMM_MODULE=":shared"
export BENCH_KMM_FRAMEWORK_NAME="SharedKit"
export BENCH_DESTINATION="platform=iOS Simulator,name=iPhone 16 Pro"

# Run benchmarks
python bench/run_bench.py
```

## Output

Results are saved to `./bench-results/`:

```
bench-results/
├── results.json          # Full results with all metrics
├── summary.md            # Human-readable summary table
└── raw/
    └── 20240115_143022/  # Timestamped raw logs
        ├── S1_trial1_xcode.log
        ├── S5_trial1_gradle.log
        ├── S5_trial1_xcode.log
        └── ...
```

### results.json

Contains:
- Environment info (Xcode version, macOS, CPU, Git commit)
- Configuration used
- Per-scenario statistics (median, min, max, stddev)
- Per-trial detailed metrics

### summary.md

Markdown table showing:
- Scenario comparison with median times
- Gradle vs Xcode breakdown
- Swift files compiled
- Individual trial results

## Setting Up Toggle Files

For incremental build testing, you need to add toggle markers to your source files.

### Swift Module Toggle

Create a file in your Swift module (e.g., `SharedSwift/Sources/BenchToggle.swift`):

```swift
import Foundation

// BENCH_TOGGLE_START:swift_internal
// BENCH_STATE_A
private let benchInternalConstant = 42
// BENCH_STATE_B
// private let benchInternalConstant = 43
// BENCH_TOGGLE_END:swift_internal

// BENCH_TOGGLE_START:swift_public
// BENCH_STATE_A
public func benchPublicFunction() -> Int {
    return benchInternalConstant
}
// BENCH_STATE_B
// public func benchPublicFunction() -> String {
//     return String(benchInternalConstant)
// }
// BENCH_TOGGLE_END:swift_public
```

Set the environment variable:
```bash
export BENCH_SWIFT_TOGGLE_FILE="SharedSwift/Sources/BenchToggle.swift"
```

### Kotlin Module Toggle

Create a file in your shared module (e.g., `shared/src/commonMain/kotlin/BenchToggle.kt`):

```kotlin
package com.example.shared

// BENCH_TOGGLE_START:kotlin_internal
// BENCH_STATE_A
private const val benchInternalConstant = 42
// BENCH_STATE_B
// private const val benchInternalConstant = 43
// BENCH_TOGGLE_END:kotlin_internal

// BENCH_TOGGLE_START:kotlin_public
// BENCH_STATE_A
fun benchPublicFunction(): Int {
    return benchInternalConstant
}
// BENCH_STATE_B
// fun benchPublicFunction(): String {
//     return benchInternalConstant.toString()
// }
// BENCH_TOGGLE_END:kotlin_public
```

Set the environment variable:
```bash
export BENCH_KOTLIN_TOGGLE_FILE="shared/src/commonMain/kotlin/BenchToggle.kt"
```

### iOS App Toggle

Create a file in your iOS app (e.g., `App/Sources/BenchToggle.swift`):

```swift
import Foundation

// BENCH_TOGGLE_START:ios_app
// BENCH_STATE_A
private let appBenchConstant = "version_a"
// BENCH_STATE_B
// private let appBenchConstant = "version_b"
// BENCH_TOGGLE_END:ios_app
```

Set the environment variable:
```bash
export BENCH_IOS_APP_TOGGLE_FILE="App/Sources/BenchToggle.swift"
```

## How It Works

### Build Process

1. **Swift-only builds**: Uses `xcodebuild` with controlled DerivedData path
2. **KMM builds**: 
   - Runs Gradle task (e.g., `linkDebugFrameworkIosSimulatorArm64`)
   - Copies framework to expected location
   - Runs `xcodebuild`

### Noise Reduction

- Warmup builds before measuring (not included in stats)
- Multiple trials with median-based reporting
- Controlled DerivedData location
- Git-based toggle restoration

### Metrics Captured

**xcodebuild:**
- Total wall time
- Swift compile time (when available)
- Link time (when available)
- Swift files compiled count
- Warnings/errors count

**Gradle:**
- Total wall time
- Task execution count
- Up-to-date/cached task count
- Kotlin compile time (when available)

## Requirements

- macOS with Xcode installed
- Python 3.8+
- Gradle wrapper (for KMM scenarios)
- Git (for toggle restoration)

## Troubleshooting

### "No Xcode workspace/project detected"

Set the workspace path explicitly:
```bash
export BENCH_WORKSPACE="path/to/YourApp.xcworkspace"
```

### Gradle task not found

The harness auto-detects Gradle tasks. If detection fails, check:
```bash
./gradlew :shared:tasks --all | grep -i framework
```

Then set override if needed:
```bash
export BENCH_KMM_FRAMEWORK_TASK=":shared:linkDebugFrameworkIosSimulatorArm64"
```

### Simulator not available

Change the destination:
```bash
export BENCH_DESTINATION="platform=iOS Simulator,name=iPhone 14"
# Or for generic:
export BENCH_DESTINATION="generic/platform=iOS Simulator"
```

### Toggle not applying

Ensure:
1. Toggle file exists at the specified path
2. Markers are formatted exactly as shown above
3. File path is relative to repo root

## Advanced Usage

### Running Subsets

```bash
# Only clean builds
python bench/run_bench.py --scenarios clean

# Only incremental builds
python bench/run_bench.py --scenarios incremental

# Specific combination
python bench/run_bench.py --scenarios S1,S3,S5,S7
```

### Custom Trial Count

```bash
# Quick test run
python bench/run_bench.py --trials 3 --warmup 0

# High-precision run
python bench/run_bench.py --trials 15 --warmup 2
```

### CI Integration

```bash
#!/bin/bash
set -euo pipefail

# Configure
export BENCH_WORKSPACE="App.xcworkspace"
export BENCH_IOS_SCHEME="App"
export BENCH_NUM_TRIALS=5

# Run benchmarks
python bench/run_bench.py --scenarios S1,S5

# Check results
cat bench-results/summary.md
```

## License

MIT
