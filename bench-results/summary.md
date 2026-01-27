# iOS vs KMM Build Benchmark Results

---

## Environment

| Property | Value |
|----------|-------|
| **Xcode** | Xcode 26.0.1 Build version 17A400 |
| **macOS** | 26.2 |
| **CPU** | Apple M4 Pro |
| **Memory** | 48.0 GB |
| **Kotlin** | 1.9.20 |
| **Gradle** | 8.5 |
| **Git Commit** | `unknown` |
| **Date** | 2026-01-26 10:13:11 |
| **Trials** | 3 per scenario |

---

## Results

| Scenario | Time | Visualization |
|:---------|-----:|:--------------|
| **iOS Clean Build** | `9.11s` | ███████████████░░░░░░░░░░░░░░░ |
| **KMM Clean Build** | `17.13s` | █████████████████████████████░ |
| **iOS Module Change** | `3.51s` | ██████░░░░░░░░░░░░░░░░░░░░░░░░ |
| **KMM Module Change** | `8.62s` | ███████████████░░░░░░░░░░░░░░░ |

---

## Comparison

### Clean Builds

| Metric | iOS-only | KMM | Difference |
|:-------|:--------:|:---:|:-----------|
| **Total Time** | `9.11s` | `17.13s` | +8.02s (+88%) |
| **Gradle** | - | `7.32s` | |
| **Xcode** | `9.11s` | `9.63s` | |

### Incremental Builds (Module Change)

| Metric | iOS-only | KMM | Difference |
|:-------|:--------:|:---:|:-----------|
| **Total Time** | `3.51s` | `8.62s` | +5.11s (+145%) |
| **Gradle** | - | `6.49s` | |
| **Xcode** | `3.51s` | `2.11s` | |

---

## Detailed Statistics

| Scenario | Median | Min | Max | Std Dev |
|:---------|-------:|----:|----:|--------:|
| **iOS Clean Build** | `9.11s` | 8.90s | 9.28s | ±0.19s |
| **KMM Clean Build** | `17.13s` | 16.97s | 17.22s | ±0.12s |
| **iOS Module Change** | `3.51s` | 3.47s | 3.62s | ±0.08s |
| **KMM Module Change** | `8.62s` | 8.60s | 8.86s | ±0.14s |

---

## Per-Trial Breakdown

### iOS Clean Build

> Clean DerivedData → build Swift module + app from scratch

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 8.90s | - | 8.90s | OK |
| 2 | 9.11s | - | 9.11s | OK |
| 3 | 9.28s | - | 9.28s | OK |

### KMM Clean Build

> Clean all → build Kotlin framework + app from scratch

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 16.97s | 7.32s | 9.63s | OK |
| 2 | 17.13s | 7.48s | 9.64s | OK |
| 3 | 17.22s | 7.09s | 10.10s | OK |

### iOS Module Change

> Update Swift module → use in app → build app

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 3.62s | - | 3.62s | OK |
| 2 | 3.51s | - | 3.51s | OK |
| 3 | 3.47s | - | 3.47s | OK |

### KMM Module Change

> Update Kotlin code → build framework → use in app → build app

| Trial | Total | Gradle | Xcode | Status |
|------:|------:|-------:|------:|:------:|
| 1 | 8.86s | 6.65s | 2.19s | OK |
| 2 | 8.62s | 6.48s | 2.11s | OK |
| 3 | 8.60s | 6.48s | 2.08s | OK |

---

## Notes

- All times are **wall-clock times** in seconds
- **Median** is used as the primary metric (more robust than mean)
- Gradle daemon is warmed up before benchmarks start

### Scenarios

| ID | Type | Description |
|:---|:-----|:------------|
| S1 | iOS Clean | Clean DerivedData → build from scratch |
| S2 | KMM Clean | Clean all → build Kotlin + app from scratch |
| S3 | iOS Incremental | Change Swift module → rebuild app |
| S4 | KMM Incremental | Change Kotlin → rebuild framework → rebuild app |

---

*Raw logs: `/Users/kaanbiryol/Spaces/kmp-ios-benchmark/bench-results/raw/20260126_100939`*