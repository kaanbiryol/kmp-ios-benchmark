#!/bin/bash

# iOS Build Comparison Benchmark: Native iOS vs KMP
# Compares build times for native Swift/SPM project vs KMP/Kotlin project

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m'
BOLD='\033[1m'

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
RESULTS_DIR="${SCRIPT_DIR}/benchmark-results"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
RESULTS_FILE="${RESULTS_DIR}/comparison_${TIMESTAMP}.txt"

# Native iOS paths
NATIVE_PROJECT_DIR="${SCRIPT_DIR}/iosApp/NativeBenchmark"
NATIVE_PROJECT="${NATIVE_PROJECT_DIR}/NativeBenchmark.xcodeproj"
NATIVE_SCHEME="NativeBenchmark"
NATIVE_CORE_FILE="${NATIVE_PROJECT_DIR}/CoreModule/Sources/CoreModule/CoreUtils.swift"
NATIVE_FEATURE_A_FILE="${NATIVE_PROJECT_DIR}/FeatureAModule/Sources/FeatureAModule/FeatureA.swift"
NATIVE_FEATURE_B_FILE="${NATIVE_PROJECT_DIR}/FeatureBModule/Sources/FeatureBModule/FeatureB.swift"

# KMP paths
KMP_CORE_FILE="${PROJECT_ROOT}/features/kmp-core/src/commonMain/kotlin/com/sixt/one/kmp/core/CoreUtils.kt"
KMP_FEATURE_A_FILE="${PROJECT_ROOT}/features/kmp-feature-a/src/commonMain/kotlin/com/sixt/one/kmp/featurea/FeatureA.kt"
KMP_FEATURE_B_FILE="${PROJECT_ROOT}/features/kmp-feature-b/src/commonMain/kotlin/com/sixt/one/kmp/featureb/FeatureB.kt"

# Build destination
DESTINATION="platform=iOS Simulator,name=iPhone 15 Pro"

# Results storage (simple variables instead of associative arrays for bash 3 compatibility)
NATIVE_CLEAN=0
NATIVE_NO_CHANGE=0
NATIVE_TOUCH_CORE=0
NATIVE_TOUCH_FEATURE_A=0
NATIVE_TOUCH_FEATURE_B=0

KMP_CLEAN=0
KMP_NO_CHANGE=0
KMP_TOUCH_CORE=0
KMP_TOUCH_FEATURE_A=0
KMP_TOUCH_FEATURE_B=0

# Create results directory
mkdir -p "${RESULTS_DIR}"
: > "${RESULTS_FILE}"

# Logging functions
log() {
    echo -e "${BLUE}[BENCHMARK]${NC} $1"
}

log_native() {
    echo -e "${GREEN}[NATIVE]${NC} $1"
}

log_kmp() {
    echo -e "${MAGENTA}[KMP]${NC} $1"
}

log_success() {
    echo -e "${GREEN}✓${NC} $1"
}

log_error() {
    echo -e "${RED}✗${NC} $1"
}

write_result() {
    echo "$1" | tee -a "${RESULTS_FILE}"
}

# Measure build time
measure_time() {
    local start=$(date +%s)
    "$@" > /dev/null 2>&1
    local end=$(date +%s)
    echo $((end - start))
}

# Touch a file to trigger rebuild
touch_file() {
    local file="$1"
    if [ -f "$file" ]; then
        echo "// Benchmark touch: $(date +%s)" >> "$file"
    fi
}

# Revert touched file
revert_file() {
    local file="$1"
    if [ -f "$file" ]; then
        sed -i '' -e '$ d' "$file" 2>/dev/null || sed -i '$ d' "$file"
    fi
}

