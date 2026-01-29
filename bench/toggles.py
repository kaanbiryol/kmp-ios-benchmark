#!/usr/bin/env python3
"""
Toggle management for build benchmarks.
Provides deterministic, reversible code changes for measuring incremental builds.
"""

import os
import re
import subprocess
from pathlib import Path
from typing import Optional, Tuple
from enum import Enum


class ToggleType(Enum):
    SWIFT_INTERNAL = "swift_internal"
    SWIFT_PUBLIC = "swift_public"
    KOTLIN_INTERNAL = "kotlin_internal"
    KOTLIN_PUBLIC = "kotlin_public"
    IOS_APP = "ios_app"
    # Multi-module toggles (leaf module changes)
    MODULEC_SWIFT_INTERNAL = "modulec_internal"
    MODULEC_SWIFT_PUBLIC = "modulec_public"
    MODULEC_KOTLIN_INTERNAL = "modulec_kotlin_internal"
    MODULEC_KOTLIN_PUBLIC = "modulec_kotlin_public"
    # Cascade toggles (change CoreValue to force full A→B→C rebuild)
    MODULEC_SWIFT_CASCADE = "modulec_cascade"
    MODULEC_KOTLIN_CASCADE = "modulec_kotlin_cascade"


# Marker patterns for toggle regions
TOGGLE_MARKER_START = "// BENCH_TOGGLE_START"
TOGGLE_MARKER_END = "// BENCH_TOGGLE_END"
TOGGLE_STATE_A = "// BENCH_STATE_A"
TOGGLE_STATE_B = "// BENCH_STATE_B"


class ToggleManager:
    """Manages code toggles for benchmark scenarios."""
    
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self._original_states: dict[str, str] = {}
    
    def apply_toggle(
        self,
        toggle_type: ToggleType,
        file_path: str,
        to_state: str = "B",
        replacements: Optional[dict[str, str]] = None
    ) -> bool:
        """
        Apply a toggle to switch code between state A and state B.
        
        Args:
            toggle_type: Type of toggle to apply
            file_path: Path to the file containing the toggle
            to_state: Target state ("A" or "B")
            replacements: Optional placeholder replacements for active lines
        
        Returns:
            True if toggle was applied successfully
        """
        full_path = self.repo_root / file_path
        
        if not full_path.exists():
            print(f"Warning: Toggle file not found: {full_path}")
            return False
        
        content = full_path.read_text()
        
        # Save original state for restoration
        if file_path not in self._original_states:
            self._original_states[file_path] = content
        
        # Apply the appropriate toggle based on type
        new_content = self._apply_marker_toggle(content, toggle_type.value, to_state, replacements)
        
        if new_content != content:
            full_path.write_text(new_content)
            return True
        
        return False
    
    def _apply_marker_toggle(
        self,
        content: str,
        toggle_name: str,
        to_state: str,
        replacements: Optional[dict[str, str]] = None
    ) -> str:
        """
        Apply toggle using marker comments.
        
        Expected format in source files:
        
        // BENCH_TOGGLE_START:toggle_name
        // BENCH_STATE_A
        <code for state A>
        // BENCH_STATE_B
        // <code for state B, commented out>
        // BENCH_TOGGLE_END:toggle_name
        """
        pattern = rf"(// BENCH_TOGGLE_START:{toggle_name}\n)(.*?)(// BENCH_TOGGLE_END:{toggle_name})"
        
        def replacer(match):
            start = match.group(1)
            middle = match.group(2)
            end = match.group(3)
            
            # Parse the toggle block
            lines = middle.split('\n')
            state_a_lines = []
            state_b_lines = []
            current_state = None
            
            for line in lines:
                if TOGGLE_STATE_A in line:
                    current_state = "A"
                    state_a_lines.append(line)
                elif TOGGLE_STATE_B in line:
                    current_state = "B"
                    state_b_lines.append(line)
                elif current_state == "A":
                    state_a_lines.append(line)
                elif current_state == "B":
                    state_b_lines.append(line)
            
            if to_state == "A":
                # Activate A, comment out B
                new_a = self._uncomment_code(state_a_lines)
                new_b = self._comment_code(state_b_lines, keep_marker=True)
            else:
                # Activate B, comment out A
                new_a = self._comment_code(state_a_lines, keep_marker=True)
                new_b = self._uncomment_code(state_b_lines)
            
            if to_state == "B" and replacements:
                new_b = self._replace_placeholders(new_b, replacements)
            
            new_middle = '\n'.join(new_a + new_b) + '\n'
            return start + new_middle + end
        
        return re.sub(pattern, replacer, content, flags=re.DOTALL)
    
    def _replace_placeholders(self, lines: list[str], replacements: dict[str, str]) -> list[str]:
        """Replace placeholders in active (uncommented) lines."""
        result = []
        for line in lines:
            if line.strip().startswith("//"):
                result.append(line)
                continue
            updated = line
            for token, value in replacements.items():
                updated = updated.replace(token, value)
            result.append(updated)
        return result
    
    def _comment_code(self, lines: list[str], keep_marker: bool = False) -> list[str]:
        """Comment out code lines."""
        result = []
        for line in lines:
            if keep_marker and ("BENCH_STATE_" in line):
                result.append(line)
            elif line.strip() and not line.strip().startswith("//"):
                result.append("// " + line)
            else:
                result.append(line)
        return result
    
    def _uncomment_code(self, lines: list[str]) -> list[str]:
        """Uncomment code lines."""
        result = []
        for line in lines:
            if "BENCH_STATE_" in line:
                result.append(line)
            elif line.strip().startswith("// ") and not line.strip().startswith("// BENCH"):
                # Remove the comment prefix
                idx = line.find("// ")
                result.append(line[:idx] + line[idx+3:])
            else:
                result.append(line)
        return result
    
    def restore_all(self) -> None:
        """Restore all files to their original state."""
        for file_path, content in self._original_states.items():
            full_path = self.repo_root / file_path
            if full_path.exists():
                full_path.write_text(content)
        self._original_states.clear()
    
    def restore_via_git(self, files: list[str]) -> bool:
        """Restore files using git checkout (only for tracked files)."""
        try:
            # First check if we're in a git repo with commits
            result = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=self.repo_root,
                capture_output=True,
                text=True
            )
            if result.returncode != 0:
                # No commits yet, skip git restore
                return True
            
            for f in files:
                # Check if file is tracked by git
                check = subprocess.run(
                    ["git", "ls-files", "--error-unmatch", f],
                    cwd=self.repo_root,
                    capture_output=True
                )
                if check.returncode == 0:
                    # File is tracked, restore it
                    subprocess.run(
                        ["git", "checkout", "--", f],
                        cwd=self.repo_root,
                        check=True,
                        capture_output=True
                    )
            return True
        except subprocess.CalledProcessError:
            # Silently ignore - in-memory restore already handled it
            return False


