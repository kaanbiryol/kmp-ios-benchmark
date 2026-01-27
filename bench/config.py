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
    
    # Project paths - detect or override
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
        "BENCH_KMM_MODULE", ":shared"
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
        "BENCH_KMM_OUTPUT_PATH", "./Frameworks"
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
        "BENCH_RESULTS_DIR", "./bench-results"
    ))
    
    # Toggle file paths (relative to repo root)
    swift_toggle_file: str = field(default_factory=lambda: os.environ.get(
        "BENCH_SWIFT_TOGGLE_FILE", "SharedSwift/Sources/BenchToggle.swift"
    ))
    kotlin_toggle_file: str = field(default_factory=lambda: os.environ.get(
        "BENCH_KOTLIN_TOGGLE_FILE", "shared/src/commonMain/kotlin/com/example/shared/BenchToggle.kt"
    ))
    ios_app_toggle_file: str = field(default_factory=lambda: os.environ.get(
        "BENCH_IOS_APP_TOGGLE_FILE", "App/Sources/BenchToggle.swift"
    ))
    
    # Gradle settings
    gradle_wrapper: str = field(default_factory=lambda: os.environ.get(
        "BENCH_GRADLE_WRAPPER", "./gradlew"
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
        
        # Look for .xcworkspace files
        workspaces = list(repo_root.glob("*.xcworkspace"))
        if workspaces:
            return str(workspaces[0])
        
        # Look for .xcodeproj files
        projects = list(repo_root.glob("*.xcodeproj"))
        if projects:
            return str(projects[0])
        
        return None
    
    def detect_toggle_files(self, repo_root: Path) -> None:
        """Auto-detect toggle files if not configured."""
        # Try to find Swift module toggle file
        if not self.swift_toggle_file:
            candidates = [
                f"{self.swift_module_target}/Sources/BenchToggle.swift",
                f"Sources/{self.swift_module_target}/BenchToggle.swift",
                f"Modules/{self.swift_module_target}/BenchToggle.swift",
            ]
            for c in candidates:
                if (repo_root / c).exists():
                    self.swift_toggle_file = c
                    break
        
        # Try to find Kotlin toggle file
        if not self.kotlin_toggle_file:
            module_path = self.kmm_gradle_module.replace(":", "/").lstrip("/")
            candidates = [
                f"{module_path}/src/commonMain/kotlin/BenchToggle.kt",
                f"{module_path}/src/commonMain/kotlin/com/example/shared/BenchToggle.kt",
                "shared/src/commonMain/kotlin/BenchToggle.kt",
            ]
            for c in candidates:
                if (repo_root / c).exists():
                    self.kotlin_toggle_file = c
                    break


# Scenario definitions - Clean and Incremental for both iOS and KMM
SCENARIOS = {
    # Clean builds (from scratch)
    "S1": {
        "name": "iOS Clean Build",
        "description": "Clean DerivedData → build Swift module + app from scratch",
        "type": "swift",
        "clean": True,
        "toggle": None,
    },
    "S2": {
        "name": "KMM Clean Build",
        "description": "Clean all → build Kotlin framework + app from scratch",
        "type": "kmm",
        "clean": True,
        "toggle": None,
        "use_xcframework": False,
    },
    
    # Incremental builds (code change)
    "S3": {
        "name": "iOS Module Change",
        "description": "Update Swift module → use in app → build app",
        "type": "swift",
        "clean": False,
        "toggle": "swift_internal",
    },
    "S4": {
        "name": "KMM Module Change",
        "description": "Update Kotlin code → build framework → use in app → build app",
        "type": "kmm",
        "clean": False,
        "toggle": "kotlin_internal",
        "use_xcframework": False,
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
            # Add all Swift scenarios
            for k, v in SCENARIOS.items():
                if v["type"] == "swift":
                    filtered[k] = v
        elif key.lower() == "kmm":
            # Add all KMM scenarios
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
    
    return filtered
