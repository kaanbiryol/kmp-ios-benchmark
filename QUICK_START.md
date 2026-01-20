# Quick Start Guide

Get the benchmark running in 5 minutes.

## 1. Prerequisites Check

```bash
# Check you have everything
xcodebuild -version    # Xcode 15.0+
swift --version        # Swift 5.9+
java -version          # JDK 17+
```

If missing anything, see [Prerequisites](#prerequisites) below.

## 2. Run the Benchmark

```bash
cd kmp-ios-benchmark

# Option A: Run full comparison (recommended first time)
./scripts/ios-comparison-benchmark.sh

# Option B: Run setup first (if you get errors)
# (Will open Xcode to resolve SPM packages)
./scripts/setup.sh
./scripts/ios-comparison-benchmark.sh
```

## 3. View Results

Results are saved to `results/comparison_YYYYMMDD_HHMMSS.txt`

Example output:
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

## What the Numbers Mean

- **Clean build:** Full build from scratch
- **No change:** Rebuild with no code changes (tests caching)
- **Touch Core:** Change in leaf module (most common scenario)
- **Touch FeatureA/B:** Changes higher in dependency tree

**Key Insight:** KMP takes **4-5x longer** for incremental builds.

## Common Issues

### "Native project not found"

```bash
# SPM packages need to be resolved first
open native/NativeBenchmark.xcodeproj
# Wait for SPM resolution, then close Xcode
```

### "Simulator not found"

```bash
# List your simulators
xcrun simctl list devices available | grep iPhone

# Update the script or run with specific simulator
export IOS_SIMULATOR="iPhone 15"
./scripts/ios-comparison-benchmark.sh
```

### Gradle build fails

```bash
# Make sure you're in the repo root
cd kmp-ios-benchmark

# Try building KMP modules individually
cd kmp
./gradlew :kmp-core:build
cd ..
```

## Next Steps

1. **Share with your team:** Send them the `results/` file
2. **Read improvements:** Check `IMPROVEMENTS.md` for making this more realistic
3. **Customize:** Add more modules to match your project scale
4. **Contribute:** Share your results from different hardware

## Prerequisites

### Install Xcode

```bash
# Install from Mac App Store or
xcode-select --install
```

### Install Java (JDK 17+)

```bash
# Using Homebrew
brew install openjdk@17

# Or download from: https://adoptium.net/
```

### Optional: Install Gradle

```bash
brew install gradle
# Or use the included wrapper (./gradlew)
```

## Running Individual Benchmarks

### Native iOS only

```bash
./scripts/ios-comparison-benchmark.sh --native-only
```

### KMP only

```bash
./scripts/ios-comparison-benchmark.sh --kmp-only

# Or use the dedicated KMP benchmark
./scripts/kmp-build-benchmark.sh
```

## Understanding the Results

### Developer Productivity Impact

If you do 50 code changes per day:

```
Native iOS: 50 × 2s  = 100s (~2 minutes)
KMP iOS:    50 × 10s = 500s (~8 minutes)

Lost per day: 6 minutes
Lost per week: 30 minutes per developer
Lost per team (5 devs): 2.5 hours per week
```

### When KMP Makes Sense

✅ Use KMP if:
- 70%+ shared code between platforms
- Android-first team expanding to iOS
- Business logic heavy (minimal UI iteration)

⚠️ Be cautious if:
- Balanced teams (have experienced iOS devs)
- Mixed UI and logic
- Need fast iteration cycles

❌ Avoid KMP if:
- iOS-first or iOS-heavy team
- UI-heavy app (lots of polishing needed)
- < 50% code can be shared

## Documentation

- **README.md** - Full project documentation
- **IMPROVEMENTS.md** - How to make benchmarks more realistic
- **STRUCTURE.md** - Repository organization guide
- **native/README.md** - Native iOS implementation details
- **kmp/README.md** - KMP implementation details

## Support

Having issues? Check:
1. This QUICK_START.md (you're here)
2. README.md for detailed info
3. STRUCTURE.md for understanding the layout
4. Create an issue in the repo

## Benchmark Duration

Expect:
- **Quick test:** 2-3 minutes (basic scenarios)
- **Full benchmark:** 5-10 minutes (all scenarios)
- **First run:** +2 minutes (dependency resolution)

Total time for first complete run: ~15 minutes

## Hardware Requirements

- **Minimum:** MacBook Pro M1, 16GB RAM
- **Recommended:** M2/M3 with 32GB RAM
- **Storage:** 5GB free space

Lower-spec machines will work but builds will be slower.
