#!/bin/bash

# KMP iOS Complete Build & Run Script
# Automates the entire iOS development workflow without manual steps.

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
IOS_APP_DIR="${SCRIPT_DIR}/iosApp"
XCODE_PROJECT="${IOS_APP_DIR}/appDS.xcodeproj"
SCHEME="appDS"
SIMULATOR_NAME="${IOS_SIMULATOR:-iPhone 15 Pro}"
BUNDLE_ID="com.sixt.app.designsystem"

# Build configurations
BUILD_CONFIG="Debug"
DESTINATION_SIM="platform=iOS Simulator,name=${SIMULATOR_NAME}"
DESTINATION_DEVICE="generic/platform=iOS"

# Framework paths
FRAMEWORK_SIM_PATH="${SCRIPT_DIR}/build/bin/iosSimulatorArm64/debugFramework/appDS.framework"
FRAMEWORK_DEVICE_PATH="${SCRIPT_DIR}/build/bin/iosArm64/debugFramework/appDS.framework"

# Logging
log() {
    echo -e "${BLUE}[iOS]${NC} $1"
}

log_step() {
    echo -e "\n${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${CYAN}▶ $1${NC}"
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"
}

log_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

log_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Check prerequisites
check_prerequisites() {
    log_step "Checking prerequisites"
    
    # Check for Xcode
    if ! command -v xcodebuild &> /dev/null; then
        log_error "Xcode command line tools not found. Install with: xcode-select --install"
        exit 1
    fi
    log_success "Xcode command line tools found"
    
    # Check for xcrun
    if ! command -v xcrun &> /dev/null; then
        log_error "xcrun not found"
        exit 1
    fi
    log_success "xcrun found"
    
    # Check for Java (for Gradle)
    if ! command -v java &> /dev/null; then
        log_error "Java not found. Install JDK 17+ for Gradle"
        exit 1
    fi
    log_success "Java found: $(java -version 2>&1 | head -1)"
    
    # Check Xcode project exists
    if [ ! -d "${XCODE_PROJECT}" ]; then
        log_error "Xcode project not found at: ${XCODE_PROJECT}"
        exit 1
    fi
    log_success "Xcode project found"
}

# Build KMP framework
build_framework() {
    local target=$1
    log_step "Building KMP Framework for ${target}"
    
    cd "${PROJECT_ROOT}"
    
    local gradle_task
    if [ "$target" == "simulator" ]; then
        gradle_task=":appDS:linkDebugFrameworkIosSimulatorArm64"
    else
        gradle_task=":appDS:linkDebugFrameworkIosArm64"
    fi
    
    log "Running: ./gradlew ${gradle_task}"
    
    local start_time=$(date +%s)
    ./gradlew ${gradle_task} --build-cache
    local end_time=$(date +%s)
    local duration=$((end_time - start_time))
    
    log_success "Framework built in ${duration}s"
    
    # Verify framework exists
    local framework_path
    if [ "$target" == "simulator" ]; then
        framework_path="${FRAMEWORK_SIM_PATH}"
    else
        framework_path="${FRAMEWORK_DEVICE_PATH}"
    fi
    
    if [ -d "${framework_path}" ]; then
        local size=$(du -sh "${framework_path}" | cut -f1)
        log_success "Framework size: ${size}"
    else
        log_error "Framework not found at: ${framework_path}"
        exit 1
    fi
}

# Boot simulator - returns UDID via stdout, logs go to stderr
boot_simulator() {
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}" >&2
    echo -e "${CYAN}▶ Booting iOS Simulator${NC}" >&2
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n" >&2
    
    local sim_udid=""
    
    # Try to get currently booted simulator first
    sim_udid=$(xcrun simctl list devices booted 2>/dev/null | grep -oE '[A-F0-9-]{36}' | head -1 || true)
    
    if [ -n "$sim_udid" ]; then
        echo -e "${GREEN}✓ Using already booted simulator: ${sim_udid}${NC}" >&2
        echo "$sim_udid"
        return
    fi
    
    # Try to find the specified simulator
    sim_udid=$(xcrun simctl list devices available 2>/dev/null | grep "${SIMULATOR_NAME}" | head -1 | grep -oE '[A-F0-9-]{36}' || true)
    
    if [ -z "$sim_udid" ]; then
        echo -e "${YELLOW}⚠ Simulator '${SIMULATOR_NAME}' not found.${NC}" >&2
        echo -e "${BLUE}[iOS]${NC} Looking for any available iPhone simulator..." >&2
        
        # Try common simulator names
        for name in "iPhone 15 Pro" "iPhone 15" "iPhone 14 Pro" "iPhone 14" "iPhone SE"; do
            sim_udid=$(xcrun simctl list devices available 2>/dev/null | grep "$name" | head -1 | grep -oE '[A-F0-9-]{36}' || true)
            if [ -n "$sim_udid" ]; then
                echo -e "${BLUE}[iOS]${NC} Found: $name" >&2
                break
            fi
        done
    fi
    
    # Last resort: get any iPhone
    if [ -z "$sim_udid" ]; then
        sim_udid=$(xcrun simctl list devices available 2>/dev/null | grep "iPhone" | head -1 | grep -oE '[A-F0-9-]{36}' || true)
    fi
    
    if [ -z "$sim_udid" ]; then
        echo -e "${RED}✗ No iPhone simulator found!${NC}" >&2
        echo -e "${RED}✗ Please run: xcrun simctl list devices available${NC}" >&2
        echo -e "${RED}✗ Or open Xcode and run manually${NC}" >&2
        exit 1
    fi
    
    echo -e "${BLUE}[iOS]${NC} Using simulator: ${sim_udid}" >&2
    
    # Boot the simulator
    echo -e "${BLUE}[iOS]${NC} Booting simulator..." >&2
    xcrun simctl boot "$sim_udid" 2>/dev/null || true
    sleep 2
    
    # Open Simulator app
    open -a Simulator
    
    echo "$sim_udid"
}

