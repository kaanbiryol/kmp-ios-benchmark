# iOS vs KMM Build Benchmark Results

---

## Environment

| Property | Value |
|----------|-------|
| **Xcode** | Xcode 26.0.1 Build version 17A400 |
| **macOS** | 26.2 |
| **CPU** | Apple M4 Pro |
| **Memory** | 48.0 GB |
| **Kotlin** | unknown |
| **Gradle** | unknown |
| **Git Commit** | `d9955ae6cc05` |
| **Date** | 2026-01-29 23:26:06 |
| **Trials** | 3 per scenario |

---

## Methodology

### What We Measure

Each scenario measures **wall-clock time** for a specific build operation:

| Build Type | What It Measures |
|:-----------|:-----------------|
| **Clean Build** | Full build from scratch after clearing all caches (DerivedData + Gradle) |
| **Incremental Build** | Time to rebuild after a single-line code change in module internals |
| **Multi-Module Cascade** | Rebuild time when changing a leaf module that other modules depend on |

### KMM Build Configuration

KMM scenarios use default Gradle settings to reflect realistic build times:

- `kotlin.incremental.native=false` (default)
- `kotlin.native.cacheKind.*=static` (compiler caches for dependencies)
- `org.gradle.caching=true` (Gradle build cache)
- `org.gradle.configuration-cache=true`
- `org.gradle.parallel=true`
- Gradle daemon warmed up before benchmarks

### Build Targets

- **iOS/Swift**: Single architecture build for iOS Simulator (arm64)
- **KMM**: `linkDebugFrameworkIosSimulatorArm64` (single arch, debug mode)

---

## Results

| Scenario | Time | vs Baseline | Visualization |
|:---------|-----:|:------------|:--------------|
| **iOS Clean Build** | `9.18s` | baseline | ██████░░░░░░░░░░░░░░░░░░░░░░░░ |
| **KMM Clean Build** | `13.96s` | +52% slower | ██████████░░░░░░░░░░░░░░░░░░░░ |
| **KMM Clean Build (Cold Daemon)** | `22.54s` | +146% slower | ████████████████░░░░░░░░░░░░░░ |
| **iOS Incremental (Single Module)** | `3.19s` | baseline | ██░░░░░░░░░░░░░░░░░░░░░░░░░░░░ |
| **KMM Incremental (Single Module)** | `10.36s` | +225% slower | ███████░░░░░░░░░░░░░░░░░░░░░░░ |
| **KMM Incremental (Single Module, Native Incremental)** | `7.40s` | baseline | █████░░░░░░░░░░░░░░░░░░░░░░░░░ |
| **iOS Incremental (Public API Change)** | `3.27s` | baseline | ██░░░░░░░░░░░░░░░░░░░░░░░░░░░░ |
| **KMM Incremental (Public API Change)** | `9.40s` | +187% slower | ██████░░░░░░░░░░░░░░░░░░░░░░░░ |
| **iOS Incremental (3-Module Cascade)** | `7.88s` | baseline | █████░░░░░░░░░░░░░░░░░░░░░░░░░ |
| **KMM Incremental (3-Module Cascade)** | `19.00s` | +141% slower | █████████████░░░░░░░░░░░░░░░░░ |
| **iOS Clean Build (Release)** | `15.48s` | baseline | ███████████░░░░░░░░░░░░░░░░░░░ |
| **KMM Clean Build (Release)** | `40.54s` | +162% slower | █████████████████████████████░ |

---

## Comparison

### Single-Module Clean Builds

| Metric | iOS-only | KMM | Difference |
|:-------|:--------:|:---:|:-----------|
| **Total Time** | `9.18s` | `13.96s` | +4.78s (+52%) |
| **Gradle** | - | `7.62s` | |
| **Xcode** | `9.18s` | `6.18s` | |

### Single-Module Incremental Builds

| Metric | iOS-only | KMM | Difference |
|:-------|:--------:|:---:|:-----------|
| **Total Time** | `3.19s` | `10.36s` | +7.17s (+225%) |
| **Gradle** | - | `8.13s` | |
| **Xcode** | `3.19s` | `2.05s` | |

### Multi-Module Cascade Builds (Leaf Change)

| Scenario | Total | Gradle | Xcode | vs Swift |
|:---------|------:|-------:|------:|:---------|
| **Swift 3-Module Cascade** | `7.88s` | - | `7.88s` | baseline |
| **KMM 3-Module Cascade** | `19.00s` | `15.87s` | `2.63s` | +11.11s (+141%) |


