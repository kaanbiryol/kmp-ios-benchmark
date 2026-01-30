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
| **Date** | 2026-01-29 23:45:26 |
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
| **iOS Incremental (Single Module)** | `4.90s` | baseline | ████░░░░░░░░░░░░░░░░░░░░░░░░░░ |
| **KMM Incremental (Single Module)** | `15.68s` | +220% slower | █████████████░░░░░░░░░░░░░░░░░ |
| **iOS Incremental (Public API Change)** | `4.72s` | baseline | ███░░░░░░░░░░░░░░░░░░░░░░░░░░░ |
| **KMM Incremental (Public API Change)** | `15.37s` | +225% slower | ████████████░░░░░░░░░░░░░░░░░░ |
| **iOS Incremental (3-Module Cascade)** | `15.69s` | baseline | █████████████░░░░░░░░░░░░░░░░░ |
| **KMM Incremental (3-Module Cascade)** | `35.10s` | +124% slower | █████████████████████████████░ |

---

## Comparison

### Single-Module Incremental Builds

| Metric | iOS-only | KMM | Difference |
|:-------|:--------:|:---:|:-----------|
| **Total Time** | `4.90s` | `15.68s` | +10.78s (+220%) |
| **Gradle** | - | `13.22s` | |
| **Xcode** | `4.90s` | `2.22s` | |

### Multi-Module Cascade Builds (Leaf Change)

| Scenario | Total | Gradle | Xcode | vs Swift |
|:---------|------:|-------:|------:|:---------|
| **Swift 3-Module Cascade** | `15.69s` | - | `15.69s` | baseline |
| **KMM 3-Module Cascade** | `35.10s` | `30.96s` | `3.31s` | +19.41s (+124%) |


---

## Detailed Statistics

| Scenario | Median | Min | Max | Std Dev |
|:---------|-------:|----:|----:|--------:|
| **iOS Incremental (Single Module)** | `4.90s` | 4.80s | 4.95s | ±0.07s |
| **KMM Incremental (Single Module)** | `15.68s` | 15.58s | 16.56s | ±0.54s |
| **iOS Incremental (Public API Change)** | `4.72s` | 4.68s | 5.04s | ±0.20s |
| **KMM Incremental (Public API Change)** | `15.37s` | 15.34s | 15.63s | ±0.16s |
| **iOS Incremental (3-Module Cascade)** | `15.69s` | 15.33s | 16.96s | ±0.86s |
| **KMM Incremental (3-Module Cascade)** | `35.10s` | 34.74s | 36.07s | ±0.69s |

---

## Binary Size

| Scenario | Framework Size | App Bundle Size | Compressed Size |
|:---------|---------------:|----------------:|----------------:|
| **iOS Incremental (Single Module)** | - | 12.9 MB | - |
| **KMM Incremental (Single Module)** | 52.8 MB | 22.4 MB | - |
| **iOS Incremental (Public API Change)** | - | 12.9 MB | - |
| **KMM Incremental (Public API Change)** | 52.8 MB | 22.4 MB | - |
| **iOS Incremental (3-Module Cascade)** | - | 38.6 MB | - |
| **KMM Incremental (3-Module Cascade)** | - | 43.6 MB | - |


---

## Per-Trial Breakdown

### iOS Incremental (Single Module)

> [INCREMENTAL] Change Swift module code → rebuild module + app

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 4.95s | - | 4.95s | OK |
| 2 | 4.80s | - | 4.80s | OK |
| 3 | 4.90s | - | 4.90s | OK |

### KMM Incremental (Single Module)

> [INCREMENTAL] Change Kotlin code → rebuild framework (default settings)

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 15.68s | 13.22s | 2.18s | OK |
| 2 | 16.56s | 13.86s | 2.51s | OK |
| 3 | 15.58s | 13.16s | 2.22s | OK |

### iOS Incremental (Public API Change)

> [INCREMENTAL] Change Swift public API → downstream recompile

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 5.04s | - | 5.04s | OK |
| 2 | 4.72s | - | 4.72s | OK |
| 3 | 4.68s | - | 4.68s | OK |

### KMM Incremental (Public API Change)

> [INCREMENTAL] Change Kotlin public API → full downstream recompile

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 15.34s | 12.93s | 2.18s | OK |
| 2 | 15.63s | 13.18s | 2.20s | OK |
| 3 | 15.37s | 12.95s | 2.17s | OK |

### iOS Incremental (3-Module Cascade)

> [INCREMENTAL] Change leaf module → cascade rebuild → app

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 16.96s | - | 16.96s | OK |
| 2 | 15.33s | - | 15.33s | OK |
| 3 | 15.69s | - | 15.69s | OK |

### KMM Incremental (3-Module Cascade)

> [INCREMENTAL] Change leaf module → cascade rebuild (default settings)

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 35.10s | 30.96s | 3.31s | OK |
| 2 | 34.74s | 30.75s | 3.22s | OK |
| 3 | 36.07s | 31.47s | 3.80s | OK |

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

*Raw logs: `/Users/kaanbiryol/Spaces/kmp-ios-benchmark/bench/results/sweep/400/raw/20260129_233557`*