# KMP Benchmark Implementation

Kotlin Multiplatform implementation using Compose Multiplatform for iOS benchmarking.

## Structure

```
kmp/
├── kmp-core/           # Leaf module with utility functions
├── kmp-feature-a/      # Depends on kmp-core
├── kmp-feature-b/      # Depends on both (diamond dependency)
└── app/                # Framework target that exports all modules
```

## Building

### iOS Simulator (Apple Silicon)
```bash
./gradlew :app:linkDebugFrameworkIosSimulatorArm64
```

### iOS Device
```bash
./gradlew :app:linkDebugFrameworkIosArm64
```

## Module Dependencies

```
app (framework export)
├── kmp-feature-b
│   ├── kmp-feature-a
│   │   └── kmp-core
│   └── kmp-core (diamond dependency)
```

## What Gets Compiled

When you run the build:
1. Kotlin code is compiled to Kotlin/Native IR
2. IR is optimized and linked
3. Native code is generated for target architecture
4. Framework is packaged with all dependencies

**Key Issue:** Any change to ANY module requires rebuilding the ENTIRE framework.

## Framework Output

- **Location:** `app/build/bin/iosSimulatorArm64/debugFramework/BenchmarkFramework.framework`
- **Size:** ~400MB (debug build with all symbols)
- **Contents:** All modules bundled into single framework

## Benchmarking

To measure build times:

```bash
# Clean build
./gradlew clean
time ./gradlew :app:linkDebugFrameworkIosSimulatorArm64

# Incremental (touch a file)
echo "// test" >> kmp-core/src/commonMain/kotlin/CoreUtils.kt
time ./gradlew :app:linkDebugFrameworkIosSimulatorArm64
```

## Known Issues

1. **No incremental compilation** - Framework is rebuilt entirely for any change
2. **Large memory usage** - Can require 8-16GB RAM during linking
3. **Slow on CI** - Full builds take significantly longer than native
4. **Cache limitations** - Gradle build cache helps but framework linking can't be cached

## Comparison to Native iOS

| Aspect | Native iOS (SPM) | KMP |
|--------|-----------------|-----|
| **Incremental builds** | ✅ Per-module | ❌ Full framework |
| **Build time (clean)** | ~6s | ~11s |
| **Build time (incremental)** | ~2s | ~10s |
| **Memory usage** | 4-8 GB | 8-16 GB |
| **Output size** | Modular | Monolithic |

## Tips for Faster Builds

1. **Use build cache:** `--build-cache` (already enabled in benchmark)
2. **Increase memory:** Set `org.gradle.jvmargs=-Xmx8g` in gradle.properties
3. **Use Gradle daemon:** Don't use `--no-daemon` in development
4. **Disable optimization:** Use debug builds (release builds are much slower)
5. **Parallel builds:** `org.gradle.parallel=true` (already enabled)

## Requirements

- **macOS:** 13.0+
- **Xcode:** 15.0+
- **JDK:** 17+
- **Gradle:** 8.0+
- **Kotlin:** 2.0.0+
- **RAM:** 16GB minimum, 32GB recommended

## Troubleshooting

### "Out of memory" during build
```bash
# Increase Gradle memory
echo "org.gradle.jvmargs=-Xmx8g" >> gradle.properties
```

### "Framework not found"
```bash
# Check build output
ls -la app/build/bin/iosSimulatorArm64/debugFramework/
```

### Very slow builds
```bash
# Check Gradle daemon status
./gradlew --status

# Stop and restart daemon
./gradlew --stop
./gradlew :app:linkDebugFrameworkIosSimulatorArm64
```
