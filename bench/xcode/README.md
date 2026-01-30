# Xcode Project Creation Scripts

Ruby scripts for creating Xcode projects using the [xcodeproj](https://github.com/CocoaPods/Xcodeproj) gem.

## Prerequisites

```bash
gem install xcodeproj
```

## Scripts

### Swift Projects

#### create_swift_single_project.rb

Creates `BenchmarkAppSwiftSingle.xcodeproj` for single-module Swift benchmarks:
- SharedSwift framework target (Xcode-native)
- BenchmarkAppSwiftSingle app (imports SharedSwift)
- Automatically includes all Swift sources under `project/swift/SharedSwift/Sources` (including `Generated/`)

```bash
ruby bench/xcode/create_swift_single_project.rb
```

#### create_swift_multi_project.rb

Creates `BenchmarkAppSwiftMulti.xcodeproj` for multi-module Swift benchmarks:
- ModuleCSwift framework (leaf module)
- ModuleBSwift framework (depends on C)
- ModuleASwift framework (depends on B)
- BenchmarkAppSwiftMulti app (imports ModuleASwift)
- Automatically includes all Swift sources under each module's `Sources/` (including `Generated/`)

```bash
ruby bench/xcode/create_swift_multi_project.rb
```

### KMM Projects

#### create_kmm_project.rb

Creates `BenchmarkAppKMM.xcodeproj` for single-module KMM benchmarks:
- Links pre-built SharedKit.framework from Gradle
- BenchmarkAppKMM app (imports SharedKit)

```bash
ruby bench/xcode/create_kmm_project.rb
```

#### create_kmm_multimodule_project.rb

Creates `BenchmarkAppKMMMultiModule.xcodeproj` for multi-module KMM benchmarks:
- Links pre-built ModuleAKit, ModuleBKit, ModuleCKit frameworks
- BenchmarkAppKMMMultiModule app (imports ModuleAKit)

```bash
ruby bench/xcode/create_kmm_multimodule_project.rb
```

## Project Architecture

The benchmark uses **separate Xcode projects** to ensure true apples-to-apples comparison:

| Project | Scenario | Frameworks | App Imports |
|---------|----------|------------|-------------|
| `BenchmarkAppSwiftSingle.xcodeproj` | swift_clean, swift_incremental | SharedSwift | SharedSwift |
| `BenchmarkAppSwiftMulti.xcodeproj` | swift_multimodule | ModuleA/B/C | ModuleASwift |
| `BenchmarkAppKMM.xcodeproj` | kmm_clean, kmm_incremental | SharedKit | SharedKit |
| `BenchmarkAppKMMMultiModule.xcodeproj` | kmm_multimodule | ModuleA/B/CKit | ModuleAKit |

This ensures:
- **Single-module (swift_clean vs kmm_clean, swift_incremental vs kmm_incremental)**: Both build 1 module + app
- **Multi-module (swift_multimodule vs kmm_multimodule)**: Both build 3 modules + app that imports top module

## Why Ruby?

These scripts use the xcodeproj gem (same library used by CocoaPods and Fastlane) which provides proper APIs for manipulating Xcode project files. This is more robust than regex-based manipulation of the pbxproj format.
