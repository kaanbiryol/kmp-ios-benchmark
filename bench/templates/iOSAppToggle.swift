import Foundation

/// Benchmark toggle file for iOS app.
/// Copy this file to your iOS app target and update BENCH_IOS_APP_TOGGLE_FILE.
///
/// This file contains toggleable code for measuring incremental builds
/// when only the iOS app code changes (no framework changes).

// ============================================================================
// iOS APP CHANGE TOGGLE
// Changing this affects only the iOS app (not the shared framework)
// ============================================================================

// BENCH_TOGGLE_START:ios_app
// BENCH_STATE_A
private let appBenchConstant = "version_a"
// BENCH_STATE_B
// private let appBenchConstant = "__BENCH_TIMESTAMP__"
// BENCH_TOGGLE_END:ios_app

// ============================================================================
// APP TOGGLE STRUCT
// ============================================================================

struct AppBenchToggle {
    /// Returns the current app version string for benchmarking
    static var currentVersion: String {
        return appBenchConstant
    }
    
    /// Returns a description of the current state
    static var description: String {
        return "App Benchmark State: \(appBenchConstant)"
    }
}
