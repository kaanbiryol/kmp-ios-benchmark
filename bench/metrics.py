#!/usr/bin/env python3
"""
Metrics parsing and collection for build benchmarks.
Extracts detailed timing information from xcodebuild and Gradle output.
"""

import re
import subprocess
import json
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Optional, List, Dict, Any
from datetime import datetime


@dataclass
class XcodeBuildMetrics:
    """Metrics extracted from xcodebuild output."""
    total_wall_time_seconds: float = 0.0
    swift_compile_time_seconds: Optional[float] = None
    link_time_seconds: Optional[float] = None
    swift_files_compiled: int = 0
    targets_built: List[str] = field(default_factory=list)
    warnings_count: int = 0
    errors_count: int = 0
    build_succeeded: bool = False
    app_bundle_size_bytes: Optional[int] = None
    ipa_size_bytes: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class GradleBuildMetrics:
    """Metrics extracted from Gradle build output."""
    total_wall_time_seconds: float = 0.0
    task_times: Dict[str, float] = field(default_factory=dict)
    tasks_executed: int = 0
    tasks_up_to_date: int = 0
    tasks_from_cache: int = 0
    build_succeeded: bool = False
    kotlin_compile_time_seconds: Optional[float] = None
    framework_size_bytes: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class TrialMetrics:
    """Complete metrics for a single benchmark trial."""
    trial_number: int
    scenario_id: str
    timestamp: str
    
    # Timing
    total_wall_time_seconds: float = 0.0
    gradle_time_seconds: Optional[float] = None
    xcode_time_seconds: Optional[float] = None
    framework_copy_time_seconds: Optional[float] = None
    
    # Detailed metrics
    xcode_metrics: Optional[XcodeBuildMetrics] = None
    gradle_metrics: Optional[GradleBuildMetrics] = None
    
    # Status
    success: bool = False
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        result = {
            "trial_number": self.trial_number,
            "scenario_id": self.scenario_id,
            "timestamp": self.timestamp,
            "total_wall_time_seconds": self.total_wall_time_seconds,
            "gradle_time_seconds": self.gradle_time_seconds,
            "xcode_time_seconds": self.xcode_time_seconds,
            "framework_copy_time_seconds": self.framework_copy_time_seconds,
            "success": self.success,
            "error_message": self.error_message,
        }
        if self.xcode_metrics:
            result["xcode_metrics"] = self.xcode_metrics.to_dict()
        if self.gradle_metrics:
            result["gradle_metrics"] = self.gradle_metrics.to_dict()
        return result


def parse_xcodebuild_output(log_content: str, wall_time: float) -> XcodeBuildMetrics:
    """Parse xcodebuild output to extract metrics."""
    metrics = XcodeBuildMetrics(total_wall_time_seconds=wall_time)
    
    # Check for build success
    if "BUILD SUCCEEDED" in log_content or "** BUILD SUCCEEDED **" in log_content:
        metrics.build_succeeded = True
    
    # Count Swift files compiled
    # Pattern: CompileSwift normal arm64 /path/to/File.swift
    swift_compile_pattern = r'CompileSwift\s+\w+\s+\w+\s+'
    swift_compiles = re.findall(swift_compile_pattern, log_content)
    metrics.swift_files_compiled = len(swift_compiles)
    
    # Alternative pattern for newer Xcode: Compiling Swift source files
    alt_pattern = r'Compiling Swift source files'
    alt_compiles = re.findall(alt_pattern, log_content)
    if alt_compiles and not swift_compiles:
        # Count individual file compilations
        file_pattern = r'SwiftCompile\s+\w+\s+\w+\s+Compiling\s+\S+\.swift'
        metrics.swift_files_compiled = len(re.findall(file_pattern, log_content))
    
    # Extract compile time from build timing summary if available
    # Pattern: CompileSwiftSources (X.XXs)
    compile_time_pattern = r'CompileSwiftSources\s*\((\d+\.?\d*)s\)'
    compile_matches = re.findall(compile_time_pattern, log_content)
    if compile_matches:
        metrics.swift_compile_time_seconds = sum(float(t) for t in compile_matches)
    
    # Extract link time
    # Pattern: Ld /path/to/binary (X.XXs)
    link_time_pattern = r'Ld\s+.*?\((\d+\.?\d*)s\)'
    link_matches = re.findall(link_time_pattern, log_content)
    if link_matches:
        metrics.link_time_seconds = sum(float(t) for t in link_matches)
    
    # Count targets built
    target_pattern = r'Build target\s+(\S+)'
    metrics.targets_built = re.findall(target_pattern, log_content)
    
    # Count warnings
    warning_pattern = r'warning:'
    metrics.warnings_count = len(re.findall(warning_pattern, log_content, re.IGNORECASE))
    
    # Count errors
    error_pattern = r'error:'
    metrics.errors_count = len(re.findall(error_pattern, log_content, re.IGNORECASE))
    
    return metrics