---

## Detailed Statistics

| Scenario | Median | Min | Max | Std Dev |
|:---------|-------:|----:|----:|--------:|
| **iOS Clean Build** | `9.18s` | 8.90s | 9.92s | ±0.53s |
| **KMM Clean Build** | `13.96s` | 13.38s | 15.61s | ±1.15s |
| **KMM Clean Build (Cold Daemon)** | `22.54s` | 22.32s | 23.04s | ±0.37s |
| **iOS Incremental (Single Module)** | `3.19s` | 3.15s | 3.26s | ±0.06s |
| **KMM Incremental (Single Module)** | `10.36s` | 9.73s | 11.24s | ±0.76s |
| **KMM Incremental (Single Module, Native Incremental)** | `7.40s` | 7.37s | 7.83s | ±0.26s |
| **iOS Incremental (Public API Change)** | `3.27s` | 3.23s | 3.30s | ±0.03s |
| **KMM Incremental (Public API Change)** | `9.40s` | 9.33s | 9.41s | ±0.04s |
| **iOS Incremental (3-Module Cascade)** | `7.88s` | 7.84s | 7.95s | ±0.06s |
| **KMM Incremental (3-Module Cascade)** | `19.00s` | 18.37s | 19.22s | ±0.44s |
| **iOS Clean Build (Release)** | `15.48s` | 15.34s | 15.70s | ±0.18s |
| **KMM Clean Build (Release)** | `40.54s` | 39.76s | 41.61s | ±0.93s |

---

## Binary Size

| Scenario | Framework Size | App Bundle Size | Compressed Size |
|:---------|---------------:|----------------:|----------------:|
| **iOS Clean Build** | - | 6.6 MB | - |
| **KMM Clean Build** | 36.4 MB | 12.1 MB | - |
| **KMM Clean Build (Cold Daemon)** | 36.4 MB | 12.1 MB | - |
| **iOS Incremental (Single Module)** | - | 6.6 MB | - |
| **KMM Incremental (Single Module)** | 36.4 MB | 12.1 MB | - |
| **KMM Incremental (Single Module, Native Incremental)** | 41.3 MB | 12.6 MB | - |
| **iOS Incremental (Public API Change)** | - | 6.6 MB | - |
| **KMM Incremental (Public API Change)** | 36.4 MB | 12.1 MB | - |
| **iOS Incremental (3-Module Cascade)** | - | 19.5 MB | - |
| **KMM Incremental (3-Module Cascade)** | - | 22.9 MB | - |
| **iOS Clean Build (Release)** | - | 4.4 MB | 0.7 MB |
| **KMM Clean Build (Release)** | 20.3 MB | 9.9 MB | 1.4 MB |


---

## Per-Trial Breakdown

### iOS Clean Build

> [CLEAN] Delete DerivedData → build Swift module + app from scratch

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 9.18s | - | 9.18s | OK |
| 2 | 8.90s | - | 8.90s | OK |
| 3 | 9.92s | - | 9.92s | OK |

### KMM Clean Build

> [CLEAN] Gradle clean + delete DerivedData → build Kotlin framework + app from scratch

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 15.61s | 9.04s | 6.41s | OK |
| 2 | 13.96s | 7.62s | 6.19s | OK |
| 3 | 13.38s | 7.39s | 5.84s | OK |

### KMM Clean Build (Cold Daemon)

> [CLEAN] Cold Gradle daemon start → build framework from scratch

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 23.04s | 17.05s | 5.79s | OK |
| 2 | 22.54s | 16.48s | 5.84s | OK |
| 3 | 22.33s | 16.33s | 5.81s | OK |

### iOS Incremental (Single Module)

> [INCREMENTAL] Change Swift module code → rebuild module + app

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 3.26s | - | 3.26s | OK |
| 2 | 3.14s | - | 3.14s | OK |
| 3 | 3.19s | - | 3.19s | OK |

### KMM Incremental (Single Module)

> [INCREMENTAL] Change Kotlin code → rebuild framework (default settings)

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 11.24s | 9.04s | 2.05s | OK |
| 2 | 10.36s | 8.13s | 2.07s | OK |
| 3 | 9.74s | 7.58s | 2.00s | OK |

### KMM Incremental (Single Module, Native Incremental)