# Find a valid simulator destination
find_simulator_destination() {
    # First check for booted simulator
    local booted_udid=$(xcrun simctl list devices booted 2>/dev/null | grep -oE '[A-F0-9-]{36}' | head -1 || true)
    if [ -n "$booted_udid" ]; then
        echo "id=${booted_udid}"
        return
    fi
    
    # Try to find any available iPhone simulator
    local sim_udid=""
    for name in "iPhone 15 Pro" "iPhone 15" "iPhone 14 Pro" "iPhone 14" "iPhone SE" "iPhone"; do
        sim_udid=$(xcrun simctl list devices available 2>/dev/null | grep "$name" | head -1 | grep -oE '[A-F0-9-]{36}' || true)
        if [ -n "$sim_udid" ]; then
            echo "id=${sim_udid}"
            return
        fi
    done
    
    # Fallback to generic destination
    echo "generic/platform=iOS Simulator"
}

# Build iOS app with xcodebuild
build_ios_app() {
    local target=$1
    log_step "Building iOS App for ${target}"
    
    cd "${IOS_APP_DIR}"
    
    local destination
    local derived_data="${SCRIPT_DIR}/build/DerivedData"
    
    if [ "$target" == "simulator" ]; then
        destination=$(find_simulator_destination)
    else
        destination="${DESTINATION_DEVICE}"
    fi
    
    log "Building with xcodebuild..."
    log "Destination: ${destination}"
    
    local start_time=$(date +%s)
    
    # Run xcodebuild with better error handling
    local build_result=0
    if command -v xcbeautify &> /dev/null; then
        xcodebuild \
            -project "appDS.xcodeproj" \
            -scheme "${SCHEME}" \
            -configuration "${BUILD_CONFIG}" \
            -destination "${destination}" \
            -derivedDataPath "${derived_data}" \
            -allowProvisioningUpdates \
            build \
            2>&1 | xcbeautify || build_result=$?
    else
        xcodebuild \
            -project "appDS.xcodeproj" \
            -scheme "${SCHEME}" \
            -configuration "${BUILD_CONFIG}" \
            -destination "${destination}" \
            -derivedDataPath "${derived_data}" \
            -allowProvisioningUpdates \
            build \
            2>&1 | grep -E "(error:|warning:|BUILD SUCCEEDED|BUILD FAILED|Compiling|Linking)" || build_result=$?
    fi
    
    local end_time=$(date +%s)
    local duration=$((end_time - start_time))
    
    # Check if app was actually built
    local app_path=$(find "${derived_data}" -name "*.app" -type d 2>/dev/null | head -1)
    if [ -z "$app_path" ]; then
        log_error "iOS app build failed! No .app found."
        log_error "Try running manually: open ${XCODE_PROJECT}"
        exit 1
    fi
    
    log_success "iOS app built in ${duration}s"
    log_success "App: ${app_path}"
}

