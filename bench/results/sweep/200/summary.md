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
| **Date** | 2026-01-29 23:35:54 |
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
| **iOS Incremental (Single Module)** | `3.19s` | baseline | █████░░░░░░░░░░░░░░░░░░░░░░░░░ |
| **KMM Incremental (Single Module)** | `9.32s` | +192% slower | ██████████████░░░░░░░░░░░░░░░░ |
| **iOS Incremental (Public API Change)** | `3.21s` | baseline | █████░░░░░░░░░░░░░░░░░░░░░░░░░ |
| **KMM Incremental (Public API Change)** | `9.47s` | +195% slower | ███████████████░░░░░░░░░░░░░░░ |
| **iOS Incremental (3-Module Cascade)** | `8.00s` | baseline | ████████████░░░░░░░░░░░░░░░░░░ |
| **KMM Incremental (3-Module Cascade)** | `18.43s` | +130% slower | █████████████████████████████░ |

---

## Comparison

### Single-Module Incremental Builds

| Metric | iOS-only | KMM | Difference |
|:-------|:--------:|:---:|:-----------|
| **Total Time** | `3.19s` | `9.32s` | +6.13s (+192%) |
| **Gradle** | - | `7.17s` | |
| **Xcode** | `3.19s` | `2.02s` | |

### Multi-Module Cascade Builds (Leaf Change)

| Scenario | Total | Gradle | Xcode | vs Swift |
|:---------|------:|-------:|------:|:---------|
| **Swift 3-Module Cascade** | `8.00s` | - | `8.00s` | baseline |
| **KMM 3-Module Cascade** | `18.43s` | `15.18s` | `2.72s` | +10.43s (+130%) |


---

## Detailed Statistics

| Scenario | Median | Min | Max | Std Dev |
|:---------|-------:|----:|----:|--------:|
| **iOS Incremental (Single Module)** | `3.19s` | 3.16s | 3.32s | ±0.08s |
| **KMM Incremental (Single Module)** | `9.32s` | 9.32s | 9.42s | ±0.06s |
| **iOS Incremental (Public API Change)** | `3.21s` | 3.21s | 3.26s | ±0.03s |
| **KMM Incremental (Public API Change)** | `9.47s` | 9.29s | 9.60s | ±0.16s |
| **iOS Incremental (3-Module Cascade)** | `8.00s` | 7.82s | 8.24s | ±0.21s |
| **KMM Incremental (3-Module Cascade)** | `18.43s` | 18.32s | 18.72s | ±0.21s |

---

## Binary Size

| Scenario | Framework Size | App Bundle Size | Compressed Size |
|:---------|---------------:|----------------:|----------------:|
| **iOS Incremental (Single Module)** | - | 6.6 MB | - |
| **KMM Incremental (Single Module)** | 36.4 MB | 12.1 MB | - |
| **iOS Incremental (Public API Change)** | - | 6.6 MB | - |
| **KMM Incremental (Public API Change)** | 36.4 MB | 12.1 MB | - |
| **iOS Incremental (3-Module Cascade)** | - | 19.5 MB | - |
| **KMM Incremental (3-Module Cascade)** | - | 22.9 MB | - |


---

## Per-Trial Breakdown

### iOS Incremental (Single Module)

> [INCREMENTAL] Change Swift module code → rebuild module + app

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 3.32s | - | 3.32s | OK |
| 2 | 3.16s | - | 3.16s | OK |
| 3 | 3.19s | - | 3.19s | OK |

### KMM Incremental (Single Module)

> [INCREMENTAL] Change Kotlin code → rebuild framework (default settings)

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 9.32s | 7.17s | 2.00s | OK |
| 2 | 9.32s | 7.17s | 2.02s | OK |
| 3 | 9.42s | 7.16s | 2.10s | OK |

### iOS Incremental (Public API Change)

> [INCREMENTAL] Change Swift public API → downstream recompile

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 3.26s | - | 3.26s | OK |
| 2 | 3.21s | - | 3.21s | OK |
| 3 | 3.21s | - | 3.21s | OK |

### KMM Incremental (Public API Change)

> [INCREMENTAL] Change Kotlin public API → full downstream recompile

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 9.60s | 7.30s | 2.14s | OK |
| 2 | 9.47s | 7.25s | 2.05s | OK |
| 3 | 9.29s | 7.01s | 2.12s | OK |

### iOS Incremental (3-Module Cascade)

> [INCREMENTAL] Change leaf module → cascade rebuild → app

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 8.24s | - | 8.24s | OK |
| 2 | 7.82s | - | 7.82s | OK |
| 3 | 8.00s | - | 8.00s | OK |

### KMM Incremental (3-Module Cascade)

> [INCREMENTAL] Change leaf module → cascade rebuild (default settings)

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 18.42s | 15.18s | 2.72s | OK |
| 2 | 18.32s | 15.01s | 2.81s | OK |
| 3 | 18.72s | 15.54s | 2.67s | OK |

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

*Raw logs: `/Users/kaanbiryol/Spaces/kmp-ios-benchmark/bench/results/sweep/200/raw/20260129_233019`*