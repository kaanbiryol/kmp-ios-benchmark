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
    
    # Project paths - detect or override (relative to project_dir)
    workspace: str = field(default_factory=lambda: os.environ.get(
        "BENCH_WORKSPACE", "BenchmarkApp.xcworkspace"
    ))
    ios_scheme: str = field(default_factory=lambda: os.environ.get(
        "BENCH_IOS_SCHEME", "BenchmarkApp"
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
        "BENCH_WARMUP_RUNS", "1"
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
    ios_app_toggle_file: str = field(default_factory=lambda: os.environ.get(
        "BENCH_IOS_APP_TOGGLE_FILE", "project/App/Sources/BenchToggle.swift"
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
    
    def detect_workspace(self, repo_root: Path) -> Optional[str]:
        """Auto-detect Xcode workspace if not configured."""
        if self.workspace:
            return self.workspace
        
        project_dir = repo_root / self.project_dir
        
        # Look for .xcworkspace files in project/ (return path relative to project_dir)
        workspaces = list(project_dir.glob("*.xcworkspace"))
        if workspaces:
            return workspaces[0].name
        
        # Look for .xcodeproj files in project/
        projects = list(project_dir.glob("*.xcodeproj"))
        if projects:
            return projects[0].name
        
        return None
    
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
SCENARIOS = {
    # ==========================================================================
    # CLEAN BUILDS (from scratch, no cache)
    # ==========================================================================
    
    "S1": {
        "name": "iOS Clean Build",
        "description": "[CLEAN] Delete DerivedData → build Swift module + app from scratch",
        "type": "swift",
        "clean": True,
        "toggle": None,
    },
    "S2": {
        "name": "KMM Clean Build",
        "description": "[CLEAN] Gradle clean + delete DerivedData → build Kotlin framework + app from scratch",
        "type": "kmm",
        "clean": True,
        "toggle": None,
        "use_xcframework": False,
    },
    
    # ==========================================================================
    # INCREMENTAL BUILDS - Single Module
    # ==========================================================================
    
    "S3": {
        "name": "iOS Incremental (Single Module)",
        "description": "[INCREMENTAL] Change Swift module code → rebuild module + app",
        "type": "swift",
        "clean": False,
        "toggle": "swift_internal",
    },
    "S4": {
        "name": "KMM Incremental (Default)",
        "description": "[INCREMENTAL] Change Kotlin code → rebuild framework (default settings)",
        "type": "kmm",
        "clean": False,
        "toggle": "kotlin_internal",
        "use_xcframework": False,
        "native_incremental": False,  # Baseline: without kotlin.incremental.native
    },
    "S5": {
        "name": "KMM Incremental (Optimized)",
        "description": "[INCREMENTAL] Change Kotlin code → rebuild framework (with kotlin.incremental.native=true)",
        "type": "kmm",
        "clean": False,
        "toggle": "kotlin_internal",
        "use_xcframework": False,
        "native_incremental": True,  # Optimized: with kotlin.incremental.native
    },
    
    # ==========================================================================
    # INCREMENTAL BUILDS - Multi-Module Cascade
    # Tests overhead of cascading rebuilds: ModuleA → ModuleB → ModuleC
    # Changing the leaf (ModuleC) triggers rebuild of entire chain
    # ==========================================================================
    
    "S10": {
        "name": "iOS Incremental (3-Module Cascade)",
        "description": "[INCREMENTAL] Change leaf module → cascade rebuild → app",
        "type": "swift_multimodule",
        "clean": False,
        "toggle": "modulec_swift_internal",
    },
    "S11": {
        "name": "KMM Incremental 3-Module (Default)",
        "description": "[INCREMENTAL] Change leaf module → cascade rebuild (default settings)",
        "type": "kmm_multimodule_separate",
        "clean": False,
        "toggle": "modulec_kotlin_internal",
        "native_incremental": False,
    },
    "S12": {
        "name": "KMM Incremental 3-Module (Optimized)",
        "description": "[INCREMENTAL] Change leaf module → cascade rebuild (with kotlin.incremental.native=true)",
        "type": "kmm_multimodule_separate",
        "clean": False,
        "toggle": "modulec_kotlin_internal",
        "native_incremental": True,
    },
}


def get_scenarios(filter_list: Optional[List[str]] = None) -> dict:
    """Get scenarios, optionally filtered."""
    if not filter_list:
        return SCENARIOS
    
    filtered = {}
    for key in filter_list:
        key_upper = key.upper()
        if key_upper in SCENARIOS:
            filtered[key_upper] = SCENARIOS[key_upper]
        elif key.lower() == "swift":
            # Add all Swift scenarios (single module)
            for k, v in SCENARIOS.items():
                if v["type"] == "swift":
                    filtered[k] = v
        elif key.lower() == "kmm":
            # Add all KMM scenarios (single module)
            for k, v in SCENARIOS.items():
                if v["type"] in ("kmm", "kmm_packaging"):
                    filtered[k] = v
        elif key.lower() == "clean":
            # Add all clean scenarios
            for k, v in SCENARIOS.items():
                if v.get("clean"):
                    filtered[k] = v
        elif key.lower() == "incremental":
            # Add all incremental scenarios
            for k, v in SCENARIOS.items():
                if not v.get("clean"):
                    filtered[k] = v
        elif key.lower() == "multimodule":
            # Add all multi-module scenarios
            for k, v in SCENARIOS.items():
                if "multimodule" in v["type"]:
                    filtered[k] = v
        elif key.lower() == "swift_all":
            # Add all Swift scenarios including multi-module
            for k, v in SCENARIOS.items():
                if v["type"].startswith("swift"):
                    filtered[k] = v
        elif key.lower() == "kmm_all":
            # Add all KMM scenarios including multi-module
            for k, v in SCENARIOS.items():
                if v["type"].startswith("kmm"):
                    filtered[k] = v
    
    return filtered
