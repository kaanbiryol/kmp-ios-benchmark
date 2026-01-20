# KMP iOS Benchmark

A comprehensive benchmarking suite comparing **Native iOS** (Swift/SPM) vs **Kotlin Multiplatform (KMP)** iOS build performance.

## 🎯 Purpose

Evaluate whether adopting KMP makes sense for iOS development by measuring:
- Clean build times
- Incremental build times
- Cache effectiveness
- Developer productivity impact
- Multi-module scaling behavior

## 📊 Quick Results

Latest benchmark (Jan 20, 2026) on MacBook Pro M3:

```
╔═══════════════════════╤═══════════╤════════════╤════════════╗
║ Scenario              │ Native    │ KMP        │ Diff       ║
╠═══════════════════════╪═══════════╪════════════╪════════════╣
║ Clean build           │       6s  │      11s   │     +83%   ║
║ No change (cache)     │       3s  │       1s   │     -66%   ║
║ Touch Core (leaf)     │       2s  │      10s   │    +400%   ║
║ Touch FeatureA (mid)  │       2s  │      11s   │    +450%   ║
║ Touch FeatureB (top)  │       2s  │      11s   │    +450%   ║
╚═══════════════════════╧═══════════╧════════════╧════════════╝
```

**Key Finding:** KMP incremental builds are **4-5x slower** than native iOS.

## 🏗 Architecture

Both projects use identical module structures to ensure fair comparison:

```
App
├── FeatureB (depends on FeatureA + Core) ← Diamond dependency
│   ├── FeatureA (depends on Core)
│   │   └── Core (leaf module, no dependencies)
│   └── Core
```

### Native iOS
- **Technology:** Swift 5.0 + SwiftUI
- **Modules:** Swift Package Manager (SPM) local packages
- **Compilation:** Incremental Swift compiler

### KMP
- **Technology:** Kotlin 2.0 + Compose Multiplatform
- **Modules:** Gradle multi-project
- **Compilation:** Kotlin/Native to XCFramework

## 🚀 Quick Start

### Prerequisites

- macOS 13.0+
- Xcode 15.0+
- JDK 17+
- Gradle 8.0+

### Run Comparison Benchmark

```bash
# Clone the repo
cd kmp-ios-benchmark

# Run full comparison
./scripts/ios-comparison-benchmark.sh

# Results will be in results/comparison_YYYYMMDD_HHMMSS.txt
```

### Run Individual Benchmarks

```bash
# Native iOS only
./scripts/ios-comparison-benchmark.sh --native-only

# KMP only
./scripts/ios-comparison-benchmark.sh --kmp-only
```

## 📁 Project Structure

```
kmp-ios-benchmark/
├── README.md                          # This file
├── IMPROVEMENTS.md                    # Guide for making benchmarks more realistic
│
├── native/                            # Native iOS implementation
│   ├── NativeBenchmark.xcodeproj     # Xcode project
│   ├── NativeBenchmark/              # Main app
│   ├── CoreModule/                   # SPM package (leaf)
│   ├── FeatureAModule/               # SPM package (depends on Core)
│   └── FeatureBModule/               # SPM package (diamond dependency)
│
├── kmp/                               # KMP implementation
│   ├── kmp-core/                     # Gradle module (leaf)
│   ├── kmp-feature-a/                # Gradle module (depends on core)
│   └── kmp-feature-b/                # Gradle module (diamond dependency)
│
├── scripts/
│   ├── ios-comparison-benchmark.sh   # Main comparison script
│   ├── kmp-build-benchmark.sh        # KMP-only benchmark
│   └── run-ios.sh                    # Automated iOS build & run
│
└── results/                           # Benchmark results
    ├── comparison_YYYYMMDD.txt       # Comparison reports
    └── benchmark_YYYYMMDD.txt        # Individual benchmark logs
```

## 🧪 What Gets Tested

### Build Scenarios

| Scenario | What It Tests |
|----------|---------------|
| **Clean Build** | Full build from scratch (measures baseline performance) |
| **No-Change Build** | Rebuild without changes (tests cache effectiveness) |
| **Touch Core (leaf)** | Modify leaf module (tests cascade rebuild impact) |
| **Touch FeatureA (mid)** | Modify middle module (tests partial dependency rebuild) |
| **Touch FeatureB (top)** | Modify top module (tests minimal dependency rebuild) |

### Key Differences

**Native iOS (SPM):**
- ✅ True incremental compilation
- ✅ Only rebuilds changed module + direct dependents
- ✅ Fast iterative development

