#!/bin/bash
#
# iOS/KMM Build Benchmark Harness - Shell Wrapper
#
# This script provides a convenient shell interface to the Python benchmark runner.
# All arguments are passed through to the Python script.
#
# Usage:
#   ./bench/run_bench.sh                     # Run all scenarios
#   ./bench/run_bench.sh --scenarios swift   # Run Swift scenarios only
#   ./bench/run_bench.sh --scenarios kmm     # Run KMM scenarios only
#   ./bench/run_bench.sh --trials 5          # Use 5 trials
#   ./bench/run_bench.sh --list              # List available scenarios
#
# Environment variables (see bench/README.md for full list):
#   BENCH_WORKSPACE          - Path to .xcworkspace or .xcodeproj
#   BENCH_IOS_SCHEME         - Xcode scheme name
#   BENCH_NUM_TRIALS         - Number of trials (default: 7)
#   BENCH_DESTINATION        - Xcode build destination
#

set -euo pipefail

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# Change to repo root
cd "${REPO_ROOT}"

# Check for Python 3
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is required but not found."
    echo "Please install Python 3 and try again."
    exit 1
fi

# Check for xcodebuild
if ! command -v xcodebuild &> /dev/null; then
    echo "Error: xcodebuild is required but not found."
    echo "Please install Xcode and try again."
    exit 1
fi

# Print header
echo "========================================"
echo "iOS/KMM Build Benchmark Harness"
echo "========================================"
echo ""
echo "Repository: ${REPO_ROOT}"
echo "Python: $(python3 --version)"
echo "Xcode: $(xcodebuild -version | head -1)"
echo ""

# Run the Python benchmark script with all arguments passed through
exec python3 "${SCRIPT_DIR}/run_bench.py" "$@"
