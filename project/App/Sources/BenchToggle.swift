import Foundation

/// Benchmark toggle file for iOS app
/// This file contains toggleable code for measuring incremental builds.

// BENCH_TOGGLE_START:ios_app
// BENCH_STATE_A
private let appBenchConstant = "version_a"
// BENCH_STATE_B
// private let appBenchConstant = "version_b"
// BENCH_TOGGLE_END:ios_app

struct AppBenchToggle {
    static var currentVersion: String {
        return appBenchConstant
    }
    
    static var description: String {
        return "App Benchmark State: \(appBenchConstant)"
    }
}