# Install and run on simulator
run_on_simulator() {
    local sim_udid=$1
    log_step "Installing and Running on Simulator"
    
    log "Simulator UDID: ${sim_udid}"
    
    if [ -z "$sim_udid" ]; then
        log_error "No simulator UDID provided"
        exit 1
    fi
    
    local derived_data="${SCRIPT_DIR}/build/DerivedData"
    local app_path=$(find "${derived_data}" -name "*.app" -type d 2>/dev/null | head -1)
    
    if [ -z "$app_path" ]; then
        log_error "Built app not found in DerivedData"
        log "Checking: ${derived_data}"
        ls -la "${derived_data}/Build/Products/" 2>/dev/null || true
        exit 1
    fi
    
    log "App path: ${app_path}"
    
    # Make sure simulator is booted
    local state=$(xcrun simctl list devices 2>/dev/null | grep "$sim_udid" | grep "Booted" || true)
    if [ -z "$state" ]; then
        log "Booting simulator..."
        xcrun simctl boot "$sim_udid" 2>/dev/null || true
        sleep 3
    fi
    
    # Open Simulator app
    open -a Simulator
    sleep 1
    
    # Install app
    log "Installing app..."
    if ! xcrun simctl install "$sim_udid" "${app_path}"; then
        log_error "Failed to install app"
        exit 1
    fi
    log_success "App installed"
    
    # Launch app
    log "Launching app..."
    if ! xcrun simctl launch "$sim_udid" "${BUNDLE_ID}"; then
        log_error "Failed to launch app"
        exit 1
    fi
    log_success "App launched!"
}

# Clean build
clean_build() {
    log_step "Cleaning build artifacts"
    
    cd "${PROJECT_ROOT}"
    
    # Clean Gradle
    log "Cleaning Gradle..."
    ./gradlew :appDS:clean --quiet
    
    # Clean Xcode DerivedData
    log "Cleaning Xcode DerivedData..."
    rm -rf "${SCRIPT_DIR}/build/DerivedData"
    
    # Clean Xcode build folder
    cd "${IOS_APP_DIR}"
    xcodebuild clean -project "appDS.xcodeproj" -scheme "${SCHEME}" -quiet 2>/dev/null || true
    
    log_success "Clean complete"
}

# Print timing summary
print_summary() {
    local total_time=$1
    echo -e "\n${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}✓ Build & Run Complete!${NC}"
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "Total time: ${total_time}s"
    echo -e "App is now running on the iOS Simulator"
    echo ""
}

# Print help
print_help() {
    echo "KMP iOS Complete Build & Run Script"
    echo ""
    echo "Usage: $0 [COMMAND] [OPTIONS]"
    echo ""
    echo "Commands:"
    echo "  run           Build and run on iOS Simulator (default)"
    echo "  build         Build only (framework + iOS app)"
    echo "  framework     Build only the KMP framework"
    echo "  xcode         Build only the Xcode project"
    echo "  clean         Clean all build artifacts"
    echo "  open          Open Xcode project"
    echo ""
    echo "Options:"
    echo "  --device      Build for physical device (instead of simulator)"
    echo "  --release     Build release configuration"
    echo "  --clean       Clean before building"
    echo "  --simulator   Specify simulator name (default: '${SIMULATOR_NAME}')"
    echo "  --help        Show this help"
    echo ""
    echo "Examples:"
    echo "  $0                    # Build and run on simulator"
    echo "  $0 run --clean        # Clean, then build and run"
    echo "  $0 build --device     # Build for physical device"
    echo "  $0 framework          # Only build KMP framework"
    echo "  $0 open               # Open Xcode project"
}

# Main
main() {
    local command="run"
    local target="simulator"
    local do_clean=false
    
    # Parse arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            run|build|framework|xcode|clean|open)
                command=$1
                shift
                ;;
            --device)
                target="device"
                shift
                ;;
            --release)
                BUILD_CONFIG="Release"
                shift
                ;;
            --clean)
                do_clean=true
                shift
                ;;
            --simulator)
                SIMULATOR_NAME="$2"
                shift 2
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
    
    local start_time=$(date +%s)
    
    case $command in
        run)
            check_prerequisites
            if [ "$do_clean" = true ]; then
                clean_build
            fi
            build_framework "$target"
            if [ "$target" == "simulator" ]; then
                # Boot simulator first so xcodebuild can use it
                SIMULATOR_UDID=$(boot_simulator)
                build_ios_app "$target"
                run_on_simulator "$SIMULATOR_UDID"
            else
                build_ios_app "$target"
                log_success "Device build complete. Install via Xcode."
            fi
            ;;
        build)
            check_prerequisites
            if [ "$do_clean" = true ]; then
                clean_build
            fi
            build_framework "$target"
            build_ios_app "$target"
            ;;
        framework)
            check_prerequisites
            if [ "$do_clean" = true ]; then
                cd "${PROJECT_ROOT}" && ./gradlew :appDS:clean --quiet
            fi
            build_framework "$target"
            ;;
        xcode)
            check_prerequisites
            build_ios_app "$target"
            ;;
        clean)
            clean_build
            ;;
        open)
            log "Opening Xcode project..."
            open "${XCODE_PROJECT}"
            exit 0
            ;;
    esac
    
    local end_time=$(date +%s)
    local total_time=$((end_time - start_time))
    
    if [ "$command" != "clean" ] && [ "$command" != "open" ]; then
        print_summary $total_time
    fi
}

main "$@"
