#!/usr/bin/env python3
"""
Configuration management for the iOS/KMM build benchmark harness.
All settings can be overridden via environment variables.
"""

import os
from dataclasses import dataclass, field
from typing import Optional, List
from pathlib import Path


@dataclass
class BenchConfig:
    """Configuration for benchmark runs."""
    
    # Project paths - separate Xcode projects for Swift and KMM (relative to project_dir)
    # Single-module projects
    swift_project: str = field(default_factory=lambda: os.environ.get(
        "BENCH_SWIFT_PROJECT", "BenchmarkAppSwiftSingle.xcodeproj"
    ))
    kmm_project: str = field(default_factory=lambda: os.environ.get(
        "BENCH_KMM_PROJECT", "BenchmarkAppKMM.xcodeproj"
    ))
    swift_scheme: str = field(default_factory=lambda: os.environ.get(
        "BENCH_SWIFT_SCHEME", "BenchmarkAppSwiftSingle"
    ))
    kmm_scheme: str = field(default_factory=lambda: os.environ.get(
        "BENCH_KMM_SCHEME", "BenchmarkAppKMM"
    ))
    # Multi-module projects
    swift_multimodule_project: str = field(default_factory=lambda: os.environ.get(
        "BENCH_SWIFT_MULTIMODULE_PROJECT", "BenchmarkAppSwiftMulti.xcodeproj"
    ))
    swift_multimodule_scheme: str = field(default_factory=lambda: os.environ.get(
        "BENCH_SWIFT_MULTIMODULE_SCHEME", "BenchmarkAppSwiftMulti"
    ))
    kmm_multimodule_project: str = field(default_factory=lambda: os.environ.get(
        "BENCH_KMM_MULTIMODULE_PROJECT", "BenchmarkAppKMMMultiModule.xcodeproj"
    ))
    kmm_multimodule_scheme: str = field(default_factory=lambda: os.environ.get(
        "BENCH_KMM_MULTIMODULE_SCHEME", "BenchmarkAppKMMMultiModule"
    ))
    swift_module_target: str = field(default_factory=lambda: os.environ.get(
        "BENCH_SWIFT_MODULE_TARGET", "SharedSwift"
    ))
    kmm_gradle_module: str = field(default_factory=lambda: os.environ.get(
        "BENCH_KMM_MODULE", ":kmp:shared"
    ))
    kmm_framework_name: str = field(default_factory=lambda: os.environ.get(
        "BENCH_KMM_FRAMEWORK_NAME", "SharedKit"
    ))
    
    # Build configuration
    configuration: str = field(default_factory=lambda: os.environ.get(
        "BENCH_CONFIGURATION", "Debug"
    ))
    destination: str = field(default_factory=lambda: os.environ.get(
        "BENCH_DESTINATION", "platform=iOS Simulator,name=iPhone 16,OS=18.4"
    ))
    derived_data_path: str = field(default_factory=lambda: os.environ.get(
        "BENCH_DERIVED_DATA", "./.derivedDataBench"
    ))
    
    # KMM paths
    kmm_framework_output_path: str = field(default_factory=lambda: os.environ.get(
        "BENCH_KMM_OUTPUT_PATH", "./project/Frameworks"
    ))
    
    # Benchmark settings
    num_trials: int = field(default_factory=lambda: int(os.environ.get(
        "BENCH_NUM_TRIALS", "3"
    )))
    warmup_runs: int = field(default_factory=lambda: int(os.environ.get(
        "BENCH_WARMUP_RUNS", "0"
    )))
    
    # Output paths
    results_dir: str = field(default_factory=lambda: os.environ.get(
        "BENCH_RESULTS_DIR", "./bench/results"
    ))
    
    # Toggle file paths (relative to repo root)
    swift_toggle_file: str = field(default_factory=lambda: os.environ.get(
        "BENCH_SWIFT_TOGGLE_FILE", "project/swift/SharedSwift/Sources/BenchToggle.swift"
    ))
    kotlin_toggle_file: str = field(default_factory=lambda: os.environ.get(
        "BENCH_KOTLIN_TOGGLE_FILE", "project/kmp/shared/src/commonMain/kotlin/com/example/shared/BenchToggle.kt"
    ))
    # App toggle files for Swift and KMM apps (separate directories)
    swift_app_toggle_file: str = field(default_factory=lambda: os.environ.get(
        "BENCH_SWIFT_APP_TOGGLE_FILE", "project/AppSwift/Sources/BenchToggle.swift"
    ))
    kmm_app_toggle_file: str = field(default_factory=lambda: os.environ.get(
        "BENCH_KMM_APP_TOGGLE_FILE", "project/AppKMM/Sources/BenchToggle.swift"
    ))
    
    # Multi-module toggle files (leaf module changes)
    swift_modulec_toggle_file: str = field(default_factory=lambda: os.environ.get(
        "BENCH_SWIFT_MODULEC_TOGGLE_FILE", "project/swift/ModuleCSwift/Sources/BenchToggle.swift"
    ))
    kotlin_modulec_toggle_file: str = field(default_factory=lambda: os.environ.get(
        "BENCH_KOTLIN_MODULEC_TOGGLE_FILE", "project/kmp/moduleC/src/commonMain/kotlin/com/example/modulec/BenchToggle.kt"
    ))
    
    # Gradle settings (relative to project/ directory)
    gradle_wrapper: str = field(default_factory=lambda: os.environ.get(
        "BENCH_GRADLE_WRAPPER", "./gradlew"
    ))
    
    # Project directory (where Xcode and Gradle projects live)
    project_dir: str = field(default_factory=lambda: os.environ.get(
        "BENCH_PROJECT_DIR", "project"
    ))
    
    # Scenario filters
    scenarios_filter: Optional[List[str]] = None
    
    def __post_init__(self):
        """Validate and resolve paths."""
        self.derived_data_path = str(Path(self.derived_data_path).resolve())
        self.results_dir = str(Path(self.results_dir).resolve())
        self.kmm_framework_output_path = str(Path(self.kmm_framework_output_path).resolve())
    
    @classmethod
    def from_env(cls) -> "BenchConfig":
        """Create config from environment variables."""
        return cls()
    
    def get_project_for_scenario(self, scenario_type: str) -> str:
        """Get the appropriate Xcode project for a scenario type."""
        if scenario_type == "swift_multimodule":
            return self.swift_multimodule_project
        elif scenario_type == "swift":
            return self.swift_project
        elif scenario_type in ("kmm_multimodule_separate", "kmm_multimodule_umbrella"):
            return self.kmm_multimodule_project
        else:
            return self.kmm_project
    
    def get_scheme_for_scenario(self, scenario_type: str) -> str:
        """Get the appropriate Xcode scheme for a scenario type."""
        if scenario_type == "swift_multimodule":
            return self.swift_multimodule_scheme
        elif scenario_type == "swift":
            return self.swift_scheme
        elif scenario_type in ("kmm_multimodule_separate", "kmm_multimodule_umbrella"):
            return self.kmm_multimodule_scheme
        else:
            return self.kmm_scheme
    
    def detect_toggle_files(self, repo_root: Path) -> None:
        """Auto-detect toggle files if not configured."""
        # Try to find Swift module toggle file
        if not self.swift_toggle_file:
            candidates = [
                f"project/swift/{self.swift_module_target}/Sources/BenchToggle.swift",
                f"project/swift/Sources/{self.swift_module_target}/BenchToggle.swift",
            ]
            for c in candidates:
                if (repo_root / c).exists():
                    self.swift_toggle_file = c
                    break
        
        # Try to find Kotlin toggle file
        if not self.kotlin_toggle_file:
            module_path = self.kmm_gradle_module.replace(":", "/").lstrip("/")
            candidates = [
                f"project/{module_path}/src/commonMain/kotlin/BenchToggle.kt",
                f"project/{module_path}/src/commonMain/kotlin/com/example/shared/BenchToggle.kt",
                "project/kmp/shared/src/commonMain/kotlin/BenchToggle.kt",
            ]
            for c in candidates:
                if (repo_root / c).exists():
                    self.kotlin_toggle_file = c
                    break


