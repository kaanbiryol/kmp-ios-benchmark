import Foundation

/// Benchmark toggle file for Swift module
/// This file contains toggleable code for measuring incremental builds.

// ============================================================================
// INTERNAL CHANGE TOGGLE
// Changing this affects only internal implementation (no public API change)
// ============================================================================

// BENCH_TOGGLE_START:swift_internal
// BENCH_STATE_A
private let benchInternalConstant = 42
// BENCH_STATE_B
// private let benchInternalConstant = 43
// BENCH_TOGGLE_END:swift_internal

// ============================================================================
// PUBLIC API CHANGE TOGGLE
// Changing this affects the public API (adding/removing a method)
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
// PUBLIC STRUCT
// ============================================================================

public struct BenchToggle {
    public init() {}
    
    public var value: Int {
        return benchInternalConstant
    }
    
    public func execute() -> Int {
        return benchPublicFunction()
    }
}
