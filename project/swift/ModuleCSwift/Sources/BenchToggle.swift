import Foundation

/// Benchmark toggle file for ModuleCSwift (leaf module)
/// Changes here trigger cascade rebuilds in ModuleBSwift and ModuleASwift

// ============================================================================
// INTERNAL CHANGE TOGGLE
// Changing this affects only internal implementation (no public API change)
// ============================================================================

// BENCH_TOGGLE_START:modulec_internal
// BENCH_STATE_A
private let moduleCInternalConstant = 100
// BENCH_STATE_B
// private let moduleCInternalConstant = __BENCH_TIMESTAMP__
// BENCH_TOGGLE_END:modulec_internal

// ============================================================================
// PUBLIC API CHANGE TOGGLE  
// Changing this affects the public API
// ============================================================================

// BENCH_TOGGLE_START:modulec_public
// BENCH_STATE_A
public func coreBenchToggleValue() -> Int {
    return moduleCInternalConstant
}
// BENCH_STATE_B
// public func coreBenchToggleValue() -> Int {
//     return moduleCInternalConstant
// }
// public func coreBenchToggleValueV2(extra: String = "__BENCH_TIMESTAMP__") -> Int {
//     return moduleCInternalConstant + extra.count
// }
// BENCH_TOGGLE_END:modulec_public

// ============================================================================
// PUBLIC STRUCT
// ============================================================================

public struct CoreBenchToggle {
    public init() {}
    
    public var value: Int {
        return moduleCInternalConstant
    }
    
    public func execute() -> Int {
        return coreBenchToggleValue()
    }
}