# Find available simulator
find_simulator() {
    local sim_udid=$(xcrun simctl list devices booted 2>/dev/null | grep -oE '[A-F0-9-]{36}' | head -1 || true)
    if [ -n "$sim_udid" ]; then
        echo "id=${sim_udid}"
    else
        sim_udid=$(xcrun simctl list devices available 2>/dev/null | grep "iPhone" | head -1 | grep -oE '[A-F0-9-]{36}' || true)
        if [ -n "$sim_udid" ]; then
            echo "id=${sim_udid}"
        else
            echo "generic/platform=iOS Simulator"
        fi
    fi
}

# ========================================
# Native iOS Benchmarks
# ========================================

run_native_clean_build() {
    log_native "Running clean build..."
    
    cd "${NATIVE_PROJECT_DIR}"
    
    # Clean
    xcodebuild clean -project "NativeBenchmark.xcodeproj" -scheme "${NATIVE_SCHEME}" -quiet 2>/dev/null || true
    
    # Build
    local dest=$(find_simulator)
    local duration=$(measure_time xcodebuild \
        -project "NativeBenchmark.xcodeproj" \
        -scheme "${NATIVE_SCHEME}" \
        -destination "${dest}" \
        -configuration Debug \
        build)
    
    NATIVE_CLEAN=$duration
    log_success "Native clean build: ${duration}s"
}

run_native_no_change() {
    log_native "Running no-change build..."
    
    cd "${NATIVE_PROJECT_DIR}"
    local dest=$(find_simulator)
    local duration=$(measure_time xcodebuild \
        -project "NativeBenchmark.xcodeproj" \
        -scheme "${NATIVE_SCHEME}" \
        -destination "${dest}" \
        -configuration Debug \
        build)
    
    NATIVE_NO_CHANGE=$duration
    log_success "Native no-change build: ${duration}s"
}

run_native_touch_core() {
    log_native "Running incremental build (touch Core)..."
    
    touch_file "${NATIVE_CORE_FILE}"
    
    cd "${NATIVE_PROJECT_DIR}"
    local dest=$(find_simulator)
    local duration=$(measure_time xcodebuild \
        -project "NativeBenchmark.xcodeproj" \
        -scheme "${NATIVE_SCHEME}" \
        -destination "${dest}" \
        -configuration Debug \
        build)
    
    revert_file "${NATIVE_CORE_FILE}"
    
    NATIVE_TOUCH_CORE=$duration
    log_success "Native touch Core: ${duration}s"
}

run_native_touch_feature_a() {
    log_native "Running incremental build (touch FeatureA)..."
    
    touch_file "${NATIVE_FEATURE_A_FILE}"
    
    cd "${NATIVE_PROJECT_DIR}"
    local dest=$(find_simulator)
    local duration=$(measure_time xcodebuild \
        -project "NativeBenchmark.xcodeproj" \
        -scheme "${NATIVE_SCHEME}" \
        -destination "${dest}" \
        -configuration Debug \
        build)
    
    revert_file "${NATIVE_FEATURE_A_FILE}"
    
    NATIVE_TOUCH_FEATURE_A=$duration
    log_success "Native touch FeatureA: ${duration}s"
}

run_native_touch_feature_b() {
    log_native "Running incremental build (touch FeatureB)..."
    
    touch_file "${NATIVE_FEATURE_B_FILE}"
    
    cd "${NATIVE_PROJECT_DIR}"
    local dest=$(find_simulator)
    local duration=$(measure_time xcodebuild \
        -project "NativeBenchmark.xcodeproj" \
        -scheme "${NATIVE_SCHEME}" \
        -destination "${dest}" \
        -configuration Debug \
        build)
    
    revert_file "${NATIVE_FEATURE_B_FILE}"
    
    NATIVE_TOUCH_FEATURE_B=$duration
    log_success "Native touch FeatureB: ${duration}s"
}

# ========================================
# KMP Benchmarks
# ========================================

run_kmp_clean_build() {
    log_kmp "Running clean build..."
    
    cd "${PROJECT_ROOT}"
    
    # Clean
    ./gradlew clean --quiet
    
    # Build iOS framework
    local duration=$(measure_time ./gradlew :appDS:linkDebugFrameworkIosSimulatorArm64 --build-cache)
    
    KMP_CLEAN=$duration
    log_success "KMP clean build: ${duration}s"
}

