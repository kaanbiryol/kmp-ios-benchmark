# Repository Structure Guide

This document explains how to set up the `kmp-ios-benchmark` as a standalone repository.

## File Organization

### Current Location (embedded in Android project)
```
sixt-android/
└── appDS/
    ├── iosApp/
    │   ├── appDS.xcodeproj (existing KMP app)
    │   └── NativeBenchmark/ (our benchmark)
    ├── ios-comparison-benchmark.sh
    ├── kmp-build-benchmark.sh
    └── benchmark-results/
```

### Standalone Repo Structure

```
kmp-ios-benchmark/
├── README.md                      # Main documentation
├── IMPROVEMENTS.md                # Enhancement guide
├── STRUCTURE.md                   # This file
│
├── native/                        # Native iOS implementation
│   ├── NativeBenchmark.xcodeproj
│   ├── NativeBenchmark/
│   │   ├── NativeBenchmarkApp.swift
│   │   └── ContentView.swift
│   ├── CoreModule/
│   │   ├── Package.swift
│   │   ├── Sources/CoreModule/
│   │   └── Tests/CoreModuleTests/
│   ├── FeatureAModule/
│   │   ├── Package.swift
│   │   ├── Sources/FeatureAModule/
│   │   └── Tests/FeatureAModuleTests/
│   └── FeatureBModule/
│       ├── Package.swift
│       ├── Sources/FeatureBModule/
│       └── Tests/FeatureBModuleTests/
│
├── kmp/                           # KMP implementation
│   ├── settings.gradle.kts
│   ├── build.gradle.kts
│   ├── gradle.properties
│   ├── kmp-core/
│   │   ├── build.gradle.kts
│   │   └── src/
│   │       ├── commonMain/kotlin/
│   │       ├── androidMain/kotlin/
│   │       └── iosMain/kotlin/
│   ├── kmp-feature-a/
│   │   ├── build.gradle.kts
│   │   └── src/
│   │       ├── commonMain/kotlin/
│   │       ├── androidMain/kotlin/
│   │       └── iosMain/kotlin/
│   ├── kmp-feature-b/
│   │   ├── build.gradle.kts
│   │   └── src/
│   │       ├── commonMain/kotlin/
│   │       ├── androidMain/kotlin/
│   │       └── iosMain/kotlin/
│   └── app/                       # KMP app target
│       ├── build.gradle.kts
│       └── src/
│           ├── commonMain/kotlin/
│           ├── androidMain/
│           └── iosMain/
│
├── scripts/
│   ├── ios-comparison-benchmark.sh
│   ├── kmp-build-benchmark.sh
│   ├── run-ios.sh
│   └── setup.sh                   # Initial setup script
│
├── results/                       # Gitignored benchmark results
│   ├── comparison_*.txt
│   └── benchmark_*.txt
│
├── .gitignore
└── LICENSE
```

## Migration Steps

### 1. Extract Files from Parent Project

```bash
# Create new repo
mkdir kmp-ios-benchmark
cd kmp-ios-benchmark
git init

# Copy native iOS benchmark
cp -r /path/to/sixt-android/appDS/iosApp/NativeBenchmark ./native/

# Copy KMP modules
mkdir -p kmp
cp -r /path/to/sixt-android/features/kmp-core ./kmp/
cp -r /path/to/sixt-android/features/kmp-feature-a ./kmp/
cp -r /path/to/sixt-android/features/kmp-feature-b ./kmp/

# Copy build configuration
cp /path/to/sixt-android/appDS/build.gradle.kts ./kmp/app/
cp /path/to/sixt-android/settings.gradle.kts ./kmp/
cp /path/to/sixt-android/gradle.properties ./kmp/

# Copy scripts
mkdir scripts
cp /path/to/sixt-android/appDS/ios-comparison-benchmark.sh ./scripts/
cp /path/to/sixt-android/appDS/kmp-build-benchmark.sh ./scripts/
cp /path/to/sixt-android/appDS/run-ios.sh ./scripts/

# Copy documentation
cp /path/to/sixt-android/appDS/KMP_IOS_BENCHMARK_IMPROVEMENTS.md ./IMPROVEMENTS.md
```

### 2. Create Standalone KMP Project

The KMP side needs to be a standalone Gradle project:

**kmp/settings.gradle.kts:**
```kotlin
rootProject.name = "kmp-ios-benchmark"

include(
    ":kmp-core",
    ":kmp-feature-a",
    ":kmp-feature-b",
    ":app"
)
```

**kmp/build.gradle.kts:**
```kotlin
plugins {
    alias(libs.plugins.kotlin.multiplatform) apply false
    alias(libs.plugins.android.application) apply false
    alias(libs.plugins.compose.compiler) apply false
}
```