# Scenario definitions - Clean and Incremental for both iOS and KMM
# Naming convention:
#   swift_* = Swift scenarios
#   kmm_* = Kotlin/KMM scenarios (matching types are comparable)
#   _opt suffix = optimized (uses kotlin.incremental.native=true + fast LLVM)
SCENARIOS = {
    # ==========================================================================
    # CLEAN BUILDS (from scratch, no cache)
    # ==========================================================================
    
    "swift_clean": {
        "name": "iOS Clean Build",
        "description": "[CLEAN] Delete DerivedData → build Swift module + app from scratch",
        "type": "swift",
        "clean": True,
        "toggle": None,
    },
    "kmm_clean": {
        "name": "KMM Clean Build",
        "description": "[CLEAN] Gradle clean + delete DerivedData → build Kotlin framework + app from scratch",
        "type": "kmm",
        "clean": True,
        "toggle": None,
        "use_xcframework": False,
        "native_incremental": False,  # Disable incremental for true clean baseline
    },
    
    # ==========================================================================
    # INCREMENTAL BUILDS - Single Module
    # ==========================================================================
    
    "swift_incremental": {
        "name": "iOS Incremental (Single Module)",
        "description": "[INCREMENTAL] Change Swift module code → rebuild module + app",
        "type": "swift",
        "clean": False,
        "toggle": "swift_internal",
    },
    "kmm_incremental": {
        "name": "KMM Incremental (Default)",
        "description": "[INCREMENTAL] Change Kotlin code → rebuild framework (default settings)",
        "type": "kmm",
        "clean": False,
        "toggle": "kotlin_internal",
        "use_xcframework": False,
        "native_incremental": False,  # Baseline: without kotlin.incremental.native
    },
    "kmm_incremental_opt": {
        "name": "KMM Incremental (Optimized)",
        "description": "[INCREMENTAL] Change Kotlin code → rebuild framework (with all optimizations: incremental + fast LLVM)",
        "type": "kmm",
        "clean": False,
        "toggle": "kotlin_internal",
        "use_xcframework": False,
        "native_incremental": True,
        "fast_llvm": True,
    },
    
    # ==========================================================================
    # PUBLIC API CHANGE SCENARIOS
    # Tests the impact of changing public API (forces downstream recompilation)
    # ==========================================================================
    
    "swift_incremental_public": {
        "name": "iOS Incremental (Public API Change)",
        "description": "[INCREMENTAL] Change Swift public API → downstream recompile",
        "type": "swift",
        "clean": False,
        "toggle": "swift_public",
    },
    "kmm_incremental_public": {
        "name": "KMM Incremental (Public API Change)",
        "description": "[INCREMENTAL] Change Kotlin public API → full downstream recompile",
        "type": "kmm",
        "clean": False,
        "toggle": "kotlin_public",
        "use_xcframework": False,
        "native_incremental": True,
    },
    
    # ==========================================================================
    # COLD GRADLE DAEMON SCENARIO
    # Tests build time when Gradle daemon is not warmed up (common in CI)
    # ==========================================================================
    
    "kmm_clean_cold": {
        "name": "KMM Clean Build (Cold Daemon)",
        "description": "[CLEAN] Cold Gradle daemon start → build framework from scratch",
        "type": "kmm",
        "clean": True,
        "toggle": None,
        "use_xcframework": False,
        "cold_daemon": True,
        "native_incremental": False,  # Disable incremental for true clean baseline
    },
    
    # ==========================================================================
    # RELEASE BUILD SCENARIOS
    # Tests release build times (more optimization, longer link times)
    # ==========================================================================
    
    "swift_clean_release": {
        "name": "iOS Clean Build (Release)",
        "description": "[CLEAN] Release mode Swift build",
        "type": "swift",
        "clean": True,
        "toggle": None,
        "release": True,
    },
    "kmm_clean_release": {
        "name": "KMM Clean Build (Release)",
        "description": "[CLEAN] Release mode framework build",
        "type": "kmm",
        "clean": True,
        "toggle": None,
        "use_xcframework": False,
        "release": True,
        "native_incremental": False,  # Disable incremental for true clean baseline
    },
    
    # ==========================================================================
    # INCREMENTAL BUILDS - Multi-Module Cascade
    # Tests overhead of cascading rebuilds: ModuleA → ModuleB → ModuleC
    # Changing the leaf (ModuleC) triggers rebuild of entire chain
    # ==========================================================================
    
    "swift_multimodule": {
        "name": "iOS Incremental (3-Module Cascade)",
        "description": "[INCREMENTAL] Change leaf module → cascade rebuild → app",
        "type": "swift_multimodule",
        "clean": False,
        "toggle": "modulec_swift_public",
    },
    "kmm_multimodule": {
        "name": "KMM Incremental 3-Module (Default)",
        "description": "[INCREMENTAL] Change leaf module → cascade rebuild (default settings)",
        "type": "kmm_multimodule_separate",
        "clean": False,
        "toggle": "modulec_kotlin_public",
        "native_incremental": False,
    },
    "kmm_multimodule_opt": {
        "name": "KMM Incremental 3-Module (Optimized)",
        "description": "[INCREMENTAL] Change leaf module → cascade rebuild (with all optimizations: incremental + fast LLVM)",
        "type": "kmm_multimodule_separate",
        "clean": False,
        "toggle": "modulec_kotlin_public",
        "native_incremental": True,
        "fast_llvm": True,
    },

    # ==========================================================================
    # INTERNAL CHANGE SCENARIOS - Multi-Module (No ABI Breakage)
    # Tests internal changes in leaf module - should NOT cascade to upstream modules
    # Compares apples-to-apples with single-module internal change scenarios
    # ==========================================================================

    "swift_multimodule_internal": {
        "name": "iOS Incremental (3-Module Internal)",
        "description": "[INCREMENTAL] Change leaf module internal → test minimal rebuild",
        "type": "swift_multimodule",
        "clean": False,
        "toggle": "modulec_swift_internal",
    },
    "kmm_multimodule_internal": {
        "name": "KMM Incremental 3-Module (Internal)",
        "description": "[INCREMENTAL] Change leaf module internal → test if cascade avoided",
        "type": "kmm_multimodule_separate",
        "clean": False,
        "toggle": "modulec_kotlin_internal",
        "native_incremental": False,
    },

    # ==========================================================================
    # FULL CASCADE SCENARIOS - Multi-Module (CoreValue Change)
    # Tests true cascade: change CoreValue in C → B rebuilds → A rebuilds
    # ==========================================================================

    "swift_multimodule_cascade": {
        "name": "iOS Incremental (3-Module Full Cascade)",
        "description": "[INCREMENTAL] Change CoreValue in C → forces B and A to rebuild",
        "type": "swift_multimodule",
        "clean": False,
        "toggle": "modulec_swift_cascade",
    },
    "kmm_multimodule_cascade": {
        "name": "KMM Incremental 3-Module (Full Cascade)",
        "description": "[INCREMENTAL] Change CoreValue in C → forces B and A to rebuild",
        "type": "kmm_multimodule_separate",
        "clean": False,
        "toggle": "modulec_kotlin_cascade",
        "native_incremental": False,
    },
}