run_kmp_no_change() {
    log_kmp "Running no-change build..."
    
    cd "${PROJECT_ROOT}"
    local duration=$(measure_time ./gradlew :appDS:linkDebugFrameworkIosSimulatorArm64 --build-cache)
    
    KMP_NO_CHANGE=$duration
    log_success "KMP no-change build: ${duration}s"
}

run_kmp_touch_core() {
    log_kmp "Running incremental build (touch kmp-core)..."
    
    touch_file "${KMP_CORE_FILE}"
    
    cd "${PROJECT_ROOT}"
    local duration=$(measure_time ./gradlew :appDS:linkDebugFrameworkIosSimulatorArm64 --build-cache)
    
    revert_file "${KMP_CORE_FILE}"
    
    KMP_TOUCH_CORE=$duration
    log_success "KMP touch Core: ${duration}s"
}

run_kmp_touch_feature_a() {
    log_kmp "Running incremental build (touch kmp-feature-a)..."
    
    touch_file "${KMP_FEATURE_A_FILE}"
    
    cd "${PROJECT_ROOT}"
    local duration=$(measure_time ./gradlew :appDS:linkDebugFrameworkIosSimulatorArm64 --build-cache)
    
    revert_file "${KMP_FEATURE_A_FILE}"
    
    KMP_TOUCH_FEATURE_A=$duration
    log_success "KMP touch FeatureA: ${duration}s"
}

run_kmp_touch_feature_b() {
    log_kmp "Running incremental build (touch kmp-feature-b)..."
    
    touch_file "${KMP_FEATURE_B_FILE}"
    
    cd "${PROJECT_ROOT}"
    local duration=$(measure_time ./gradlew :appDS:linkDebugFrameworkIosSimulatorArm64 --build-cache)
    
    revert_file "${KMP_FEATURE_B_FILE}"
    
    KMP_TOUCH_FEATURE_B=$duration
    log_success "KMP touch FeatureB: ${duration}s"
}

# ========================================
# Results & Comparison
# ========================================

calculate_diff() {
    local native=$1
    local kmp=$2
    
    if [ "$native" -eq 0 ]; then
        echo "N/A"
    else
        local diff=$(( (kmp - native) * 100 / native ))
        if [ $diff -ge 0 ]; then
            echo "+${diff}%"
        else
            echo "${diff}%"
        fi
    fi
}

print_row() {
    local label=$1
    local native=$2
    local kmp=$3
    local diff=$(calculate_diff $native $kmp)
    
    printf "║ %-21s │ %7ss │ %7ss │ %8s ║\n" "$label" "$native" "$kmp" "$diff"
}

