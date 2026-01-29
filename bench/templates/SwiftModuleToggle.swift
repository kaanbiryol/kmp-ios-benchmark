import Foundation

/// Benchmark toggle file for Swift module.
/// Copy this file to your Swift module and update BENCH_SWIFT_TOGGLE_FILE.
///
/// This file contains toggleable code for measuring incremental builds.
/// The benchmark harness will switch between STATE_A and STATE_B to measure
/// the impact of internal vs public API changes.

// ============================================================================
// INTERNAL CHANGE TOGGLE
// Changing this affects only internal implementation (no public API change)
// ============================================================================

// BENCH_TOGGLE_START:swift_internal
// BENCH_STATE_A
private let benchInternalConstant = 42
// BENCH_STATE_B
// private let benchInternalConstant = __BENCH_TIMESTAMP__
// BENCH_TOGGLE_END:swift_internal

// ============================================================================
// PUBLIC API CHANGE TOGGLE  
// Changing this adds a new public method (API surface change)
// ============================================================================

// BENCH_TOGGLE_START:swift_public
// BENCH_STATE_A
public func benchPublicFunction() -> Int {
    return benchInternalConstant
}
// BENCH_STATE_B
// public func benchPublicFunction() -> Int {
//     return benchInternalConstant
// }
// public func benchPublicFunctionV2(extra: String = "") -> Int {
//     return benchInternalConstant + extra.count
// }
// BENCH_TOGGLE_END:swift_public

// ============================================================================
// PUBLIC API (Struct/Class)
// ============================================================================

public struct BenchToggle {
    public init() {}
    
    /// Returns the current benchmark value
    public var value: Int {
        return benchInternalConstant
    }
    
    /// Call the public benchmark function
    public func execute() -> Int {
        return benchPublicFunction()
    }
}