def create_swift_toggle_template() -> str:
    """Generate template Swift file with toggle markers."""
    return '''import Foundation

/// Benchmark toggle file for Swift module
/// This file contains toggleable code for measuring incremental builds.

// BENCH_TOGGLE_START:swift_internal
// BENCH_STATE_A
private let benchInternalConstant = 42
// BENCH_STATE_B
// private let benchInternalConstant = __BENCH_TIMESTAMP__
// BENCH_TOGGLE_END:swift_internal

// BENCH_TOGGLE_START:swift_public
// BENCH_STATE_A
public func benchPublicFunction() -> Int {
    return benchInternalConstant
}
// BENCH_STATE_B
// public func benchPublicFunction() -> Int {
//     return benchInternalConstant
// }
// public func benchPublicFunctionV2(extra: String = "__BENCH_TIMESTAMP__") -> Int {
//     return benchInternalConstant + extra.count
// }
// BENCH_TOGGLE_END:swift_public

public struct BenchToggle {
    public init() {}
    
    public var value: Int {
        return benchInternalConstant
    }
}
'''


def create_kotlin_toggle_template() -> str:
    """Generate template Kotlin file with toggle markers."""
    return '''package com.example.shared

/**
 * Benchmark toggle file for Kotlin shared module.
 * This file contains toggleable code for measuring incremental builds.
 */

// BENCH_TOGGLE_START:kotlin_internal
// BENCH_STATE_A
private const val benchInternalConstant = 42
// BENCH_STATE_B
// private const val benchInternalConstant = __BENCH_TIMESTAMP__
// BENCH_TOGGLE_END:kotlin_internal

// BENCH_TOGGLE_START:kotlin_public
// BENCH_STATE_A
fun benchPublicFunction(): Int {
    return benchInternalConstant
}
// BENCH_STATE_B
// fun benchPublicFunction(): Int {
//     return benchInternalConstant
// }
// fun benchPublicFunctionV2(extra: String = "__BENCH_TIMESTAMP__"): Int {
//     return benchInternalConstant + extra.length
// }
// BENCH_TOGGLE_END:kotlin_public

class BenchToggle {
    val value: Int
        get() = benchInternalConstant
}
'''


def create_ios_app_toggle_template() -> str:
    """Generate template Swift file for iOS app toggle."""
    return '''import Foundation

/// Benchmark toggle file for iOS app
/// This file contains toggleable code for measuring incremental builds.

// BENCH_TOGGLE_START:ios_app
// BENCH_STATE_A
private let appBenchConstant = "version_a"
// BENCH_STATE_B
// private let appBenchConstant = "version_b___BENCH_TIMESTAMP__"
// BENCH_TOGGLE_END:ios_app

struct AppBenchToggle {
    static var currentVersion: String {
        return appBenchConstant
    }
}
'''


def setup_toggle_files(repo_root: Path, config) -> dict[str, str]:
    """
    Set up toggle files in the repository.
    Returns a dict mapping toggle type to file path.
    """
    created_files = {}
    
    # Swift module toggle
    if config.swift_toggle_file:
        swift_path = repo_root / config.swift_toggle_file
        if not swift_path.exists():
            swift_path.parent.mkdir(parents=True, exist_ok=True)
            swift_path.write_text(create_swift_toggle_template())
            created_files["swift"] = str(config.swift_toggle_file)
            print(f"Created Swift toggle file: {config.swift_toggle_file}")
    
    # Kotlin toggle
    if config.kotlin_toggle_file:
        kotlin_path = repo_root / config.kotlin_toggle_file
        if not kotlin_path.exists():
            kotlin_path.parent.mkdir(parents=True, exist_ok=True)
            kotlin_path.write_text(create_kotlin_toggle_template())
            created_files["kotlin"] = str(config.kotlin_toggle_file)
            print(f"Created Kotlin toggle file: {config.kotlin_toggle_file}")
    
    # iOS app toggle
    if config.ios_app_toggle_file:
        app_path = repo_root / config.ios_app_toggle_file
        if not app_path.exists():
            app_path.parent.mkdir(parents=True, exist_ok=True)
            app_path.write_text(create_ios_app_toggle_template())
            created_files["ios_app"] = str(config.ios_app_toggle_file)
            print(f"Created iOS app toggle file: {config.ios_app_toggle_file}")
    
    return created_files


if __name__ == "__main__":
    # Print templates for reference
    print("=== Swift Toggle Template ===")
    print(create_swift_toggle_template())
    print("\n=== Kotlin Toggle Template ===")
    print(create_kotlin_toggle_template())
    print("\n=== iOS App Toggle Template ===")
    print(create_ios_app_toggle_template())