generate_report() {
    write_result ""
    write_result "╔══════════════════════════════════════════════════════════════╗"
    write_result "║           iOS BUILD TIME COMPARISON: Native vs KMP           ║"
    write_result "╠══════════════════════════════════════════════════════════════╣"
    write_result "║ Date: $(date)"
    write_result "╠═══════════════════════╤═══════════╤════════════╤════════════╣"
    write_result "║ Scenario              │ Native    │ KMP        │ Diff       ║"
    write_result "╠═══════════════════════╪═══════════╪════════════╪════════════╣"
    
    # Print each comparison
    print_row "Clean build" "$NATIVE_CLEAN" "$KMP_CLEAN" | tee -a "${RESULTS_FILE}"
    print_row "No change (cache)" "$NATIVE_NO_CHANGE" "$KMP_NO_CHANGE" | tee -a "${RESULTS_FILE}"
    print_row "Touch Core (leaf)" "$NATIVE_TOUCH_CORE" "$KMP_TOUCH_CORE" | tee -a "${RESULTS_FILE}"
    print_row "Touch FeatureA (mid)" "$NATIVE_TOUCH_FEATURE_A" "$KMP_TOUCH_FEATURE_A" | tee -a "${RESULTS_FILE}"
    print_row "Touch FeatureB (top)" "$NATIVE_TOUCH_FEATURE_B" "$KMP_TOUCH_FEATURE_B" | tee -a "${RESULTS_FILE}"
    
    write_result "╚═══════════════════════╧═══════════╧════════════╧════════════╝"
    write_result ""
    write_result "Module Structure:"
    write_result "  App → FeatureB → FeatureA → Core"
    write_result "  App → FeatureB → Core (diamond dependency)"
    write_result ""
    write_result "Key Insights:"
    write_result "- Native iOS: SPM modules with incremental Swift compilation"
    write_result "- KMP: Kotlin/Native compiles to single framework (no incremental)"
    write_result "- 'Touch Core' shows cascade rebuild impact on dependent modules"
    write_result ""
    write_result "Recommendation:"
    
    if [ $KMP_TOUCH_CORE -gt $((NATIVE_TOUCH_CORE * 2)) ]; then
        write_result "⚠️  KMP incremental builds are significantly slower than native."
        write_result "    Consider if code sharing benefits outweigh slower iOS iteration."
    else
        write_result "✓ KMP build times are comparable to native iOS."
    fi
    
    write_result ""
    write_result "Results saved to: ${RESULTS_FILE}"
}

# ========================================
# Main
# ========================================

print_help() {
    echo "iOS Build Comparison Benchmark: Native iOS vs KMP"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  --all           Run all benchmarks (default)"
    echo "  --native-only   Run only native iOS benchmarks"
    echo "  --kmp-only      Run only KMP benchmarks"
    echo "  --help          Show this help"
}

main() {
    local run_native=true
    local run_kmp=true
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            --native-only)
                run_kmp=false
                shift
                ;;
            --kmp-only)
                run_native=false
                shift
                ;;
            --all)
                shift
                ;;
            --help|-h)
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
    
    echo ""
    echo -e "${BOLD}${CYAN}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BOLD}${CYAN}║     iOS BUILD TIME COMPARISON: Native iOS vs KMP             ║${NC}"
    echo -e "${BOLD}${CYAN}╚══════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    
    log "Project Root: ${PROJECT_ROOT}"
    log "Results will be saved to: ${RESULTS_FILE}"
    echo ""
    
    # Check prerequisites
    if [ "$run_native" = true ] && [ ! -d "${NATIVE_PROJECT}" ]; then
        log_error "Native project not found at: ${NATIVE_PROJECT}"
        log "Run the setup first or use --kmp-only"
        exit 1
    fi
    
    local start_time=$(date +%s)
    
    # Run native benchmarks
    if [ "$run_native" = true ]; then
        echo ""
        echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${GREEN}                    NATIVE iOS BENCHMARKS                    ${NC}"
        echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo ""
        
        run_native_clean_build
        run_native_no_change
        run_native_touch_core
        run_native_touch_feature_a
        run_native_touch_feature_b
    fi
    
    # Run KMP benchmarks
    if [ "$run_kmp" = true ]; then
        echo ""
        echo -e "${MAGENTA}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${MAGENTA}                      KMP iOS BENCHMARKS                     ${NC}"
        echo -e "${MAGENTA}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo ""
        
        run_kmp_clean_build
        run_kmp_no_change
        run_kmp_touch_core
        run_kmp_touch_feature_a
        run_kmp_touch_feature_b
    fi
    
    # Generate comparison report
    if [ "$run_native" = true ] && [ "$run_kmp" = true ]; then
        echo ""
        echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${CYAN}                     COMPARISON REPORT                        ${NC}"
        echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        generate_report
    fi
    
    local end_time=$(date +%s)
    local total=$((end_time - start_time))
    
    echo ""
    log_success "Benchmark completed in ${total}s"
}

main "$@"