**kmp/app/build.gradle.kts:** (iOS framework target)
```kotlin
plugins {
    alias(libs.plugins.kotlin.multiplatform)
    alias(libs.plugins.compose.compiler)
}

kotlin {
    iosArm64()
    iosSimulatorArm64()
    
    listOf(iosArm64(), iosSimulatorArm64()).forEach { target ->
        target.binaries.framework {
            baseName = "BenchmarkFramework"
            isStatic = true
        }
    }
    
    sourceSets {
        commonMain.dependencies {
            implementation(project(":kmp-core"))
            implementation(project(":kmp-feature-a"))
            implementation(project(":kmp-feature-b"))
            
            implementation(libs.jetbrains.compose.runtime)
            implementation(libs.jetbrains.compose.foundation)
            implementation(libs.jetbrains.compose.material3)
            implementation(libs.jetbrains.compose.ui)
        }
    }
}
```

### 3. Update Script Paths

**scripts/ios-comparison-benchmark.sh:**
```bash
# Update paths to be relative to repo root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# Native paths
NATIVE_DIR="${REPO_ROOT}/native"
NATIVE_PROJECT="${NATIVE_DIR}/NativeBenchmark.xcodeproj"

# KMP paths  
KMP_DIR="${REPO_ROOT}/kmp"
KMP_CORE_FILE="${KMP_DIR}/kmp-core/src/commonMain/kotlin/..."
```

### 4. Create .gitignore

```gitignore
# Results
results/*.txt
results/*.json
!results/.gitkeep

# Xcode
*.xcuserstate
*.xcworkspace
xcuserdata/
DerivedData/
.DS_Store

# Gradle
.gradle/
build/
**/build/
local.properties

# IDE
.idea/
.vscode/
*.swp
*.swo

# macOS
.DS_Store
```

### 5. Create Setup Script

**scripts/setup.sh:**
```bash
#!/bin/bash

echo "🚀 Setting up KMP iOS Benchmark..."

# Check prerequisites
command -v xcodebuild >/dev/null || { echo "❌ Xcode not found"; exit 1; }
command -v java >/dev/null || { echo "❌ Java not found"; exit 1; }
command -v swift >/dev/null || { echo "❌ Swift not found"; exit 1; }

echo "✅ Prerequisites check passed"

# Open Xcode project to resolve SPM packages
echo "📦 Resolving Swift Package Manager dependencies..."
open native/NativeBenchmark.xcodeproj
echo "⏳ Please wait for SPM resolution in Xcode, then close Xcode and press Enter..."
read

# Build KMP modules once to verify setup
echo "🔨 Building KMP modules..."
cd kmp
./gradlew :kmp-core:build :kmp-feature-a:build :kmp-feature-b:build
cd ..

echo "✅ Setup complete!"
echo ""
echo "Run benchmarks with:"
echo "  ./scripts/ios-comparison-benchmark.sh"
```

### 6. Create README for Each Component

**native/README.md:**
```markdown
# Native iOS Benchmark Implementation

Swift + SwiftUI + SPM implementation for benchmarking.

## Structure
- CoreModule: Leaf module with utility functions
- FeatureAModule: Depends on CoreModule
- FeatureBModule: Depends on both (diamond dependency)
- NativeBenchmark: Main app integrating all modules

## Building
```bash
cd native
xcodebuild -project NativeBenchmark.xcodeproj \
           -scheme NativeBenchmark \
           -destination 'platform=iOS Simulator,name=iPhone 15 Pro' \
           build
```
```

**kmp/README.md:**
```markdown
# KMP Benchmark Implementation

Kotlin Multiplatform + Compose implementation for benchmarking.

## Structure
- kmp-core: Leaf module with utility functions
- kmp-feature-a: Depends on kmp-core
- kmp-feature-b: Depends on both (diamond dependency)
- app: Main app target that builds iOS framework

## Building
```bash
cd kmp
./gradlew :app:linkDebugFrameworkIosSimulatorArm64
```
```

## Publishing

### As GitHub Repository

```bash
git add .
git commit -m "Initial commit: KMP iOS Benchmark"
git remote add origin https://github.com/yourorg/kmp-ios-benchmark.git
git push -u origin main
```

### As Internal Tool

```bash
# Package for distribution
tar -czf kmp-ios-benchmark.tar.gz kmp-ios-benchmark/

# Or create Docker image
docker build -t kmp-ios-benchmark .
```

## Usage in Other Projects

### Quick Clone & Run

```bash
git clone https://github.com/yourorg/kmp-ios-benchmark.git
cd kmp-ios-benchmark
./scripts/setup.sh
./scripts/ios-comparison-benchmark.sh
```

### Integrate Into Existing Project

```bash
# Copy structure
cp -r kmp-ios-benchmark/native your-project/benchmark/native
cp -r kmp-ios-benchmark/scripts your-project/benchmark/scripts

# Adapt paths in scripts
# Update your-project specific module references
```

## Maintenance

- Keep native & KMP implementations in sync
- Update when major Xcode/Kotlin versions release
- Add new scenarios as needed
- Document hardware specs for each benchmark run
