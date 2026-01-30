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
| **Date** | 2026-01-29 23:30:18 |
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
| **iOS Incremental (Single Module)** | `2.84s` | baseline | ███████░░░░░░░░░░░░░░░░░░░░░░░ |
| **KMM Incremental (Single Module)** | `6.92s` | +144% slower | █████████████████░░░░░░░░░░░░░ |
| **iOS Incremental (Public API Change)** | `2.79s` | baseline | ███████░░░░░░░░░░░░░░░░░░░░░░░ |
| **KMM Incremental (Public API Change)** | `6.96s` | +149% slower | █████████████████░░░░░░░░░░░░░ |
| **iOS Incremental (3-Module Cascade)** | `5.68s` | baseline | ██████████████░░░░░░░░░░░░░░░░ |
| **KMM Incremental (3-Module Cascade)** | `11.76s` | +107% slower | █████████████████████████████░ |

---

## Comparison

### Single-Module Incremental Builds

| Metric | iOS-only | KMM | Difference |
|:-------|:--------:|:---:|:-----------|
| **Total Time** | `2.84s` | `6.92s` | +4.08s (+144%) |
| **Gradle** | - | `4.77s` | |
| **Xcode** | `2.84s` | `2.02s` | |

### Multi-Module Cascade Builds (Leaf Change)

| Scenario | Total | Gradle | Xcode | vs Swift |
|:---------|------:|-------:|------:|:---------|
| **Swift 3-Module Cascade** | `5.68s` | - | `5.68s` | baseline |
| **KMM 3-Module Cascade** | `11.76s` | `8.57s` | `2.57s` | +6.08s (+107%) |


---

## Detailed Statistics

| Scenario | Median | Min | Max | Std Dev |
|:---------|-------:|----:|----:|--------:|
| **iOS Incremental (Single Module)** | `2.84s` | 2.78s | 3.18s | ±0.22s |
| **KMM Incremental (Single Module)** | `6.92s` | 6.70s | 7.59s | ±0.47s |
| **iOS Incremental (Public API Change)** | `2.79s` | 2.68s | 2.90s | ±0.11s |
| **KMM Incremental (Public API Change)** | `6.96s` | 6.69s | 7.37s | ±0.34s |
| **iOS Incremental (3-Module Cascade)** | `5.68s` | 5.62s | 5.75s | ±0.06s |
| **KMM Incremental (3-Module Cascade)** | `11.76s` | 11.37s | 11.88s | ±0.27s |

---

## Binary Size

| Scenario | Framework Size | App Bundle Size | Compressed Size |
|:---------|---------------:|----------------:|----------------:|
| **iOS Incremental (Single Module)** | - | 3.4 MB | - |
| **KMM Incremental (Single Module)** | 28.4 MB | 7.1 MB | - |
| **iOS Incremental (Public API Change)** | - | 3.4 MB | - |
| **KMM Incremental (Public API Change)** | 28.4 MB | 7.1 MB | - |
| **iOS Incremental (3-Module Cascade)** | - | 9.9 MB | - |
| **KMM Incremental (3-Module Cascade)** | - | 12.7 MB | - |


---

## Per-Trial Breakdown

### iOS Incremental (Single Module)

> [INCREMENTAL] Change Swift module code → rebuild module + app

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 2.84s | - | 2.84s | OK |
| 2 | 3.18s | - | 3.18s | OK |
| 3 | 2.78s | - | 2.78s | OK |

### KMM Incremental (Single Module)

> [INCREMENTAL] Change Kotlin code → rebuild framework (default settings)

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 7.59s | 5.26s | 2.19s | OK |
| 2 | 6.92s | 4.77s | 2.02s | OK |
| 3 | 6.70s | 4.62s | 1.95s | OK |

### iOS Incremental (Public API Change)

> [INCREMENTAL] Change Swift public API → downstream recompile

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 2.90s | - | 2.90s | OK |
| 2 | 2.68s | - | 2.68s | OK |
| 3 | 2.79s | - | 2.79s | OK |

### KMM Incremental (Public API Change)

> [INCREMENTAL] Change Kotlin public API → full downstream recompile

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 7.37s | 5.14s | 2.11s | OK |
| 2 | 6.96s | 4.80s | 2.03s | OK |
| 3 | 6.69s | 4.57s | 1.94s | OK |

### iOS Incremental (3-Module Cascade)

> [INCREMENTAL] Change leaf module → cascade rebuild → app

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 5.62s | - | 5.62s | OK |
| 2 | 5.68s | - | 5.68s | OK |
| 3 | 5.75s | - | 5.75s | OK |

### KMM Incremental (3-Module Cascade)

> [INCREMENTAL] Change leaf module → cascade rebuild (default settings)

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 11.76s | 8.57s | 2.77s | OK |
| 2 | 11.88s | 8.88s | 2.57s | OK |
| 3 | 11.37s | 8.42s | 2.56s | OK |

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

*Raw logs: `/Users/kaanbiryol/Spaces/kmp-ios-benchmark/bench/results/sweep/100/raw/20260129_232607`*