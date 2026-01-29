#!/usr/bin/env python3
"""
Project setup helper for iOS/KMM Build Benchmarks.

This script helps set up an existing iOS/KMM project for benchmarking by:
1. Detecting project structure
2. Creating toggle files in the right locations
3. Generating a configuration file

Usage:
    python bench/setup_project.py
    python bench/setup_project.py --dry-run
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path


def find_xcode_workspace(repo_root: Path) -> list[Path]:
    """Find Xcode workspaces and projects."""
    project_dir = repo_root / "project"
    workspaces = list(project_dir.glob("*.xcworkspace"))
    projects = list(project_dir.glob("*.xcodeproj"))
    return workspaces + projects


def find_swift_modules(repo_root: Path) -> list[Path]:
    """Find potential Swift module directories."""
    candidates = []
    swift_dir = repo_root / "project" / "swift"
    
    # Look for Package.swift files (SwiftPM packages)
    for pkg in swift_dir.glob("**/Package.swift"):
        if "DerivedData" not in str(pkg) and ".build" not in str(pkg):
            candidates.append(pkg.parent)
    
    # Look for directories with Sources subdirectory
    for sources in swift_dir.glob("**/Sources"):
        parent = sources.parent
        if parent != swift_dir and "DerivedData" not in str(parent):
            if any(sources.glob("*.swift")):
                candidates.append(parent)
    
    return candidates


def find_kotlin_modules(repo_root: Path) -> list[tuple[Path, str]]:
    """Find Kotlin shared modules."""
    candidates = []
    kmp_dir = repo_root / "project" / "kmp"
    
    # Look for build.gradle.kts with kotlin multiplatform
    for gradle in kmp_dir.glob("**/build.gradle.kts"):
        if "DerivedData" not in str(gradle) and ".gradle" not in str(gradle):
            try:
                content = gradle.read_text()
                if "kotlin" in content.lower() and ("multiplatform" in content.lower() or "ios" in content.lower()):
                    module_path = gradle.parent
                    # Derive Gradle module path (relative to project/ for Gradle)
                    rel_path = module_path.relative_to(repo_root / "project")
                    gradle_path = ":" + str(rel_path).replace("/", ":")
                    candidates.append((module_path, gradle_path))
            except Exception:
                pass
    
    return candidates


def find_ios_app_sources(repo_root: Path) -> list[Path]:
    """Find iOS app source directories."""
    candidates = []
    project_dir = repo_root / "project"
    
    # Common iOS app directory patterns
    patterns = [
        "App/Sources",
        "App/Source",
        "iOS/Sources",
        "iOS/Source",
        "iosApp/iosApp",
        "*App/*App",
    ]
    
    for pattern in patterns:
        for match in project_dir.glob(pattern):
            if match.is_dir() and any(match.glob("*.swift")):
                candidates.append(match)
    
    return candidates


def detect_kmm_framework_name(gradle_file: Path) -> str:
    """Try to detect KMM framework name from build.gradle.kts."""
    try:
        content = gradle_file.read_text()
        
        # Look for baseName = "..." pattern
        import re
        match = re.search(r'baseName\s*=\s*["\'](\w+)["\']', content)
        if match:
            return match.group(1)
        
        # Look for framework { baseName = "..." }
        match = re.search(r'framework\s*\{[^}]*baseName\s*=\s*["\'](\w+)["\']', content, re.DOTALL)
        if match:
            return match.group(1)
    except Exception:
        pass
    
    return "SharedKit"


def get_xcode_schemes(workspace: Path) -> list[str]:
    """Get available Xcode schemes."""
    try:
        cmd = ["xcodebuild", "-list"]
        if workspace.suffix == ".xcworkspace":
            cmd.extend(["-workspace", str(workspace)])
        else:
            cmd.extend(["-project", str(workspace)])
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        schemes = []
        in_schemes = False
        for line in result.stdout.split("\n"):
            if "Schemes:" in line:
                in_schemes = True
                continue
            if in_schemes:
                scheme = line.strip()
                if scheme and not scheme.startswith("If no"):
                    schemes.append(scheme)
                if not scheme:
                    break
        
        return schemes
    except Exception:
        return []


def create_toggle_file(path: Path, template_type: str, dry_run: bool) -> bool:
    """Create a toggle file at the specified path."""
    templates_dir = Path(__file__).parent / "templates"
    
    template_map = {
        "swift_module": "SwiftModuleToggle.swift",
        "kotlin_module": "KotlinSharedToggle.kt",
        "ios_app": "iOSAppToggle.swift",
    }
    
    template_file = templates_dir / template_map.get(template_type, "")
    if not template_file.exists():
        print(f"  Warning: Template not found: {template_file}")
        return False
    
    if dry_run:
        print(f"  [DRY RUN] Would create: {path}")
        return True
    
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        content = template_file.read_text()
        
        # For Kotlin, try to detect package name
        if template_type == "kotlin_module":
            # Try to find an existing Kotlin file to get package
            for kt_file in path.parent.glob("*.kt"):
                try:
                    kt_content = kt_file.read_text()
                    import re
                    match = re.search(r'^package\s+([\w.]+)', kt_content, re.MULTILINE)
                    if match:
                        content = content.replace("package com.example.shared", f"package {match.group(1)}")
                        break
                except Exception:
                    pass
        
        path.write_text(content)
        print(f"  Created: {path}")
        return True
    except Exception as e:
        print(f"  Error creating {path}: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Set up project for iOS/KMM benchmarks")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be done without making changes")
    args = parser.parse_args()
    
    repo_root = Path.cwd()
    
    print("=" * 60)
    print("iOS/KMM Benchmark Project Setup")
    print("=" * 60)
    print(f"\nScanning: {repo_root}\n")
    
    # Find Xcode workspace
    workspaces = find_xcode_workspace(repo_root)
    if workspaces:
        print(f"Found Xcode workspace(s):")
        for ws in workspaces:
            print(f"  - {ws.name}")
            schemes = get_xcode_schemes(ws)
            if schemes:
                print(f"    Schemes: {', '.join(schemes[:5])}")
    else:
        print("No Xcode workspace/project found")
    
    # Find Swift modules
    swift_modules = find_swift_modules(repo_root)
    if swift_modules:
        print(f"\nFound Swift module(s):")
        for mod in swift_modules:
            print(f"  - {mod.relative_to(repo_root)}")
    
    # Find Kotlin modules
    kotlin_modules = find_kotlin_modules(repo_root)
    if kotlin_modules:
        print(f"\nFound Kotlin module(s):")
        for mod_path, gradle_path in kotlin_modules:
            framework_name = detect_kmm_framework_name(mod_path / "build.gradle.kts")
            print(f"  - {gradle_path} (framework: {framework_name})")
    
    # Find iOS app sources
    ios_sources = find_ios_app_sources(repo_root)
    if ios_sources:
        print(f"\nFound iOS app source(s):")
        for src in ios_sources:
            print(f"  - {src.relative_to(repo_root)}")
    
    # Suggest configuration
    print("\n" + "=" * 60)
    print("Suggested Configuration")
    print("=" * 60)
    
    config_lines = ["# Add these to your shell profile or run before benchmarking\n"]
    
    if workspaces:
        config_lines.append(f'export BENCH_WORKSPACE="{workspaces[0].name}"')
        schemes = get_xcode_schemes(workspaces[0])
        if schemes:
            # Prefer scheme without "Test" or "UI"
            app_schemes = [s for s in schemes if "Test" not in s and "UI" not in s]
            scheme = app_schemes[0] if app_schemes else schemes[0]
            config_lines.append(f'export BENCH_IOS_SCHEME="{scheme}"')
    
    if swift_modules:
        mod = swift_modules[0]
        config_lines.append(f'export BENCH_SWIFT_MODULE_TARGET="{mod.name}"')
        toggle_path = mod / "Sources" / "BenchToggle.swift"
        if not (mod / "Sources").exists():
            toggle_path = mod / "BenchToggle.swift"
        config_lines.append(f'export BENCH_SWIFT_TOGGLE_FILE="{toggle_path.relative_to(repo_root)}"')
    
    if kotlin_modules:
        mod_path, gradle_path = kotlin_modules[0]
        framework_name = detect_kmm_framework_name(mod_path / "build.gradle.kts")
        config_lines.append(f'export BENCH_KMM_MODULE="{gradle_path}"')
        config_lines.append(f'export BENCH_KMM_FRAMEWORK_NAME="{framework_name}"')
        toggle_path = mod_path / "src" / "commonMain" / "kotlin" / "BenchToggle.kt"
        config_lines.append(f'export BENCH_KOTLIN_TOGGLE_FILE="{toggle_path.relative_to(repo_root)}"')
    
    if ios_sources:
        toggle_path = ios_sources[0] / "BenchToggle.swift"
        config_lines.append(f'export BENCH_IOS_APP_TOGGLE_FILE="{toggle_path.relative_to(repo_root)}"')
    
    print("\n".join(config_lines))
    
    # Create toggle files
    print("\n" + "=" * 60)
    print("Creating Toggle Files")
    print("=" * 60)
    
    created_files = []
    
    if swift_modules:
        mod = swift_modules[0]
        toggle_path = mod / "Sources" / "BenchToggle.swift"
        if not (mod / "Sources").exists():
            toggle_path = mod / "BenchToggle.swift"
        if not toggle_path.exists():
            if create_toggle_file(toggle_path, "swift_module", args.dry_run):
                created_files.append(str(toggle_path.relative_to(repo_root)))
        else:
            print(f"  Exists: {toggle_path.relative_to(repo_root)}")
    
    if kotlin_modules:
        mod_path, _ = kotlin_modules[0]
        toggle_path = mod_path / "src" / "commonMain" / "kotlin" / "BenchToggle.kt"
        if not toggle_path.exists():
            if create_toggle_file(toggle_path, "kotlin_module", args.dry_run):
                created_files.append(str(toggle_path.relative_to(repo_root)))
        else:
            print(f"  Exists: {toggle_path.relative_to(repo_root)}")
    
    if ios_sources:
        toggle_path = ios_sources[0] / "BenchToggle.swift"
        if not toggle_path.exists():
            if create_toggle_file(toggle_path, "ios_app", args.dry_run):
                created_files.append(str(toggle_path.relative_to(repo_root)))
        else:
            print(f"  Exists: {toggle_path.relative_to(repo_root)}")
    
    # Summary
    print("\n" + "=" * 60)
    print("Next Steps")
    print("=" * 60)
    
    print("""
1. Review and apply the configuration above (add to ~/.zshrc or export before running)

2. Ensure toggle files are included in your build:
   - Swift files should be in Xcode targets
   - Kotlin files should be in source sets

3. Run the benchmark:
   python bench/run_bench.py --list                 # See available scenarios
   python bench/run_bench.py --scenarios swift_clean  # Test with one scenario
   python bench/run_bench.py                        # Run all scenarios

4. View results:
   cat bench/results/summary.md
""")
    
    if args.dry_run:
        print("(This was a dry run - no files were created)")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