def parse_gradle_output(log_content: str, wall_time: float) -> GradleBuildMetrics:
    """Parse Gradle build output to extract metrics."""
    metrics = GradleBuildMetrics(total_wall_time_seconds=wall_time)
    
    # Check for build success
    if "BUILD SUCCESSFUL" in log_content:
        metrics.build_succeeded = True
    
    # Parse task execution summary
    # Pattern: X actionable tasks: Y executed, Z up-to-date
    summary_pattern = r'(\d+)\s+actionable\s+tasks?:\s*(\d+)\s+executed'
    summary_match = re.search(summary_pattern, log_content)
    if summary_match:
        metrics.tasks_executed = int(summary_match.group(2))
    
    # Up-to-date tasks
    up_to_date_pattern = r'(\d+)\s+up-to-date'
    up_to_date_match = re.search(up_to_date_pattern, log_content)
    if up_to_date_match:
        metrics.tasks_up_to_date = int(up_to_date_match.group(1))
    
    # From cache
    cache_pattern = r'(\d+)\s+from\s+cache'
    cache_match = re.search(cache_pattern, log_content)
    if cache_match:
        metrics.tasks_from_cache = int(cache_match.group(1))
    
    # Parse individual task times if --profile was used or from build scan
    # Pattern: :shared:compileKotlinIosSimulatorArm64 (X.XXs)
    task_time_pattern = r'(:\S+)\s+\((\d+\.?\d*)s\)'
    task_matches = re.findall(task_time_pattern, log_content)
    for task_name, time_str in task_matches:
        metrics.task_times[task_name] = float(time_str)
    
    # Look for Kotlin compile time specifically
    kotlin_compile_pattern = r'compileKotlin\S*\s+.*?(\d+\.?\d*)s'
    kotlin_matches = re.findall(kotlin_compile_pattern, log_content)
    if kotlin_matches:
        metrics.kotlin_compile_time_seconds = sum(float(t) for t in kotlin_matches)
    
    return metrics


def get_environment_info() -> Dict[str, Any]:
    """Collect environment information for reproducibility."""
    info = {
        "timestamp": datetime.now().isoformat(),
    }
    
    # Git commit hash
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True
        )
        info["git_commit"] = result.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        info["git_commit"] = "unknown"
    
    # Git branch
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, check=True
        )
        info["git_branch"] = result.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        info["git_branch"] = "unknown"
    
    # Xcode version
    try:
        result = subprocess.run(
            ["xcodebuild", "-version"],
            capture_output=True, text=True, check=True
        )
        info["xcode_version"] = result.stdout.strip().replace('\n', ' ')
    except (subprocess.CalledProcessError, FileNotFoundError):
        info["xcode_version"] = "unknown"
    
    # macOS version
    try:
        result = subprocess.run(
            ["sw_vers"],
            capture_output=True, text=True, check=True
        )
        lines = result.stdout.strip().split('\n')
        version_info = {}
        for line in lines:
            if ':' in line:
                key, value = line.split(':', 1)
                version_info[key.strip()] = value.strip()
        info["macos_version"] = version_info.get("ProductVersion", "unknown")
        info["macos_build"] = version_info.get("BuildVersion", "unknown")
    except (subprocess.CalledProcessError, FileNotFoundError):
        info["macos_version"] = "unknown"
    
    # CPU model
    try:
        result = subprocess.run(
            ["sysctl", "-n", "machdep.cpu.brand_string"],
            capture_output=True, text=True, check=True
        )
        info["cpu_model"] = result.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        # Try alternative for Apple Silicon
        try:
            result = subprocess.run(
                ["sysctl", "-n", "hw.model"],
                capture_output=True, text=True, check=True
            )
            info["cpu_model"] = result.stdout.strip()
        except (subprocess.CalledProcessError, FileNotFoundError):
            info["cpu_model"] = "unknown"
    
    # Memory
    try:
        result = subprocess.run(
            ["sysctl", "-n", "hw.memsize"],
            capture_output=True, text=True, check=True
        )
        mem_bytes = int(result.stdout.strip())
        info["memory_gb"] = round(mem_bytes / (1024**3), 1)
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        info["memory_gb"] = "unknown"
    
    # Gradle version (if available)
    try:
        result = subprocess.run(
            ["./gradlew", "--version"],
            capture_output=True, text=True, check=True,
            timeout=30
        )
        version_match = re.search(r'Gradle\s+(\S+)', result.stdout)
        if version_match:
            info["gradle_version"] = version_match.group(1)
        
        kotlin_match = re.search(r'Kotlin:\s+(\S+)', result.stdout)
        if kotlin_match:
            info["kotlin_version"] = kotlin_match.group(1)
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        info["gradle_version"] = "unknown"
        info["kotlin_version"] = "unknown"
    
    return info


def calculate_statistics(times: List[float]) -> Dict[str, float]:
    """Calculate statistics from a list of times."""
    if not times:
        return {"median": 0, "min": 0, "max": 0, "mean": 0, "stddev": 0}
    
    sorted_times = sorted(times)
    n = len(sorted_times)
    
    # Median
    if n % 2 == 0:
        median = (sorted_times[n//2 - 1] + sorted_times[n//2]) / 2
    else:
        median = sorted_times[n//2]
    
    # Mean
    mean = sum(times) / n
    
    # Standard deviation
    if n > 1:
        variance = sum((t - mean) ** 2 for t in times) / (n - 1)
        stddev = variance ** 0.5
    else:
        stddev = 0
    
    return {
        "median": round(median, 3),
        "min": round(min(times), 3),
        "max": round(max(times), 3),
        "mean": round(mean, 3),
        "stddev": round(stddev, 3),
    }
