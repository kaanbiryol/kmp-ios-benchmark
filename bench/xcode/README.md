# Xcode Project Manipulation Scripts

Ruby scripts for modifying the Xcode project using the [xcodeproj](https://github.com/CocoaPods/Xcodeproj) gem.

## Prerequisites

```bash
gem install xcodeproj
```

## Scripts

### add_generated_files.rb

Adds generated Swift files to a target's Sources/Generated folder.

```bash
# Add to SharedSwift (default)
ruby bench/xcode/add_generated_files.rb

# Add to specific target
ruby bench/xcode/add_generated_files.rb ModuleASwift ModuleASwift/Sources/Generated
ruby bench/xcode/add_generated_files.rb ModuleBSwift ModuleBSwift/Sources/Generated
ruby bench/xcode/add_generated_files.rb ModuleCSwift ModuleCSwift/Sources/Generated
```

### add_sharedkit_framework.rb

Adds the KMM SharedKit.framework to the project with linking and embedding.

```bash
# Add SharedKit.framework (default)
ruby bench/xcode/add_sharedkit_framework.rb

# Add custom framework name
ruby bench/xcode/add_sharedkit_framework.rb MultiModuleKit
```

### add_multimodule_targets.rb

Creates three Swift framework targets with dependency chain:
- ModuleCSwift (leaf module)
- ModuleBSwift (depends on ModuleCSwift)
- ModuleASwift (depends on ModuleBSwift)

Also links and embeds all three in BenchmarkApp.

```bash
ruby bench/xcode/add_multimodule_targets.rb
```

## Why Ruby?

These scripts use the xcodeproj gem (same library used by CocoaPods and Fastlane) which provides proper APIs for manipulating Xcode project files. This is more robust than regex-based manipulation of the pbxproj format.
