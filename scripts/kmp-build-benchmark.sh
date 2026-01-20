#!/bin/bash

# KMP Multi-Module Build Benchmark Script
# This script measures build times for iOS framework compilation
# to help evaluate whether KMP makes sense for large-scale iOS development.

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Store results in appDS folder, not build/ (which gets deleted by gradle clean)
RESULTS_DIR="${SCRIPT_DIR}/benchmark-results"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
RESULTS_FILE="${RESULTS_DIR}/benchmark_${TIMESTAMP}.txt"

# Gradle tasks
CLEAN_TASK="clean"
IOS_SIM_TASK=":appDS:linkDebugFrameworkIosSimulatorArm64"
IOS_DEVICE_TASK=":appDS:linkDebugFrameworkIosArm64"
ANDROID_TASK=":appDS:assembleDebug"

# Test files for incremental builds
CORE_FILE="${PROJECT_ROOT}/features/kmp-core/src/commonMain/kotlin/com/sixt/one/kmp/core/CoreUtils.kt"
FEATURE_A_FILE="${PROJECT_ROOT}/features/kmp-feature-a/src/commonMain/kotlin/com/sixt/one/kmp/featurea/FeatureA.kt"
FEATURE_B_FILE="${PROJECT_ROOT}/features/kmp-feature-b/src/commonMain/kotlin/com/sixt/one/kmp/featureb/FeatureB.kt"

# Framework output path
FRAMEWORK_PATH="${PROJECT_ROOT}/appDS/build/bin/iosSimulatorArm64/debugFramework/appDS.framework"

# Helper functions
log() {
    echo -e "${BLUE}[BENCHMARK]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

write_result() {
    echo "$1" >> "${RESULTS_FILE}"
    echo "$1"
}

measure_time() {
    local start_time=$(date +%s)
    "$@"
    local end_time=$(date +%s)
    echo "$((end_time - start_time))"
}

get_framework_size() {
    if [ -d "${FRAMEWORK_PATH}" ]; then
        du -sh "${FRAMEWORK_PATH}" | cut -f1
    else
        echo "N/A"
    fi
}

touch_file() {
    local file="$1"
    if [ -f "$file" ]; then
        # Add a comment with timestamp to trigger recompilation
        echo "// Benchmark touch: $(date +%s)" >> "$file"
        log "Touched: $file"
    else
        log_warning "File not found: $file"
    fi
}

revert_touch() {
    local file="$1"
    if [ -f "$file" ]; then
        # Remove the last line (our touch comment)
        sed -i '' -e '$ d' "$file" 2>/dev/null || sed -i '$ d' "$file"
        log "Reverted: $file"
    fi
}

# Main benchmark functions
run_clean_build() {
    log "Running clean build..."
    
    cd "${PROJECT_ROOT}"
    
    # Clean
    ./gradlew ${CLEAN_TASK} --quiet
    
    # Measure iOS simulator build
    local duration=$(measure_time ./gradlew ${IOS_SIM_TASK} --build-cache)
    local framework_size=$(get_framework_size)
    
    write_result "Clean Build (iOS Simulator): ${duration}s"
    write_result "Framework Size: ${framework_size}"
}

run_incremental_leaf() {
    log "Running incremental build - Leaf module (kmp-core) change..."
    
    cd "${PROJECT_ROOT}"
    
    # Touch the leaf module file
    touch_file "${CORE_FILE}"
    
    # Measure rebuild
    local duration=$(measure_time ./gradlew ${IOS_SIM_TASK} --build-cache)
    
    # Revert the change
    revert_touch "${CORE_FILE}"
    
    write_result "Incremental Build (kmp-core change): ${duration}s"
}

run_incremental_intermediate() {
    log "Running incremental build - Intermediate module (kmp-feature-a) change..."
    
    cd "${PROJECT_ROOT}"
    
    # Touch the intermediate module file
    touch_file "${FEATURE_A_FILE}"
    
    # Measure rebuild
    local duration=$(measure_time ./gradlew ${IOS_SIM_TASK} --build-cache)
    
    # Revert the change
    revert_touch "${FEATURE_A_FILE}"
    
    write_result "Incremental Build (kmp-feature-a change): ${duration}s"
}

run_incremental_top() {
    log "Running incremental build - Top module (kmp-feature-b) change..."
    
    cd "${PROJECT_ROOT}"
    
    # Touch the top module file
    touch_file "${FEATURE_B_FILE}"
    
    # Measure rebuild
    local duration=$(measure_time ./gradlew ${IOS_SIM_TASK} --build-cache)
    
    # Revert the change
    revert_touch "${FEATURE_B_FILE}"
    
    write_result "Incremental Build (kmp-feature-b change): ${duration}s"
}

run_no_change_build() {
    log "Running no-change build (cache effectiveness)..."
    
    cd "${PROJECT_ROOT}"
    
    # Measure rebuild with no changes
    local duration=$(measure_time ./gradlew ${IOS_SIM_TASK} --build-cache)
    
    write_result "No-Change Build (cache test): ${duration}s"
}

run_android_comparison() {
    log "Running Android build for comparison..."
    
    cd "${PROJECT_ROOT}"
    
    # Clean Android
    ./gradlew :appDS:clean --quiet
    
    # Measure Android build
    local duration=$(measure_time ./gradlew ${ANDROID_TASK} --build-cache)
    
    write_result "Android Build (for comparison): ${duration}s"
}

print_summary() {
    echo ""
    echo "=============================================="
    echo "           BENCHMARK SUMMARY"
    echo "=============================================="
    echo ""
    cat "${RESULTS_FILE}"
    echo ""
    echo "=============================================="
    echo "Results saved to: ${RESULTS_FILE}"
    echo "=============================================="
}

print_help() {
    echo "KMP Multi-Module Build Benchmark"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  --all           Run all benchmarks (default)"
    echo "  --clean         Run only clean build benchmark"
    echo "  --incremental   Run only incremental build benchmarks"
    echo "  --no-change     Run only no-change build benchmark"
    echo "  --android       Include Android build comparison"
    echo "  --help          Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0              Run all benchmarks"
    echo "  $0 --clean      Run only clean build"
    echo "  $0 --incremental --android  Run incremental + Android comparison"
}

# Parse arguments
RUN_CLEAN=false
RUN_INCREMENTAL=false
RUN_NO_CHANGE=false
RUN_ANDROID=false
RUN_ALL=false

if [ $# -eq 0 ]; then
    RUN_ALL=true
fi

while [[ $# -gt 0 ]]; do
    case $1 in
        --all)
            RUN_ALL=true
            shift
            ;;
        --clean)
            RUN_CLEAN=true
            shift
            ;;
        --incremental)
            RUN_INCREMENTAL=true
            shift
            ;;
        --no-change)
            RUN_NO_CHANGE=true
            shift
            ;;
        --android)
            RUN_ANDROID=true
            shift
            ;;
        --help)
            print_help
            exit 0
            ;;
        *)
            log_error "Unknown option: $1"
            print_help
            exit 1
            ;;
    esac