def get_scenarios(filter_list: Optional[List[str]] = None) -> dict:
    """Get scenarios, optionally filtered.
    
    Scenario IDs use the format:
      swift_* = Swift scenarios
      kmm_* = Kotlin/KMM scenarios
      _opt suffix = optimized (uses kotlin.incremental.native=true + fast LLVM)
    
    Matching types are comparable (e.g., swift_clean vs kmm_clean = clean builds).
    """
    if not filter_list:
        return SCENARIOS
    
    filtered = {}
    for key in filter_list:
        # Scenario IDs are lowercase (swift_clean, kmm_clean, kmm_incremental_opt, etc.)
        key_lower = key.lower()
        if key_lower in SCENARIOS:
            filtered[key_lower] = SCENARIOS[key_lower]
        elif key_lower == "swift":
            # Add all Swift scenarios (single module)
            for k, v in SCENARIOS.items():
                if v["type"] == "swift":
                    filtered[k] = v
        elif key_lower == "kmm":
            # Add all KMM scenarios (single module)
            for k, v in SCENARIOS.items():
                if v["type"] in ("kmm", "kmm_packaging"):
                    filtered[k] = v
        elif key_lower == "clean":
            # Add all clean scenarios
            for k, v in SCENARIOS.items():
                if v.get("clean"):
                    filtered[k] = v
        elif key_lower == "incremental":
            # Add all incremental scenarios
            for k, v in SCENARIOS.items():
                if not v.get("clean"):
                    filtered[k] = v
        elif key_lower == "multimodule":
            # Add all multi-module scenarios
            for k, v in SCENARIOS.items():
                if "multimodule" in v["type"]:
                    filtered[k] = v
        elif key_lower == "swift_all":
            # Add all Swift scenarios including multi-module
            for k, v in SCENARIOS.items():
                if v["type"].startswith("swift"):
                    filtered[k] = v
        elif key_lower == "kmm_all":
            # Add all KMM scenarios including multi-module
            for k, v in SCENARIOS.items():
                if v["type"].startswith("kmm"):
                    filtered[k] = v
    
    return filtered
