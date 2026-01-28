#!/usr/bin/env python3
"""
iOS/KMM Build Benchmark Harness

Automated, repeatable build-time benchmark comparing:
A) Swift-only modular setup
B) KMM setup (Kotlin shared module compiled to iOS framework)

Usage:
    python bench/run_bench.py                        # Run all scenarios
    python bench/run_bench.py --scenarios s1,k2_opt  # Run specific scenarios
    python bench/run_bench.py --scenarios kmm        # Run KMM scenarios only
    python bench/run_bench.py --trials 5             # Custom trial count
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple

# Add bench directory to path
BENCH_DIR = Path(__file__).parent.resolve()
sys.path.insert(0, str(BENCH_DIR))

from config import BenchConfig, get_scenarios, SCENARIOS
from toggles import ToggleManager, ToggleType
from metrics import (
    TrialMetrics,
    XcodeBuildMetrics,
    GradleBuildMetrics,
    parse_xcodebuild_output,
    parse_gradle_output,
    get_environment_info,
    calculate_statistics,
)


class BenchmarkRunner:
    """Main benchmark runner class."""
    
    def __init__(self, config: BenchConfig, repo_root: Path):
        self.config = config
        self.repo_root = repo_root
        self.project_dir = repo_root / config.project_dir  # Where Xcode/Gradle projects live
        self.toggle_manager = ToggleManager(repo_root)
        self.results_dir = Path(config.results_dir)
        self.raw_logs_dir: Optional[Path] = None
        self.all_results: Dict[str, List[TrialMetrics]] = {}
        self.environment_info: Dict[str, Any] = {}
        
        # Gradle task cache
        self._gradle_tasks_cache: Optional[List[str]] = None
        self._detected_framework_task: Optional[str] = None
        self._detected_xcframework_task: Optional[str] = None
    
    def setup(self) -> bool:
        """Initialize benchmark environment."""
        print("=" * 60)
        print("iOS/KMM Build Benchmark Harness")
        print("=" * 60)
        
        # Create results directories
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.raw_logs_dir = self.results_dir / "raw" / timestamp
        self.raw_logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Collect environment info
        print("\nCollecting environment information...")
        self.environment_info = get_environment_info()
        print(f"  Xcode: {self.environment_info.get('xcode_version', 'unknown')}")
        print(f"  macOS: {self.environment_info.get('macos_version', 'unknown')}")
        print(f"  CPU: {self.environment_info.get('cpu_model', 'unknown')}")
        print(f"  Git: {self.environment_info.get('git_commit', 'unknown')[:8]}...")
        
        # Detect workspace if needed
        if not self.config.workspace:
            detected = self.config.detect_workspace(self.repo_root)
            if detected:
                self.config.workspace = detected
                print(f"  Detected workspace: {detected}")
            else:
                print("  Warning: No Xcode workspace/project detected")
        
        # Detect Gradle tasks and warm up daemon
        if self._has_gradle():
            self._detect_gradle_tasks()
            self._warmup_gradle_daemon()
        
        # Create framework output directory
        Path(self.config.kmm_framework_output_path).mkdir(parents=True, exist_ok=True)
        
        print(f"\nResults will be saved to: {self.results_dir}")
        return True
    
    def _warmup_gradle_daemon(self) -> None:
        """Warm up the Gradle daemon before benchmarking."""
        print("\nWarming up Gradle daemon...")
        try:
            # Run a simple task to ensure daemon is started and JIT-compiled
            result = subprocess.run(
                [self.config.gradle_wrapper, "help", "--quiet"],
                cwd=self.project_dir,
                capture_output=True,
                text=True,
                timeout=120
            )
            if result.returncode == 0:
                print("  Gradle daemon is ready")
            else:
                print("  Warning: Gradle daemon warmup had issues")
        except Exception as e:
            print(f"  Warning: Could not warm up Gradle daemon: {e}")
    
    def _has_gradle(self) -> bool:
        """Check if Gradle wrapper exists."""
        gradlew = (self.project_dir / self.config.gradle_wrapper).resolve()
        return gradlew.exists()
    
    def _detect_gradle_tasks(self) -> None:
        """Detect available Gradle tasks for KMM builds."""
        print("\nDetecting Gradle tasks...")
        
        try:
            result = subprocess.run(
                [self.config.gradle_wrapper, f"{self.config.kmm_gradle_module}:tasks", "--all"],
                cwd=self.project_dir,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode == 0:
                self._gradle_tasks_cache = result.stdout.split('\n')
                
                # Find framework link task
                framework_patterns = [
                    f"linkDebugFrameworkIosSimulatorArm64",
                    f"linkDebugFrameworkIosArm64",
                    f"link{self.config.kmm_framework_name}DebugFrameworkIosSimulatorArm64",
                ]
                for pattern in framework_patterns:
                    if any(pattern in line for line in self._gradle_tasks_cache):
                        self._detected_framework_task = f"{self.config.kmm_gradle_module}:{pattern}"
                        print(f"  Framework task: {self._detected_framework_task}")
                        break
                
                # Find XCFramework task
                xcframework_patterns = [
                    f"assemble{self.config.kmm_framework_name}XCFramework",
                    f"assembleXCFramework",
                    f"assemble{self.config.kmm_framework_name}ReleaseXCFramework",
                ]
                for pattern in xcframework_patterns:
                    if any(pattern in line for line in self._gradle_tasks_cache):
                        self._detected_xcframework_task = f"{self.config.kmm_gradle_module}:{pattern}"
                        print(f"  XCFramework task: {self._detected_xcframework_task}")
                        break
                
                # Fallback defaults
                if not self._detected_framework_task:
                    self._detected_framework_task = f"{self.config.kmm_gradle_module}:linkDebugFrameworkIosSimulatorArm64"
                    print(f"  Framework task (default): {self._detected_framework_task}")
                
                if not self._detected_xcframework_task:
                    self._detected_xcframework_task = f"{self.config.kmm_gradle_module}:assemble{self.config.kmm_framework_name}XCFramework"
                    print(f"  XCFramework task (default): {self._detected_xcframework_task}")
        
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as e:
            print(f"  Warning: Could not detect Gradle tasks: {e}")
            self._detected_framework_task = f"{self.config.kmm_gradle_module}:linkDebugFrameworkIosSimulatorArm64"
            self._detected_xcframework_task = f"{self.config.kmm_gradle_module}:assemble{self.config.kmm_framework_name}XCFramework"
    
    def clean_derived_data(self) -> None:
        """Clean the DerivedData directory."""
        derived_data = Path(self.config.derived_data_path)
        if derived_data.exists():
            shutil.rmtree(derived_data)
        derived_data.mkdir(parents=True, exist_ok=True)
    
    def clean_gradle(self) -> Tuple[bool, float, str]:
        """Run Gradle clean."""
        start = time.perf_counter()
        
        try:
            result = subprocess.run(
                [self.config.gradle_wrapper, "clean"],
                cwd=self.project_dir,
                capture_output=True,
                text=True,
                timeout=300
            )
            elapsed = time.perf_counter() - start
            return result.returncode == 0, elapsed, result.stdout + result.stderr
        except Exception as e:
            elapsed = time.perf_counter() - start
            return False, elapsed, str(e)
    
    def build_xcode(self, log_path: Path) -> Tuple[bool, float, XcodeBuildMetrics]:
        """Run xcodebuild and capture metrics."""
        start = time.perf_counter()
        
        # Determine if using workspace or project
        workspace_arg = []
        if self.config.workspace.endswith(".xcworkspace"):
            workspace_arg = ["-workspace", self.config.workspace]
        elif self.config.workspace.endswith(".xcodeproj"):
            workspace_arg = ["-project", self.config.workspace]
        
        cmd = [
            "xcodebuild",
            *workspace_arg,
            "-scheme", self.config.ios_scheme,
            "-configuration", self.config.configuration,
            "-derivedDataPath", self.config.derived_data_path,
            "-destination", self.config.destination,
            "build",
        ]
        
        try:
            result = subprocess.run(
                cmd,
                cwd=self.project_dir,
                capture_output=True,
                text=True,
                timeout=1800  # 30 minutes max
            )
            elapsed = time.perf_counter() - start
            
            # Save log
            log_content = f"Command: {' '.join(cmd)}\n\n{result.stdout}\n\n{result.stderr}"
            log_path.write_text(log_content)
            
            # Parse metrics
            metrics = parse_xcodebuild_output(result.stdout + result.stderr, elapsed)
            
            return result.returncode == 0, elapsed, metrics
        
        except subprocess.TimeoutExpired:
            elapsed = time.perf_counter() - start
            metrics = XcodeBuildMetrics(total_wall_time_seconds=elapsed)
            return False, elapsed, metrics
        except Exception as e:
            elapsed = time.perf_counter() - start
            metrics = XcodeBuildMetrics(total_wall_time_seconds=elapsed)
            log_path.write_text(f"Error: {e}")
            return False, elapsed, metrics
    
    def build_gradle_framework(self, log_path: Path, clean: bool = False) -> Tuple[bool, float, GradleBuildMetrics]:
        """Build KMM framework with Gradle."""
        start = time.perf_counter()
        
        task = self._detected_framework_task or f"{self.config.kmm_gradle_module}:linkDebugFrameworkIosSimulatorArm64"
        
        cmd = [self.config.gradle_wrapper]
        if clean:
            cmd.append("clean")
        cmd.append(task)
        
        try:
            result = subprocess.run(
                cmd,
                cwd=self.project_dir,
                capture_output=True,
                text=True,
                timeout=1800
            )
            elapsed = time.perf_counter() - start
            
            # Save log
            log_content = f"Command: {' '.join(cmd)}\n\n{result.stdout}\n\n{result.stderr}"
            log_path.write_text(log_content)
            
            # Parse metrics
            metrics = parse_gradle_output(result.stdout + result.stderr, elapsed)
            
            return result.returncode == 0, elapsed, metrics
        
        except Exception as e:
            elapsed = time.perf_counter() - start
            metrics = GradleBuildMetrics(total_wall_time_seconds=elapsed)
            log_path.write_text(f"Error: {e}")
            return False, elapsed, metrics
    
    def build_gradle_xcframework(self, log_path: Path) -> Tuple[bool, float, GradleBuildMetrics]:
        """Build full XCFramework with Gradle."""
        start = time.perf_counter()
        
        task = self._detected_xcframework_task or f"{self.config.kmm_gradle_module}:assemble{self.config.kmm_framework_name}XCFramework"
        
        cmd = [self.config.gradle_wrapper, task]
        
        try:
            result = subprocess.run(
                cmd,
                cwd=self.project_dir,
                capture_output=True,
                text=True,
                timeout=1800
            )
            elapsed = time.perf_counter() - start
            
            log_content = f"Command: {' '.join(cmd)}\n\n{result.stdout}\n\n{result.stderr}"
            log_path.write_text(log_content)
            
            metrics = parse_gradle_output(result.stdout + result.stderr, elapsed)
            
            return result.returncode == 0, elapsed, metrics
        
        except Exception as e:
            elapsed = time.perf_counter() - start
            metrics = GradleBuildMetrics(total_wall_time_seconds=elapsed)
            log_path.write_text(f"Error: {e}")
            return False, elapsed, metrics
    
    def _sync_framework(self, source: Path, dest: Path) -> bool:
        """Sync framework using rsync to preserve timestamps and avoid unnecessary copies."""
        try:
            # Use rsync to only copy changed files, preserving timestamps
            # This prevents Xcode from re-embedding/re-signing unchanged frameworks
            result = subprocess.run(
                ["rsync", "-a", "--delete", f"{source}/", f"{dest}/"],
                capture_output=True,
                text=True,
                timeout=60
            )
            return result.returncode == 0
        except Exception:
            # Fallback to copytree if rsync fails
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(source, dest)
            return True
    
    def copy_framework_to_expected_location(self) -> Tuple[bool, float]:
        """Copy the built KMM framework to where iOS project expects it."""
        start = time.perf_counter()
        
        # Common output paths for KMM framework
        module_path = self.config.kmm_gradle_module.replace(":", "/").lstrip("/")
        possible_sources = [
            self.repo_root / "project" / module_path / "build" / "bin" / "iosSimulatorArm64" / "debugFramework" / f"{self.config.kmm_framework_name}.framework",
            self.repo_root / "project" / module_path / "build" / "bin" / "iosArm64" / "debugFramework" / f"{self.config.kmm_framework_name}.framework",
            self.repo_root / "project" / module_path / "build" / "xcode-frameworks" / f"{self.config.kmm_framework_name}.framework",
        ]
        
        dest = Path(self.config.kmm_framework_output_path) / f"{self.config.kmm_framework_name}.framework"
        dest.parent.mkdir(parents=True, exist_ok=True)
        
        for source in possible_sources:
            if source.exists():
                success = self._sync_framework(source, dest)
                elapsed = time.perf_counter() - start
                return success, elapsed
        
        elapsed = time.perf_counter() - start
        return False, elapsed
    
    def apply_toggle(self, toggle_name: str) -> bool:
        """Apply a code toggle for incremental build testing."""
        toggle_map = {
            "swift_internal": (ToggleType.SWIFT_INTERNAL, self.config.swift_toggle_file),
            "swift_public": (ToggleType.SWIFT_PUBLIC, self.config.swift_toggle_file),
            "kotlin_internal": (ToggleType.KOTLIN_INTERNAL, self.config.kotlin_toggle_file),
            "kotlin_public": (ToggleType.KOTLIN_PUBLIC, self.config.kotlin_toggle_file),
            "ios_app": (ToggleType.IOS_APP, self.config.ios_app_toggle_file),
            # Multi-module toggles (leaf module changes - internal only, dependents don't recompile)
            "modulec_swift_internal": (ToggleType.MODULEC_SWIFT_INTERNAL, self.config.swift_modulec_toggle_file),
            "modulec_kotlin_internal": (ToggleType.MODULEC_KOTLIN_INTERNAL, self.config.kotlin_modulec_toggle_file),
            # Multi-module toggles (public API changes - FORCES cascade recompile of all dependents)
            "modulec_swift_public": (ToggleType.MODULEC_SWIFT_PUBLIC, self.config.swift_modulec_toggle_file),
            "modulec_kotlin_public": (ToggleType.MODULEC_KOTLIN_PUBLIC, self.config.kotlin_modulec_toggle_file),
        }
        
        if toggle_name not in toggle_map:
            print(f"  Warning: Unknown toggle: {toggle_name}")
            return False
        
        toggle_type, file_path = toggle_map[toggle_name]
        if not file_path:
            print(f"  Warning: No file configured for toggle: {toggle_name}")
            return False
        
        return self.toggle_manager.apply_toggle(toggle_type, file_path, to_state="B")
    
    def restore_toggles(self) -> None:
        """Restore all code files to original state."""
        self.toggle_manager.restore_all()
        
        # Also try git restore for safety
        files_to_restore = [
            self.config.swift_toggle_file,
            self.config.kotlin_toggle_file,
            self.config.ios_app_toggle_file,
            self.config.swift_modulec_toggle_file,
            self.config.kotlin_modulec_toggle_file,
        ]
        files_to_restore = [f for f in files_to_restore if f]
        
        if files_to_restore:
            self.toggle_manager.restore_via_git(files_to_restore)
    
    def set_native_incremental(self, enabled: bool) -> None:
        """Enable or disable kotlin.incremental.native in gradle.properties."""
        gradle_props = self.project_dir / "gradle.properties"
        if not gradle_props.exists():
            return
        
        content = gradle_props.read_text()
        prop_line = "kotlin.incremental.native="
        new_value = "true" if enabled else "false"
        
        if prop_line in content:
            # Replace existing value
            import re
            content = re.sub(
                r'kotlin\.incremental\.native=\w+',
                f'kotlin.incremental.native={new_value}',
                content
            )
        else:
            # Add the property
            content += f"\n# Native incremental compilation\nkotlin.incremental.native={new_value}\n"
        
        gradle_props.write_text(content)
        print(f"    Set kotlin.incremental.native={new_value}")
    
    def set_fast_llvm(self, enabled: bool) -> None:
        """Enable or disable fast LLVM mode (skip optimization passes) in gradle.properties."""
        gradle_props = self.project_dir / "gradle.properties"
        if not gradle_props.exists():
            return
        
        content = gradle_props.read_text()
        prop_line = "kotlin.native.llvm.fast="
        new_value = "true" if enabled else "false"
        
        if prop_line in content:
            # Replace existing value
            import re
            content = re.sub(
                r'kotlin\.native\.llvm\.fast=\w+',
                f'kotlin.native.llvm.fast={new_value}',
                content
            )
        else:
            # Add the property
            content += f"\n# Fast LLVM mode (skip optimization passes for faster debug builds)\nkotlin.native.llvm.fast={new_value}\n"
        
        gradle_props.write_text(content)
        print(f"    Set kotlin.native.llvm.fast={new_value}")
    
    def run_scenario(self, scenario_id: str, scenario: Dict[str, Any]) -> List[TrialMetrics]:
        """Run a single benchmark scenario for N trials."""
        print(f"\n{'='*60}")
        print(f"Scenario {scenario_id}: {scenario['name']}")
        print(f"  {scenario['description']}")
        print(f"  Type: {scenario['type']}, Clean: {scenario.get('clean', False)}")
        if "native_incremental" in scenario:
            print(f"  Native Incremental: {scenario['native_incremental']}")
        if scenario.get("fast_llvm"):
            print(f"  Fast LLVM: {scenario['fast_llvm']}")
        print(f"{'='*60}")
        
        # Configure native incremental setting for KMM scenarios
        if "native_incremental" in scenario and scenario["type"].startswith("kmm"):
            self.set_native_incremental(scenario["native_incremental"])
        
        # Configure fast LLVM setting for KMM scenarios
        if scenario["type"].startswith("kmm"):
            self.set_fast_llvm(scenario.get("fast_llvm", False))
        
        trials: List[TrialMetrics] = []
        total_runs = self.config.warmup_runs + self.config.num_trials
        
        for run_idx in range(total_runs):
            is_warmup = run_idx < self.config.warmup_runs
            trial_num = 0 if is_warmup else (run_idx - self.config.warmup_runs + 1)
            
            run_label = "Warmup" if is_warmup else f"Trial {trial_num}/{self.config.num_trials}"
            print(f"\n  [{run_label}]")
            
            # Prepare the build state
            if scenario.get("clean"):
                print("    Cleaning DerivedData...", end=" ", flush=True)
                self.clean_derived_data()
                print("done")
                
                kmm_types = ("kmm", "kmm_packaging", "kmm_multimodule_umbrella", "kmm_multimodule_separate")
                if scenario["type"] in kmm_types and not scenario.get("skip_gradle"):
                    print("    Cleaning Gradle...", end=" ", flush=True)
                    success, clean_time, _ = self.clean_gradle()
                    print(f"done ({clean_time:.1f}s)")
            
            # Apply toggle if needed (for incremental builds)
            if scenario.get("toggle") and not scenario.get("clean"):
                # IMPORTANT: We must build state A first, THEN apply toggle to state B
                # This ensures the build cache has state A, and we measure the A→B transition
                print("    Building base state (A) first...")
                self._build_base_state(scenario)
                
                # Apply the toggle to change from A to B
                print(f"    Applying toggle: {scenario['toggle']}...", end=" ", flush=True)
                success = self.apply_toggle(scenario["toggle"])
                if success:
                    print("done")
                else:
                    print("WARNING: toggle may not have changed the file!")
            
            # Run the actual build
            timestamp = datetime.now().isoformat()
            trial = TrialMetrics(
                trial_number=trial_num,
                scenario_id=scenario_id,
                timestamp=timestamp,
            )
            
            log_prefix = f"{scenario_id}_{'warmup' if is_warmup else f'trial{trial_num}'}"
            
            try:
                if scenario["type"] == "swift":
                    trial = self._run_swift_build(trial, log_prefix)
                elif scenario["type"] == "swift_multimodule":
                    trial = self._run_swift_build(trial, log_prefix)  # Same as swift - Xcode handles deps
                elif scenario["type"] == "kmm":
                    trial = self._run_kmm_build(trial, log_prefix, scenario)
                elif scenario["type"] == "kmm_packaging":
                    trial = self._run_kmm_packaging(trial, log_prefix)
                elif scenario["type"] == "kmm_multimodule_umbrella":
                    trial = self._run_kmm_multimodule_umbrella(trial, log_prefix)
                elif scenario["type"] == "kmm_multimodule_separate":
                    trial = self._run_kmm_multimodule_separate(trial, log_prefix)
                
                status = "SUCCESS" if trial.success else "FAILED"
                print(f"    Result: {status} in {trial.total_wall_time_seconds:.2f}s")
                
            except Exception as e:
                trial.success = False
                trial.error_message = str(e)
                print(f"    Error: {e}")
            
            # Restore toggle state after each run
            if scenario.get("toggle"):
                self.toggle_manager.restore_all()
            
            # Only record non-warmup trials
            if not is_warmup:
                trials.append(trial)
        
        return trials
    
    def _build_base_state(self, scenario: Dict[str, Any]) -> None:
        """Build the base state before applying toggles."""
        if scenario["type"] in ("swift", "swift_multimodule"):
            log_path = self.raw_logs_dir / "base_swift.log"
            self.build_xcode(log_path)
        elif scenario["type"] == "kmm":
            if not scenario.get("skip_gradle"):
                gradle_log = self.raw_logs_dir / "base_gradle.log"
                if scenario.get("use_xcframework"):
                    self.build_gradle_xcframework(gradle_log)
                else:
                    self.build_gradle_framework(gradle_log)
                    self.copy_framework_to_expected_location()
            xcode_log = self.raw_logs_dir / "base_xcode.log"
            self.build_xcode(xcode_log)
        elif scenario["type"] == "kmm_multimodule_umbrella":
            gradle_log = self.raw_logs_dir / "base_gradle_umbrella.log"
            self._build_multimodule_umbrella(gradle_log)
            self._copy_multimodule_umbrella_framework()
            xcode_log = self.raw_logs_dir / "base_xcode.log"
            self.build_xcode(xcode_log)
        elif scenario["type"] == "kmm_multimodule_separate":
            gradle_log = self.raw_logs_dir / "base_gradle_separate.log"
            self._build_multimodule_separate(gradle_log)
            self._copy_multimodule_separate_frameworks()
            xcode_log = self.raw_logs_dir / "base_xcode.log"
            self.build_xcode(xcode_log)
    
    def _run_swift_build(self, trial: TrialMetrics, log_prefix: str) -> TrialMetrics:
        """Run Swift-only build scenario."""
        log_path = self.raw_logs_dir / f"{log_prefix}_xcode.log"
        
        print("    Building with xcodebuild...", end=" ", flush=True)
        success, elapsed, metrics = self.build_xcode(log_path)
        print(f"done ({elapsed:.1f}s)")
        
        trial.xcode_time_seconds = elapsed
        trial.total_wall_time_seconds = elapsed
        trial.xcode_metrics = metrics
        trial.success = success
        
        return trial
    
    def _run_kmm_build(self, trial: TrialMetrics, log_prefix: str, scenario: Dict[str, Any]) -> TrialMetrics:
        """Run KMM build scenario."""
        total_start = time.perf_counter()
        
        # Gradle build (if needed)
        if not scenario.get("skip_gradle"):
            gradle_log = self.raw_logs_dir / f"{log_prefix}_gradle.log"
            
            # Use XCFramework if specified, otherwise single-arch framework
            if scenario.get("use_xcframework"):
                print("    Building XCFramework...", end=" ", flush=True)
                gradle_success, gradle_time, gradle_metrics = self.build_gradle_xcframework(gradle_log)
            else:
                print("    Building KMM framework...", end=" ", flush=True)
                gradle_success, gradle_time, gradle_metrics = self.build_gradle_framework(
                    gradle_log, clean=scenario.get("clean", False)
                )
            print(f"done ({gradle_time:.1f}s)")
            
            trial.gradle_time_seconds = gradle_time
            trial.gradle_metrics = gradle_metrics
            
            if not gradle_success:
                trial.success = False
                trial.error_message = "Gradle build failed"
                trial.total_wall_time_seconds = time.perf_counter() - total_start
                return trial
            
            # Copy framework (only needed for non-XCFramework builds)
            if not scenario.get("use_xcframework"):
                print("    Copying framework...", end=" ", flush=True)
                copy_success, copy_time = self.copy_framework_to_expected_location()
                print(f"done ({copy_time:.2f}s)")
                trial.framework_copy_time_seconds = copy_time
        
        # Xcode build
        xcode_log = self.raw_logs_dir / f"{log_prefix}_xcode.log"
        print("    Building with xcodebuild...", end=" ", flush=True)
        xcode_success, xcode_time, xcode_metrics = self.build_xcode(xcode_log)
        print(f"done ({xcode_time:.1f}s)")
        
        trial.xcode_time_seconds = xcode_time
        trial.xcode_metrics = xcode_metrics
        trial.total_wall_time_seconds = time.perf_counter() - total_start
        trial.success = xcode_success
        
        return trial
    
    def _run_kmm_packaging(self, trial: TrialMetrics, log_prefix: str) -> TrialMetrics:
        """Run KMM XCFramework packaging scenario."""
        log_path = self.raw_logs_dir / f"{log_prefix}_gradle.log"
        
        print("    Building XCFramework...", end=" ", flush=True)
        success, elapsed, metrics = self.build_gradle_xcframework(log_path)
        print(f"done ({elapsed:.1f}s)")
        
        trial.gradle_time_seconds = elapsed
        trial.total_wall_time_seconds = elapsed
        trial.gradle_metrics = metrics
        trial.success = success
        
        return trial
    
    # =========================================================================
    # Multi-Module KMM Build Methods
    # =========================================================================
    
    def _build_multimodule_umbrella(self, log_path: Path) -> Tuple[bool, float, GradleBuildMetrics]:
        """Build the umbrella MultiModuleKit framework containing all modules."""
        start = time.perf_counter()
        
        cmd = [
            self.config.gradle_wrapper,
            ":kmp:moduleA:linkMultiModuleKitDebugFrameworkIosSimulatorArm64"
        ]
        
        try:
            result = subprocess.run(
                cmd,
                cwd=self.project_dir,
                capture_output=True,
                text=True,
                timeout=1800
            )
            elapsed = time.perf_counter() - start
            
            log_content = f"Command: {' '.join(cmd)}\n\n{result.stdout}\n\n{result.stderr}"
            log_path.write_text(log_content)
            
            metrics = parse_gradle_output(result.stdout + result.stderr, elapsed)
            
            return result.returncode == 0, elapsed, metrics
        
        except Exception as e:
            elapsed = time.perf_counter() - start
            metrics = GradleBuildMetrics(total_wall_time_seconds=elapsed)
            log_path.write_text(f"Error: {e}")
            return False, elapsed, metrics
    
    def _build_multimodule_separate(self, log_path: Path) -> Tuple[bool, float, GradleBuildMetrics]:
        """Build all three separate module frameworks."""
        start = time.perf_counter()
        
        # Build all three modules - Gradle will handle the dependency order
        cmd = [
            self.config.gradle_wrapper,
            ":kmp:moduleC:linkDebugFrameworkIosSimulatorArm64",
            ":kmp:moduleB:linkDebugFrameworkIosSimulatorArm64",
            ":kmp:moduleA:linkModuleAKitDebugFrameworkIosSimulatorArm64"
        ]
        
        try:
            result = subprocess.run(
                cmd,
                cwd=self.project_dir,
                capture_output=True,
                text=True,
                timeout=1800
            )
            elapsed = time.perf_counter() - start
            
            log_content = f"Command: {' '.join(cmd)}\n\n{result.stdout}\n\n{result.stderr}"
            log_path.write_text(log_content)
            
            metrics = parse_gradle_output(result.stdout + result.stderr, elapsed)
            
            return result.returncode == 0, elapsed, metrics
        
        except Exception as e:
            elapsed = time.perf_counter() - start
            metrics = GradleBuildMetrics(total_wall_time_seconds=elapsed)
            log_path.write_text(f"Error: {e}")
            return False, elapsed, metrics
    
    def _copy_multimodule_umbrella_framework(self) -> Tuple[bool, float]:
        """Copy the umbrella MultiModuleKit framework to the expected location using rsync."""
        start = time.perf_counter()
        
        source = self.repo_root / "project" / "kmp" / "moduleA" / "build" / "bin" / "iosSimulatorArm64" / "MultiModuleKitDebugFramework" / "MultiModuleKit.framework"
        dest = Path(self.config.kmm_framework_output_path) / "MultiModuleKit.framework"
        dest.parent.mkdir(parents=True, exist_ok=True)
        
        if source.exists():
            success = self._sync_framework(source, dest)
            elapsed = time.perf_counter() - start
            return success, elapsed
        
        elapsed = time.perf_counter() - start
        return False, elapsed
    
    def _copy_multimodule_separate_frameworks(self) -> Tuple[bool, float]:
        """Copy all three separate frameworks to the expected location using rsync."""
        start = time.perf_counter()
        success = True
        
        dest_dir = Path(self.config.kmm_framework_output_path)
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        framework_sources = [
            (self.repo_root / "project" / "kmp" / "moduleC" / "build" / "bin" / "iosSimulatorArm64" / "debugFramework" / "ModuleCKit.framework",
             dest_dir / "ModuleCKit.framework"),
            (self.repo_root / "project" / "kmp" / "moduleB" / "build" / "bin" / "iosSimulatorArm64" / "debugFramework" / "ModuleBKit.framework",
             dest_dir / "ModuleBKit.framework"),
            (self.repo_root / "project" / "kmp" / "moduleA" / "build" / "bin" / "iosSimulatorArm64" / "ModuleAKitDebugFramework" / "ModuleAKit.framework",
             dest_dir / "ModuleAKit.framework"),
        ]
        
        for source, dest in framework_sources:
            if source.exists():
                if not self._sync_framework(source, dest):
                    success = False
            else:
                success = False
        
        elapsed = time.perf_counter() - start
        return success, elapsed
    
    def _run_kmm_multimodule_umbrella(self, trial: TrialMetrics, log_prefix: str) -> TrialMetrics:
        """Run KMM multi-module umbrella framework build scenario."""
        total_start = time.perf_counter()
        
        # Build umbrella framework
        gradle_log = self.raw_logs_dir / f"{log_prefix}_gradle.log"
        print("    Building MultiModuleKit umbrella framework...", end=" ", flush=True)
        gradle_success, gradle_time, gradle_metrics = self._build_multimodule_umbrella(gradle_log)
        print(f"done ({gradle_time:.1f}s)")
        
        trial.gradle_time_seconds = gradle_time
        trial.gradle_metrics = gradle_metrics
        
        if not gradle_success:
            trial.success = False
            trial.error_message = "Gradle build failed"
            trial.total_wall_time_seconds = time.perf_counter() - total_start
            return trial
        
        # Copy framework
        print("    Copying umbrella framework...", end=" ", flush=True)
        copy_success, copy_time = self._copy_multimodule_umbrella_framework()
        print(f"done ({copy_time:.2f}s)")
        trial.framework_copy_time_seconds = copy_time
        
        # Xcode build
        xcode_log = self.raw_logs_dir / f"{log_prefix}_xcode.log"
        print("    Building with xcodebuild...", end=" ", flush=True)
        xcode_success, xcode_time, xcode_metrics = self.build_xcode(xcode_log)
        print(f"done ({xcode_time:.1f}s)")
        
        trial.xcode_time_seconds = xcode_time
        trial.xcode_metrics = xcode_metrics
        trial.total_wall_time_seconds = time.perf_counter() - total_start
        trial.success = xcode_success
        
        return trial
    
    def _run_kmm_multimodule_separate(self, trial: TrialMetrics, log_prefix: str) -> TrialMetrics:
        """Run KMM multi-module separate frameworks build scenario."""
        total_start = time.perf_counter()
        
        # Build all separate frameworks
        gradle_log = self.raw_logs_dir / f"{log_prefix}_gradle.log"
        print("    Building 3 separate KMM frameworks...", end=" ", flush=True)
        gradle_success, gradle_time, gradle_metrics = self._build_multimodule_separate(gradle_log)
        print(f"done ({gradle_time:.1f}s)")
        
        trial.gradle_time_seconds = gradle_time
        trial.gradle_metrics = gradle_metrics
        
        if not gradle_success:
            trial.success = False
            trial.error_message = "Gradle build failed"
            trial.total_wall_time_seconds = time.perf_counter() - total_start
            return trial
        
        # Copy frameworks
        print("    Copying 3 frameworks...", end=" ", flush=True)
        copy_success, copy_time = self._copy_multimodule_separate_frameworks()
        print(f"done ({copy_time:.2f}s)")
        trial.framework_copy_time_seconds = copy_time
        
        # Xcode build
        xcode_log = self.raw_logs_dir / f"{log_prefix}_xcode.log"
        print("    Building with xcodebuild...", end=" ", flush=True)
        xcode_success, xcode_time, xcode_metrics = self.build_xcode(xcode_log)
        print(f"done ({xcode_time:.1f}s)")
        
        trial.xcode_time_seconds = xcode_time
        trial.xcode_metrics = xcode_metrics
        trial.total_wall_time_seconds = time.perf_counter() - total_start
        trial.success = xcode_success
        
        return trial
    
    def run_all_scenarios(self, scenario_filter: Optional[List[str]] = None) -> None:
        """Run all configured scenarios."""
        scenarios = get_scenarios(scenario_filter)
        
        print(f"\nRunning {len(scenarios)} scenarios with {self.config.num_trials} trials each")
        print(f"Warmup runs per scenario: {self.config.warmup_runs}")
        
        for scenario_id, scenario in scenarios.items():
            try:
                trials = self.run_scenario(scenario_id, scenario)
                self.all_results[scenario_id] = trials
            except Exception as e:
                print(f"Error running scenario {scenario_id}: {e}")
                self.all_results[scenario_id] = []
            finally:
                # Always restore toggles
                self.restore_toggles()
    
    def generate_results_json(self) -> Path:
        """Generate results.json with all data."""
        output = {
            "environment": self.environment_info,
            "config": {
                "num_trials": self.config.num_trials,
                "warmup_runs": self.config.warmup_runs,
                "workspace": self.config.workspace,
                "scheme": self.config.ios_scheme,
                "configuration": self.config.configuration,
                "destination": self.config.destination,
            },
            "scenarios": {},
        }
        
        for scenario_id, trials in self.all_results.items():
            scenario_def = SCENARIOS.get(scenario_id, {})
            times = [t.total_wall_time_seconds for t in trials if t.success]
            
            output["scenarios"][scenario_id] = {
                "name": scenario_def.get("name", scenario_id),
                "description": scenario_def.get("description", ""),
                "type": scenario_def.get("type", "unknown"),
                "statistics": calculate_statistics(times),
                "trials": [t.to_dict() for t in trials],
            }
        
        output_path = self.results_dir / "results.json"
        with open(output_path, "w") as f:
            json.dump(output, f, indent=2)
        
        return output_path
    
    def generate_summary_md(self) -> Path:
        """Generate human-readable summary.md with nice formatting."""
        
        # Helper to create a bar visualization
        def make_bar(value: float, max_value: float, width: int = 20) -> str:
            if max_value == 0:
                return ""
            filled = int((value / max_value) * width)
            return "█" * filled + "░" * (width - filled)
        
        # Get scenario IDs that were actually run, sorted
        run_scenario_ids = sorted(self.all_results.keys(), key=lambda x: (len(x), x))
        
        # Collect all stats first
        all_stats = {}
        max_time = 0
        for scenario_id, trials in self.all_results.items():
            times = [t.total_wall_time_seconds for t in trials if t.success]
            if times:
                stats = calculate_statistics(times)
                all_stats[scenario_id] = stats
                max_time = max(max_time, stats['max'])
        
        lines = [
            "# iOS vs KMM Build Benchmark Results",
            "",
            "---",
            "",
            "## Environment",
            "",
            "| Property | Value |",
            "|----------|-------|",
            f"| **Xcode** | {self.environment_info.get('xcode_version', 'unknown')} |",
            f"| **macOS** | {self.environment_info.get('macos_version', 'unknown')} |",
            f"| **CPU** | {self.environment_info.get('cpu_model', 'unknown')} |",
            f"| **Memory** | {self.environment_info.get('memory_gb', 'unknown')} GB |",
            f"| **Kotlin** | {self.environment_info.get('kotlin_version', 'unknown')} |",
            f"| **Gradle** | {self.environment_info.get('gradle_version', 'unknown')} |",
            f"| **Git Commit** | `{self.environment_info.get('git_commit', 'unknown')[:12]}` |",
            f"| **Date** | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} |",
            f"| **Trials** | {self.config.num_trials} per scenario |",
            "",
            "---",
            "",
            "## Methodology",
            "",
            "### What We Measure",
            "",
            "Each scenario measures **wall-clock time** for a specific build operation:",
            "",
            "| Build Type | What It Measures |",
            "|:-----------|:-----------------|",
            "| **Clean Build** | Full build from scratch after clearing all caches (DerivedData + Gradle) |",
            "| **Incremental Build** | Time to rebuild after a single-line code change in module internals |",
            "| **Multi-Module Cascade** | Rebuild time when changing a leaf module that other modules depend on |",
            "",
            "### KMM Build Configuration",
            "",
            "KMM scenarios are tested with two configurations to show the impact of Gradle settings:",
            "",
            "| Configuration | Settings | Description |",
            "|:--------------|:---------|:------------|",
            "| **Default** | `kotlin.incremental.native=false` | Standard KMM build without optimizations |",
            "| **Optimized** | `kotlin.incremental.native=true` + `-Xllvm-*-passes=<O0>` | Incremental klib compilation + fast LLVM (skips optimization passes for faster debug builds) |",
            "",
            "Both configurations include these baseline optimizations:",
            "- `kotlin.native.cacheKind.*=static` (compiler caches for dependencies)",
            "- `org.gradle.caching=true` (Gradle build cache)",
            "- `org.gradle.configuration-cache=true`",
            "- `org.gradle.parallel=true`",
            "- Gradle daemon warmed up before benchmarks",
            "",
            "### Build Targets",
            "",
            "- **iOS/Swift**: Single architecture build for iOS Simulator (arm64)",
            "- **KMM**: `linkDebugFrameworkIosSimulatorArm64` (single arch, debug mode)",
            "",
            "---",
            "",
            "## Results",
            "",
        ]
        
        # Map each scenario to its baseline for comparison
        # Swift scenarios are baselines, KMM scenarios compare to their Swift counterpart
        # Naming: s1/k1 = clean, s2/k2 = incremental, s3/k3 = multi-module cascade
        baseline_map = {
            's1': None,     # iOS Clean Build - baseline
            'k1': 's1',     # KMM Clean Build vs iOS Clean Build
            's2': None,     # iOS Incremental - baseline
            'k2': 's2',     # KMM Incremental Default vs iOS Incremental
            'k2_opt': 's2', # KMM Incremental Optimized vs iOS Incremental
            's3': None,     # iOS 3-Module Cascade - baseline
            'k3': 's3',     # KMM 3-Module Default vs iOS 3-Module
            'k3_opt': 's3', # KMM 3-Module Optimized vs iOS 3-Module
        }
        
        def get_comparison_label(scenario_id: str) -> str:
            """Get a comparison label like 'baseline', '+64% slower', '-10% faster'."""
            baseline_id = baseline_map.get(scenario_id)
            if baseline_id is None:
                return "baseline"
            
            baseline_median = all_stats.get(baseline_id, {}).get('median', 0)
            current_median = all_stats.get(scenario_id, {}).get('median', 0)
            
            if not baseline_median or not current_median:
                return "-"
            
            pct_diff = ((current_median / baseline_median) - 1) * 100
            if pct_diff > 0:
                return f"+{pct_diff:.0f}% slower"
            elif pct_diff < 0:
                return f"{pct_diff:.0f}% faster"
            else:
                return "same"
        
        # All scenarios table with visual bars - dynamically include all run scenarios
        lines.extend([
            "| Scenario | Time | vs Baseline | Visualization |",
            "|:---------|-----:|:------------|:--------------|",
        ])
        
        for scenario_id in run_scenario_ids:
            scenario_def = SCENARIOS.get(scenario_id, {})
            name = scenario_def.get('name', scenario_id)
            
            if scenario_id in all_stats:
                median = all_stats[scenario_id]['median']
                bar = make_bar(median, max_time, 30)
                comparison = get_comparison_label(scenario_id)
                lines.append(f"| **{name}** | `{median:.2f}s` | {comparison} | {bar} |")
            else:
                lines.append(f"| **{name}** | - | - | |")
        
        # Comparison section
        lines.extend([
            "",
            "---",
            "",
            "## Comparison",
            "",
        ])
        
        # Single-module comparison (s1 vs k1, s2 vs k2)
        ios_clean = all_stats.get('s1', {}).get('median', 0)
        kmm_clean = all_stats.get('k1', {}).get('median', 0)
        
        if ios_clean and kmm_clean:
            diff = kmm_clean - ios_clean
            pct = ((kmm_clean / ios_clean) - 1) * 100 if ios_clean else 0
            
            lines.extend([
                "### Single-Module Clean Builds",
                "",
                "| Metric | iOS-only | KMM | Difference |",
                "|:-------|:--------:|:---:|:-----------|",
                f"| **Total Time** | `{ios_clean:.2f}s` | `{kmm_clean:.2f}s` | {'+' if diff >= 0 else ''}{diff:.2f}s ({'+' if pct >= 0 else ''}{pct:.0f}%) |",
            ])
            
            # Break down KMM clean time
            s2_trials = self.all_results.get('k1', [])
            if s2_trials:
                gradle_times = [t.gradle_time_seconds for t in s2_trials if t.gradle_time_seconds]
                xcode_times = [t.xcode_time_seconds for t in s2_trials if t.xcode_time_seconds]
                
                if gradle_times:
                    gradle_med = calculate_statistics(gradle_times)['median']
                    lines.append(f"| **Gradle** | - | `{gradle_med:.2f}s` | |")
                if xcode_times:
                    xcode_med = calculate_statistics(xcode_times)['median']
                    lines.append(f"| **Xcode** | `{ios_clean:.2f}s` | `{xcode_med:.2f}s` | |")
            
            lines.append("")
        
        # Single-module incremental comparison
        ios_inc = all_stats.get('s2', {}).get('median', 0)
        kmm_inc = all_stats.get('k2', {}).get('median', 0)
        
        if ios_inc and kmm_inc:
            diff = kmm_inc - ios_inc
            pct = ((kmm_inc / ios_inc) - 1) * 100 if ios_inc else 0
            
            lines.extend([
                "### Single-Module Incremental Builds",
                "",
                "| Metric | iOS-only | KMM | Difference |",
                "|:-------|:--------:|:---:|:-----------|",
                f"| **Total Time** | `{ios_inc:.2f}s` | `{kmm_inc:.2f}s` | {'+' if diff >= 0 else ''}{diff:.2f}s ({'+' if pct >= 0 else ''}{pct:.0f}%) |",
            ])
            
            # Break down KMM incremental time
            k2_trials = self.all_results.get('k2', [])
            if k2_trials:
                gradle_times = [t.gradle_time_seconds for t in k2_trials if t.gradle_time_seconds]
                xcode_times = [t.xcode_time_seconds for t in k2_trials if t.xcode_time_seconds]
                
                if gradle_times:
                    gradle_med = calculate_statistics(gradle_times)['median']
                    lines.append(f"| **Gradle** | - | `{gradle_med:.2f}s` | |")
                if xcode_times:
                    xcode_med = calculate_statistics(xcode_times)['median']
                    lines.append(f"| **Xcode** | `{ios_inc:.2f}s` | `{xcode_med:.2f}s` | |")
            
            lines.append("")
        
        # Multi-module comparison (s3 vs k3 vs k3_opt)
        swift_multi = all_stats.get('s3', {}).get('median', 0)
        kmm_umbrella = all_stats.get('k3', {}).get('median', 0)
        kmm_separate = all_stats.get('k3_opt', {}).get('median', 0)
        
        if swift_multi and (kmm_umbrella or kmm_separate):
            lines.extend([
                "### Multi-Module Cascade Builds (Leaf Change)",
                "",
                "| Scenario | Total | Gradle | Xcode | vs Swift |",
                "|:---------|------:|-------:|------:|:---------|",
            ])
            
            # Swift multi-module
            s3_trials = self.all_results.get('s3', [])
            if s3_trials:
                xcode_times = [t.xcode_time_seconds for t in s3_trials if t.xcode_time_seconds]
                xcode_med = calculate_statistics(xcode_times)['median'] if xcode_times else swift_multi
                lines.append(f"| **Swift 3-Module** | `{swift_multi:.2f}s` | - | `{xcode_med:.2f}s` | baseline |")
            
            # KMM 3-module Default (k3)
            if kmm_umbrella:
                k3_trials = self.all_results.get('k3', [])
                gradle_times = [t.gradle_time_seconds for t in k3_trials if t.gradle_time_seconds]
                xcode_times = [t.xcode_time_seconds for t in k3_trials if t.xcode_time_seconds]
                gradle_med = calculate_statistics(gradle_times)['median'] if gradle_times else 0
                xcode_med = calculate_statistics(xcode_times)['median'] if xcode_times else 0
                diff = kmm_umbrella - swift_multi
                pct = ((kmm_umbrella / swift_multi) - 1) * 100 if swift_multi else 0
                lines.append(f"| **KMM 3-Module (Default)** | `{kmm_umbrella:.2f}s` | `{gradle_med:.2f}s` | `{xcode_med:.2f}s` | +{diff:.2f}s (+{pct:.0f}%) |")
            
            # KMM 3-module Optimized (k3_opt)
            if kmm_separate:
                k3_opt_trials = self.all_results.get('k3_opt', [])
                gradle_times = [t.gradle_time_seconds for t in k3_opt_trials if t.gradle_time_seconds]
                xcode_times = [t.xcode_time_seconds for t in k3_opt_trials if t.xcode_time_seconds]
                gradle_med = calculate_statistics(gradle_times)['median'] if gradle_times else 0
                xcode_med = calculate_statistics(xcode_times)['median'] if xcode_times else 0
                diff = kmm_separate - swift_multi
                pct = ((kmm_separate / swift_multi) - 1) * 100 if swift_multi else 0
                lines.append(f"| **KMM 3-Module (Optimized)** | `{kmm_separate:.2f}s` | `{gradle_med:.2f}s` | `{xcode_med:.2f}s` | +{diff:.2f}s (+{pct:.0f}%) |")
            
            lines.append("")
        
        # Default vs Optimized KMM comparison
        kmm_default = all_stats.get('k2', {}).get('median', 0)
        kmm_optimized = all_stats.get('k2_opt', {}).get('median', 0)
        
        if kmm_default and kmm_optimized:
            improvement = kmm_default - kmm_optimized
            improvement_pct = (improvement / kmm_default) * 100 if kmm_default else 0
            
            # Get Gradle times for both
            k2_trials = self.all_results.get('k2', [])
            k2_opt_trials = self.all_results.get('k2_opt', [])
            k2_gradle = calculate_statistics([t.gradle_time_seconds for t in k2_trials if t.gradle_time_seconds])['median'] if k2_trials else 0
            k2_opt_gradle = calculate_statistics([t.gradle_time_seconds for t in k2_opt_trials if t.gradle_time_seconds])['median'] if k2_opt_trials else 0
            gradle_improvement = k2_gradle - k2_opt_gradle
            gradle_improvement_pct = (gradle_improvement / k2_gradle) * 100 if k2_gradle else 0
            
            lines.extend([
                "### KMM Incremental: Default vs Optimized",
                "",
                "Impact of `kotlin.incremental.native=true` on incremental builds:",
                "",
                "| Metric | Default | Optimized | Improvement |",
                "|:-------|--------:|-------------:|:------------|",
                f"| **Total Time** | `{kmm_default:.2f}s` | `{kmm_optimized:.2f}s` | **-{improvement:.2f}s (-{improvement_pct:.0f}%)** |",
                f"| **Gradle Time** | `{k2_gradle:.2f}s` | `{k2_opt_gradle:.2f}s` | **-{gradle_improvement:.2f}s (-{gradle_improvement_pct:.0f}%)** |",
                "",
                "> **Note**: The `kotlin.incremental.native=true` flag enables experimental incremental",
                "> compilation of klib artifacts. This significantly reduces Gradle rebuild time when",
                "> only internal code changes (no public API modifications).",
                "",
            ])
        
        # Detailed stats for all run scenarios
        lines.extend([
            "",
            "---",
            "",
            "## Detailed Statistics",
            "",
            "| Scenario | Median | Min | Max | Std Dev |",
            "|:---------|-------:|----:|----:|--------:|",
        ])
        
        for scenario_id in run_scenario_ids:
            scenario_def = SCENARIOS.get(scenario_id, {})
            name = scenario_def.get('name', scenario_id)
            
            if scenario_id in all_stats:
                s = all_stats[scenario_id]
                lines.append(
                    f"| **{name}** | `{s['median']:.2f}s` | {s['min']:.2f}s | {s['max']:.2f}s | ±{s['stddev']:.2f}s |"
                )
            else:
                lines.append(f"| **{name}** | - | - | - | - |")
        
        # Per-trial breakdown for all run scenarios
        lines.extend([
            "",
            "---",
            "",
            "## Per-Trial Breakdown",
            "",
        ])
        
        for scenario_id in run_scenario_ids:
            trials = self.all_results.get(scenario_id, [])
            scenario_def = SCENARIOS.get(scenario_id, {})
            
            lines.append(f"### {scenario_def.get('name', scenario_id)}")
            lines.append("")
            lines.append(f"> {scenario_def.get('description', '')}")
            lines.append("")
            
            if trials and any(t.success for t in trials):
                lines.append("| Trial | Total | Gradle | Xcode | Status |")
                lines.append("|------:|------:|-------:|------:|:------:|")
                for t in trials:
                    gradle = f"{t.gradle_time_seconds:.2f}s" if t.gradle_time_seconds else "-"
                    xcode = f"{t.xcode_time_seconds:.2f}s" if t.xcode_time_seconds else "-"
                    status = "OK" if t.success else "FAILED"
                    lines.append(f"| {t.trial_number} | {t.total_wall_time_seconds:.2f}s | {gradle} | {xcode} | {status} |")
                lines.append("")
            else:
                lines.append("*No successful trials*")
                lines.append("")
        
        # Notes section with dynamic scenario list
        lines.extend([
            "---",
            "",
            "## Notes",
            "",
            "### Timing Breakdown",
            "",
            "| Column | Description |",
            "|:-------|:------------|",
            "| **Total** | Wall-clock time from start to finish (Gradle + Xcode + framework copy) |",
            "| **Gradle** | Time spent running Kotlin/Native compilation and framework linking |",
            "| **Xcode** | Time spent in xcodebuild (Swift compilation + app bundling) |",
            "",
            "### Key Observations",
            "",
            "- **Median** is used as the primary metric (more robust to outliers than mean)",
            "- Gradle daemon is warmed up before benchmarks to avoid JIT overhead",
            "- Swift incremental builds only recompile changed files",
            "- Kotlin/Native re-links the entire framework on each change (even with incremental klib)",
            "- The `kotlin.incremental.native=true` flag reduces klib recompilation but linking overhead remains",
            "",
            "### Scenarios",
            "",
            "| ID | Type | Native Incremental | Fast LLVM | Description |",
            "|:---|:-----|:------------------:|:---------:|:------------|",
        ])
        
        # Dynamically list all scenarios that exist
        for scenario_id in sorted(SCENARIOS.keys(), key=lambda x: (len(x), x)):
            scenario_def = SCENARIOS[scenario_id]
            stype = scenario_def.get('type', 'unknown')
            desc = scenario_def.get('description', '')
            native_inc = scenario_def.get('native_incremental', '-')
            if native_inc is True:
                native_inc = "✅ true"
            elif native_inc is False:
                native_inc = "❌ false"
            else:
                native_inc = "-"
            fast_llvm = scenario_def.get('fast_llvm', '-')
            if fast_llvm is True:
                fast_llvm = "✅ O0"
            elif fast_llvm is False:
                fast_llvm = "❌"
            else:
                fast_llvm = "-"
            lines.append(f"| {scenario_id} | {stype} | {native_inc} | {fast_llvm} | {desc} |")
        
        lines.extend([
            "",
            "---",
            "",
            f"*Raw logs: `{self.raw_logs_dir}`*",
        ])
        
        output_path = self.results_dir / "summary.md"
        output_path.write_text('\n'.join(lines))
        
        return output_path
    
    def cleanup(self) -> None:
        """Clean up after benchmark run."""
        print("\nCleaning up...")
        self.restore_toggles()
        print("Done.")


def main():
    parser = argparse.ArgumentParser(
        description="iOS/KMM Build Benchmark Harness",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python bench/run_bench.py                          # Run all scenarios
  python bench/run_bench.py --scenarios s1,k2_opt    # Run specific scenarios
  python bench/run_bench.py --scenarios swift        # Run Swift-only scenarios
  python bench/run_bench.py --scenarios kmm          # Run KMM scenarios
  python bench/run_bench.py --scenarios clean        # Run clean build scenarios
  python bench/run_bench.py --trials 5               # Use 5 trials instead of 7

Environment Variables:
  BENCH_WORKSPACE          Path to .xcworkspace or .xcodeproj
  BENCH_IOS_SCHEME         Xcode scheme name (default: App)
  BENCH_SWIFT_MODULE_TARGET  Swift module target name
  BENCH_KMM_MODULE         Gradle module path (default: :shared)
  BENCH_KMM_FRAMEWORK_NAME  KMM framework name (default: SharedKit)
  BENCH_DESTINATION        Xcode destination (default: iOS Simulator,iPhone 15)
  BENCH_NUM_TRIALS         Number of trials (default: 7)
  BENCH_RESULTS_DIR        Output directory (default: ./bench-results)
        """
    )
    
    parser.add_argument(
        "--scenarios", "-s",
        type=str,
        help="Comma-separated list of scenarios (s1,k1,s2,k2,k2_opt,s3,k3,k3_opt) or filters (swift,kmm,clean,incremental)"
    )
    parser.add_argument(
        "--trials", "-n",
        type=int,
        help="Number of trials per scenario (default: 7)"
    )
    parser.add_argument(
        "--warmup",
        type=int,
        default=1,
        help="Number of warmup runs (default: 1)"
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available scenarios and exit"
    )
    
    args = parser.parse_args()
    
    # List scenarios if requested
    if args.list:
        print("Available Scenarios:")
        print("-" * 60)
        for sid, scenario in SCENARIOS.items():
            print(f"  {sid}: {scenario['name']}")
            print(f"      {scenario['description']}")
            print(f"      Type: {scenario['type']}, Clean: {scenario.get('clean', False)}")
            print()
        return 0
    
    # Configure
    config = BenchConfig.from_env()
    
    if args.trials:
        config.num_trials = args.trials
    if args.warmup:
        config.warmup_runs = args.warmup
    
    # Parse scenario filter
    scenario_filter = None
    if args.scenarios:
        scenario_filter = [s.strip() for s in args.scenarios.split(",")]
    
    # Detect repo root
    repo_root = Path.cwd()
    
    # Create and run benchmark
    runner = BenchmarkRunner(config, repo_root)
    
    try:
        if not runner.setup():
            print("Setup failed. Exiting.")
            return 1
        
        runner.run_all_scenarios(scenario_filter)
        
        # Generate outputs
        print("\n" + "=" * 60)
        print("Generating reports...")
        
        json_path = runner.generate_results_json()
        print(f"  Results JSON: {json_path}")
        
        md_path = runner.generate_summary_md()
        print(f"  Summary: {md_path}")
        
        print("\nBenchmark complete!")
        
        # Print quick summary
        print("\nQuick Summary (medians):")
        print("-" * 40)
        for scenario_id in sorted(runner.all_results.keys()):
            trials = runner.all_results[scenario_id]
            times = [t.total_wall_time_seconds for t in trials if t.success]
            if times:
                stats = calculate_statistics(times)
                print(f"  {scenario_id}: {stats['median']:.2f}s")
            else:
                print(f"  {scenario_id}: FAILED")
        
        return 0
    
    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
        return 130
    
    finally:
        runner.cleanup()


if __name__ == "__main__":
    sys.exit(main())
