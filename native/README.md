# Native iOS Benchmark Implementation

Swift + SwiftUI + Swift Package Manager implementation for iOS benchmarking.

## Structure

```
native/
├── NativeBenchmark.xcodeproj    # Xcode project
├── NativeBenchmark/             # Main app target
│   ├── NativeBenchmarkApp.swift
│   └── ContentView.swift
├── CoreModule/                  # SPM local package (leaf)
│   ├── Package.swift
│   ├── Sources/CoreModule/
│   └── Tests/CoreModuleTests/
├── FeatureAModule/              # SPM local package (depends on Core)
│   ├── Package.swift
│   ├── Sources/FeatureAModule/
│   └── Tests/FeatureAModuleTests/
└── FeatureBModule/              # SPM local package (diamond)
    ├── Package.swift
    ├── Sources/FeatureBModule/
    └── Tests/FeatureBModuleTests/
```

## Building

### Command Line

```bash
xcodebuild -project NativeBenchmark.xcodeproj \
           -scheme NativeBenchmark \
           -destination 'platform=iOS Simulator,name=iPhone 15 Pro' \
           -configuration Debug \
           build
```

### Xcode GUI

1. Open `NativeBenchmark.xcodeproj`
2. Wait for SPM package resolution
3. Select simulator (iPhone 15 Pro recommended)
4. Press ⌘B to build or ⌘R to run

## Module Dependencies

```
NativeBenchmark (app)
├── FeatureBModule
│   ├── FeatureAModule
│   │   └── CoreModule
│   └── CoreModule (diamond dependency)
```

## What Gets Compiled

When you build:
1. **First time:** All modules compile sequentially
2. **Incremental:** Only changed module + dependents recompile
3. **No changes:** Immediate (uses cache)

### Example Build Flow

```
Change CoreModule → 
  Compile CoreModule (0.5s) →
  Compile FeatureAModule (0.5s) →
  Compile FeatureBModule (0.5s) →
  Link NativeBenchmark (0.5s)
Total: ~2s
```

**Key Advantage:** True incremental compilation at module level.

## Benchmarking

To measure build times:

```bash
# Clean build
xcodebuild clean -project NativeBenchmark.xcodeproj -scheme NativeBenchmark
time xcodebuild -project NativeBenchmark.xcodeproj \
                -scheme NativeBenchmark \
                -destination 'platform=iOS Simulator,name=iPhone 15 Pro' \
                build

# Incremental (touch a file)
echo "// test" >> CoreModule/Sources/CoreModule/CoreUtils.swift
time xcodebuild -project NativeBenchmark.xcodeproj \
                -scheme NativeBenchmark \
                -destination 'platform=iOS Simulator,name=iPhone 15 Pro' \
                build
```

## Comparison to KMP

| Aspect | Native iOS (SPM) | KMP |
|--------|-----------------|-----|
| **Incremental builds** | ✅ Per-module | ❌ Full framework |
| **Build time (clean)** | ~6s | ~11s |
| **Build time (incremental)** | ~2s | ~10s |
| **Memory usage** | 4-8 GB | 8-16 GB |
| **Cache effectiveness** | Excellent | Limited |

## Tips for Faster Builds

1. **Use derived data:** Don't clean unless necessary
2. **Disable indexing temporarily:** Xcode > Settings > Locations > Derived Data
3. **Use parallelization:** Xcode > Settings > Build System > New Build System
4. **Optimize imports:** Avoid importing large frameworks when not needed
5. **Use `final` keyword:** Helps Swift compiler optimize

## SwiftUI Previews

One of the biggest advantages of native iOS:

```swift
#Preview {
    ContentView()
}
```

- **Update time:** ~0.5s
- **No full rebuild:** Previews update independently
- **Live interaction:** Click buttons, navigate, test UI

**KMP doesn't have this for iOS** - must rebuild entire framework.

## Requirements

- **macOS:** 13.0+
- **Xcode:** 15.0+
- **Swift:** 5.9+
- **RAM:** 8GB minimum, 16GB recommended

## Troubleshooting

### "Cannot find package"
```bash
# Open project and wait for SPM resolution
open NativeBenchmark.xcodeproj
# File > Packages > Resolve Package Versions
```

### "Simulator not found"
```bash
# List available simulators
xcrun simctl list devices available | grep iPhone

# Use any iPhone simulator
xcodebuild ... -destination 'platform=iOS Simulator,name=iPhone 15'
```

### Very slow first build
```bash
# First build compiles everything, this is normal
# Subsequent builds will be much faster (incremental)
```

### DerivedData issues
```bash
# Clean DerivedData if builds are acting weird
rm -rf ~/Library/Developer/Xcode/DerivedData
```

## Module Details

### CoreModule
- **Purpose:** Shared utilities, no dependencies
- **Contents:** CoreUtils, CoreResult<T>, CoreLogger
- **Lines of code:** ~100

### FeatureAModule
- **Purpose:** User management feature
- **Dependencies:** CoreModule
- **Contents:** User data models, UserCard view
- **Lines of code:** ~150

### FeatureBModule
- **Purpose:** Order management feature
- **Dependencies:** CoreModule, FeatureAModule (diamond)
- **Contents:** Order models, OrderCard view, combined dashboard
- **Lines of code:** ~200

Total: ~450 lines of production code across 3 modules.

## Testing

Run tests for all modules:

```bash
xcodebuild test -project NativeBenchmark.xcodeproj \
                -scheme NativeBenchmark \
                -destination 'platform=iOS Simulator,name=iPhone 15 Pro'
```

Individual module tests:

```bash
swift test --package-path CoreModule
swift test --package-path FeatureAModule
swift test --package-path FeatureBModule
```