**KMP (Kotlin/Native):**
- ❌ Rebuilds entire iOS framework for ANY change
- ❌ No incremental compilation at framework level
- ⚠️ Slow iterative development

## 📈 Interpreting Results

### What the Numbers Mean

```
Touch Core: 2s (Native) vs 10s (KMP) = +400%
```

This means:
- **Touching the core module** (used by everything)
- **Native iOS:** Incrementally recompiles ~2s
- **KMP:** Rebuilds entire framework ~10s
- **Impact:** 5x slower for common changes

### Developer Productivity Impact

Assuming 50 code changes per day:

| Metric | Native iOS | KMP iOS |
|--------|-----------|---------|
| Time per change | 2s | 10s |
| Daily build time | 100s (~2 min) | 500s (~8 min) |
| Weekly build time | ~10 minutes | ~40 minutes |
| **Lost per week** | - | **30 minutes** |

Over a team of 5 iOS developers, that's **2.5 hours/week** lost to builds.

## 🔬 Benchmark Methodology

### Measurement

```bash
# Each test:
1. Make code change (add comment to file)
2. Measure build time: start -> build complete
3. Revert change
4. Record duration
```

### Consistency

- All tests run on same hardware
- Machine idle during benchmarks
- Network access disabled (offline builds)
- Xcode/Gradle caches warmed up before measurement

### Build Commands

**Native iOS:**
```bash
xcodebuild -project NativeBenchmark.xcodeproj \
           -scheme NativeBenchmark \
           -destination 'platform=iOS Simulator,name=iPhone 15 Pro' \
           -configuration Debug \
           build
```

**KMP:**
```bash
./gradlew :appDS:linkDebugFrameworkIosSimulatorArm64 --build-cache
```

## 🎯 When to Use KMP (Based on Results)

### ✅ Good Fit

- **Android-first teams** expanding to iOS
- **70%+ shared code** (business logic heavy)
- **Small iOS team** (can leverage Android devs)
- **Backend/data-driven apps** (minimal UI iteration)

### ⚠️ Evaluate Carefully

- **Balanced iOS/Android teams**
- **50-70% shared code**
- **Mixed UI/logic** apps
- **Moderate iteration requirements**

### ❌ Probably Not Worth It

- **iOS-first or iOS-only teams**
- **<50% shareable code** (platform-specific UI)
- **UI-heavy apps** (requires fast iteration)
- **Performance-critical** applications

## 🔧 Extending the Benchmark

See [IMPROVEMENTS.md](./IMPROVEMENTS.md) for:
- Adding more modules (5, 15, 30+)
- Adding more code per module
- Testing different change types
- Measuring full developer cycle
- CI/CD simulation
- Memory & CPU profiling

## 📝 Adding Your Results

Run on your hardware and contribute:

```bash
# Run benchmark
./scripts/ios-comparison-benchmark.sh > my_results.txt

# Document hardware
echo "Hardware: MacBook Pro M3 Max, 64GB RAM" >> my_results.txt
echo "macOS: 15.1, Xcode: 16.0, JDK: 17.0.2" >> my_results.txt

# Share results (optional)
# Create PR with: results/hardware_name_YYYYMMDD.txt
```

## 🐛 Troubleshooting

### "Native project not found"

```bash
# Open Xcode project once to resolve SPM packages
open native/NativeBenchmark.xcodeproj
# Wait for SPM resolution to complete, then close
```

### "Simulator not found"

```bash
# List available simulators
xcrun simctl list devices available | grep iPhone

# Update script with your simulator
export IOS_SIMULATOR="iPhone 15"
```

### "Gradle build failed"

```bash
# Sync Gradle in parent project first
cd /path/to/parent/android/project
./gradlew :features:kmp-core:build
```

## 📚 Resources

- [Kotlin Multiplatform Docs](https://kotlinlang.org/docs/multiplatform.html)
- [Compose Multiplatform](https://www.jetbrains.com/lp/compose-multiplatform/)
- [Swift Package Manager](https://swift.org/package-manager/)
- [Xcode Build Performance](https://developer.apple.com/documentation/xcode/improving-build-efficiency-with-good-coding-practices)

## 🤝 Contributing

Contributions welcome:
- Additional test scenarios
- More modules for scale testing
- Results from different hardware
- CI/CD integration
- Documentation improvements

## 📄 License

MIT License - feel free to use and modify for your team's evaluation.

## 🙏 Credits

Created to help teams make informed decisions about KMP adoption.

---

**Questions?** Open an issue or reach out to the team.