> [INCREMENTAL][EXPERIMENTAL] Change Kotlin code → rebuild framework with kotlin.incremental.native

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 7.83s | 5.56s | 2.09s | OK |
| 2 | 7.40s | 5.19s | 2.05s | OK |
| 3 | 7.37s | 5.16s | 2.05s | OK |

### iOS Incremental (Public API Change)

> [INCREMENTAL] Change Swift public API → downstream recompile

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 3.30s | - | 3.30s | OK |
| 2 | 3.27s | - | 3.27s | OK |
| 3 | 3.23s | - | 3.23s | OK |

### KMM Incremental (Public API Change)

> [INCREMENTAL] Change Kotlin public API → full downstream recompile

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 9.40s | 7.28s | 1.96s | OK |
| 2 | 9.33s | 7.12s | 2.03s | OK |
| 3 | 9.41s | 7.27s | 1.98s | OK |

### iOS Incremental (3-Module Cascade)

> [INCREMENTAL] Change leaf module → cascade rebuild → app

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 7.88s | - | 7.88s | OK |
| 2 | 7.95s | - | 7.95s | OK |
| 3 | 7.84s | - | 7.84s | OK |

### KMM Incremental (3-Module Cascade)

> [INCREMENTAL] Change leaf module → cascade rebuild (default settings)

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 19.00s | 15.87s | 2.60s | OK |
| 2 | 18.37s | 15.25s | 2.63s | OK |
| 3 | 19.22s | 15.92s | 2.81s | OK |

### iOS Clean Build (Release)

> [CLEAN] Release mode Swift build

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 15.70s | - | 15.70s | OK |
| 2 | 15.48s | - | 15.48s | OK |
| 3 | 15.34s | - | 15.34s | OK |

### KMM Clean Build (Release)

> [CLEAN] Release mode framework build

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 40.54s | 35.56s | 4.73s | OK |
| 2 | 41.61s | 36.02s | 5.32s | OK |
| 3 | 39.76s | 34.89s | 4.63s | OK |

---

## Notes

### Timing Breakdown

| Column | Description |
|:-------|:------------|
| **Total** | Wall-clock time from start to finish (Gradle + Xcode + framework copy) |
| **Gradle** | Time spent running Kotlin/Native compilation and framework linking |
| **Xcode** | Time spent in xcodebuild (Swift compilation + app bundling) |

### Key Observations

- **Median** is used as the primary metric (more robust to outliers than mean)
- Gradle daemon is warmed up before benchmarks to avoid JIT overhead
- Swift incremental builds only recompile changed files
- Kotlin/Native re-links the entire framework on each change (even with incremental klib)
- The `kotlin.incremental.native=true` flag reduces klib recompilation but linking overhead remains

### Scenarios

| ID | Type | Native Incremental | Fast LLVM | Description |
|:---|:-----|:------------------:|:---------:|:------------|
| swift_clean | swift | - | - | [CLEAN] Delete DerivedData → build Swift module + app from scratch |
| kmm_clean | kmm | ❌ false | - | [CLEAN] Gradle clean + delete DerivedData → build Kotlin framework + app from scratch |
| kmm_clean_cold | kmm | ❌ false | - | [CLEAN] Cold Gradle daemon start → build framework from scratch |
| swift_incremental | swift | - | - | [INCREMENTAL] Change Swift module code → rebuild module + app |
| kmm_incremental | kmm | ❌ false | - | [INCREMENTAL] Change Kotlin code → rebuild framework (default settings) |
| kmm_incremental_opt | kmm | ✅ true | - | [INCREMENTAL][EXPERIMENTAL] Change Kotlin code → rebuild framework with kotlin.incremental.native |
| swift_incremental_public | swift | - | - | [INCREMENTAL] Change Swift public API → downstream recompile |
| kmm_incremental_public | kmm | ❌ false | - | [INCREMENTAL] Change Kotlin public API → full downstream recompile |
| swift_multimodule | swift_multimodule | - | - | [INCREMENTAL] Change leaf module → cascade rebuild → app |
| kmm_multimodule | kmm_multimodule_separate | ❌ false | - | [INCREMENTAL] Change leaf module → cascade rebuild (default settings) |
| swift_clean_release | swift | - | - | [CLEAN] Release mode Swift build |
| kmm_clean_release | kmm | ❌ false | - | [CLEAN] Release mode framework build |

---

*Raw logs: `/Users/kaanbiryol/Spaces/kmp-ios-benchmark/bench/results/raw/20260129_231409`*