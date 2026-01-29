#!/usr/bin/env python3
"""
Full iOS/KMM Build Benchmark Pipeline

This script runs the complete benchmark workflow:
1. Generate source code (Swift + Kotlin)
2. Add generated files to Xcode project (via Ruby xcodeproj)
3. Run benchmarks

Usage:
    python bench/full_bench.py                     # Run everything with defaults
    python bench/full_bench.py --files 50          # Generate 50 files per module
    python bench/full_bench.py --trials 3          # Run 3 trials per scenario
    python bench/full_bench.py --scenarios swift_clean,kmm_clean   # Run specific scenarios
    python bench/full_bench.py --skip-generate     # Skip code generation
    python bench/full_bench.py --skip-xcode        # Skip Xcode project setup
"""

import argparse
import subprocess
import sys
from pathlib import Path


def run_command(cmd: list[str], description: str, cwd: Path = None) -> bool:
    """Run a command and return success status."""
    print(f"\n{'='*60}")
    print(f"  {description}")
    print(f"{'='*60}")
    print(f"  Command: {' '.join(cmd)}\n")
    
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            check=False,
            text=True
        )
        if result.returncode != 0:
            print(f"\n  WARNING: Command exited with code {result.returncode}")
            return False
        return True
    except FileNotFoundError as e:
        print(f"\n  ERROR: Command not found: {e}")
        return False
    except Exception as e:
        print(f"\n  ERROR: {e}")
        return False


def check_ruby_xcodeproj() -> bool:
    """Check if Ruby xcodeproj gem is installed."""
    try:
        result = subprocess.run(
            ["ruby", "-e", "require 'xcodeproj'"],
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except Exception:
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Full iOS/KMM Build Benchmark Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python bench/full_bench.py                      # Full run with defaults
  python bench/full_bench.py --files 100          # More generated files
  python bench/full_bench.py --trials 5           # More benchmark trials
  python bench/full_bench.py --skip-generate      # Only Xcode setup + benchmark
  python bench/full_bench.py --scenarios swift    # Only Swift scenarios
        """
    )
    
    # Code generation options
    parser.add_argument(
        "--files", "-f",
        type=int,
        default=50,
        help="Number of files to generate per module (default: 50)"
    )
    parser.add_argument(
        "--multimodule",
        action="store_true",
        default=True,
        help="Generate multi-module files (default: True)"
    )
    parser.add_argument(
        "--no-multimodule",
        action="store_true",
        help="Skip multi-module file generation"
    )
    
    # Benchmark options
    parser.add_argument(
        "--trials", "-n",
        type=int,
        default=3,
        help="Number of benchmark trials (default: 3)"
    )
    parser.add_argument(
        "--scenarios", "-s",
        type=str,
        help="Comma-separated scenarios to run (e.g., swift_clean,kmm_clean or swift,kmm)"
    )
    parser.add_argument(
        "--warmup",
        type=int,
        default=1,
        help="Number of warmup runs (default: 1)"
    )
    
    # Skip options
    parser.add_argument(
        "--skip-generate",
        action="store_true",
        help="Skip code generation step"
    )
    parser.add_argument(
        "--skip-xcode",
        action="store_true",
        help="Skip Xcode project setup step"
    )
    parser.add_argument(
        "--skip-bench",
        action="store_true",
        help="Skip benchmark step (only generate and setup)"
    )
    
    # Other options
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without executing"
    )
    
    args = parser.parse_args()
    
    # Find paths
    script_dir = Path(__file__).parent.resolve()
    repo_root = script_dir.parent
    
    print("="*60)
    print("  Full iOS/KMM Build Benchmark Pipeline")
    print("="*60)
    print(f"  Repo root: {repo_root}")
    print(f"  Files per module: {args.files}")
    print(f"  Benchmark trials: {args.trials}")
    if args.scenarios:
        print(f"  Scenarios: {args.scenarios}")
    
    success = True
    
    # Step 1: Generate code
    if not args.skip_generate:
        generate_cmd = [
            sys.executable,
            str(script_dir / "generate_code.py"),
            "--swift-count", str(args.files),
            "--kotlin-count", str(args.files),
        ]
        
        if not args.no_multimodule:
            generate_cmd.extend([
                "--multimodule",
                "--multimodule-count", str(args.files)
            ])
        
        if args.dry_run:
            print(f"\n[DRY RUN] Would run: {' '.join(generate_cmd)}")
        else:
            if not run_command(generate_cmd, "Step 1: Generate Source Code", repo_root):
                print("WARNING: Code generation had issues, continuing...")
    else:
        print("\n  Skipping code generation (--skip-generate)")
    
    # Step 2: Add generated files to Xcode
    if not args.skip_xcode:
        # Check for Ruby xcodeproj
        if not check_ruby_xcodeproj():
            print("\n  ERROR: Ruby 'xcodeproj' gem not installed.")
            print("  Install with: gem install xcodeproj")
            print("  Skipping Xcode setup...")
        else:
            xcode_scripts = [
                # Add generated files to each Swift module
                (["ruby", str(script_dir / "xcode" / "add_generated_files.rb"), 
                  "SharedSwift", "swift/SharedSwift/Sources/Generated"], 
                 "Add generated files to SharedSwift"),
            ]
            
            if not args.no_multimodule:
                xcode_scripts.extend([
                    (["ruby", str(script_dir / "xcode" / "add_generated_files.rb"),
                      "ModuleASwift", "swift/ModuleASwift/Sources/Generated"],
                     "Add generated files to ModuleASwift"),
                    (["ruby", str(script_dir / "xcode" / "add_generated_files.rb"),
                      "ModuleBSwift", "swift/ModuleBSwift/Sources/Generated"],
                     "Add generated files to ModuleBSwift"),
                    (["ruby", str(script_dir / "xcode" / "add_generated_files.rb"),
                      "ModuleCSwift", "swift/ModuleCSwift/Sources/Generated"],
                     "Add generated files to ModuleCSwift"),
                ])
            
            for cmd, desc in xcode_scripts:
                if args.dry_run:
                    print(f"\n[DRY RUN] Would run: {' '.join(cmd)}")
                else:
                    run_command(cmd, f"Step 2: {desc}", repo_root)
    else:
        print("\n  Skipping Xcode setup (--skip-xcode)")
    
    # Step 3: Run benchmarks
    if not args.skip_bench:
        bench_cmd = [
            sys.executable,
            str(script_dir / "run_bench.py"),
            "--trials", str(args.trials),
            "--warmup", str(args.warmup),
        ]
        
        if args.scenarios:
            bench_cmd.extend(["--scenarios", args.scenarios])
        
        if args.dry_run:
            print(f"\n[DRY RUN] Would run: {' '.join(bench_cmd)}")
        else:
            if not run_command(bench_cmd, "Step 3: Run Benchmarks", repo_root):
                success = False
    else:
        print("\n  Skipping benchmarks (--skip-bench)")
    
    # Summary
    print("\n" + "="*60)
    print("  Pipeline Complete!")
    print("="*60)
    
    if not args.dry_run and not args.skip_bench:
        results_file = repo_root / "bench" / "results" / "summary.md"
        if results_file.exists():
            print(f"\n  Results: {results_file}")
            print(f"  View with: cat {results_file}")
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
