package com.example.modulec

/**
 * Benchmark toggle file for ModuleCKit (leaf module)
 * Changes here trigger cascade rebuilds in ModuleBKit and ModuleAKit
 */

// ============================================================================
// INTERNAL CHANGE TOGGLE
// Changing this affects only internal implementation (not exported to iOS)
// ============================================================================

// BENCH_TOGGLE_START:modulec_kotlin_internal
// BENCH_STATE_A
private const val moduleCInternalConstant = 888
// BENCH_STATE_B
// private const val moduleCInternalConstant = __BENCH_TIMESTAMP__
// BENCH_TOGGLE_END:modulec_kotlin_internal

// ============================================================================
// PUBLIC API CHANGE TOGGLE
// Changing this affects the exported Objective-C/Swift header
// ============================================================================

// BENCH_TOGGLE_START:modulec_kotlin_public
// BENCH_STATE_A
fun coreBenchToggleValue(): Int {
    return moduleCInternalConstant
}
// BENCH_STATE_B
// fun coreBenchToggleValue(): Int {
//     return moduleCInternalConstant
// }
// fun coreBenchToggleValueV2(extra: String = "__BENCH_TIMESTAMP__"): Int {
//     return moduleCInternalConstant + extra.length
// }
// BENCH_TOGGLE_END:modulec_kotlin_public

// ============================================================================
// PUBLIC CLASS (Exported to iOS)
// ============================================================================

/**
 * A class exported to iOS for benchmark purposes.
 */
class CoreBenchToggle {
    val value: Int
        get() = moduleCInternalConstant

    fun execute(): Int {
        return coreBenchToggleValue()
    }
}