done

# Main execution
main() {
    log "Starting KMP Multi-Module Build Benchmark"
    log "Project Root: ${PROJECT_ROOT}"
    log "Results will be saved to: ${RESULTS_FILE}"
    echo ""
    
    # Create results directory and file
    mkdir -p "${RESULTS_DIR}" || { log_error "Failed to create results directory"; exit 1; }
    : > "${RESULTS_FILE}" || { log_error "Failed to create results file"; exit 1; }
    
    # Write header
    write_result "=============================================="
    write_result "KMP Multi-Module Build Benchmark Results"
    write_result "Date: $(date)"
    write_result "=============================================="
    write_result ""
    write_result "Module Structure:"
    write_result "  appDS -> kmp-feature-b -> kmp-feature-a -> kmp-core"
    write_result "  appDS -> kmp-feature-b -> kmp-core (diamond)"
    write_result "  + existing: design-system, base-architecture, base-kmp, design-system-preview"
    write_result ""
    write_result "----------------------------------------------"
    write_result ""
    
    if [ "$RUN_ALL" = true ]; then
        run_clean_build
        run_no_change_build
        run_incremental_leaf
        run_incremental_intermediate
        run_incremental_top
        run_android_comparison
    else
        if [ "$RUN_CLEAN" = true ]; then
            run_clean_build
        fi
        if [ "$RUN_NO_CHANGE" = true ]; then
            run_no_change_build
        fi
        if [ "$RUN_INCREMENTAL" = true ]; then
            run_incremental_leaf
            run_incremental_intermediate
            run_incremental_top
        fi
        if [ "$RUN_ANDROID" = true ]; then
            run_android_comparison
        fi
    fi
    
    write_result ""
    write_result "----------------------------------------------"
    write_result ""
    write_result "Interpretation Guide:"
    write_result "- Clean Build: Time to build iOS framework from scratch"
    write_result "- No-Change Build: Should be very fast if caching works"
    write_result "- Incremental (leaf): Change in kmp-core should rebuild all dependent modules"
    write_result "- Incremental (intermediate): Change in kmp-feature-a should rebuild feature-a, feature-b, appDS"
    write_result "- Incremental (top): Change in kmp-feature-b should only rebuild feature-b, appDS"
    write_result ""
    write_result "Key Questions:"
    write_result "1. Is the clean build time acceptable for your team?"
    write_result "2. Are incremental builds fast enough for rapid iteration?"
    write_result "3. Is there significant difference between leaf vs top module changes?"
    write_result "4. How does iOS build time compare to Android?"
    
    print_summary
    
    log_success "Benchmark complete!"
}

main
