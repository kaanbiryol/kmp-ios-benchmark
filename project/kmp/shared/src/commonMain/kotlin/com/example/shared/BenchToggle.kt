package com.example.shared

/**
 * Benchmark toggle file for Kotlin shared module.
 * This file contains toggleable code for measuring incremental builds.
 */

// ============================================================================
// INTERNAL CHANGE TOGGLE
// Changing this affects only internal implementation (not exported to iOS)
// ============================================================================

// BENCH_TOGGLE_START:kotlin_internal
// BENCH_STATE_A
private const val benchInternalConstant = 42
// BENCH_STATE_B
// private const val benchInternalConstant = __BENCH_TIMESTAMP__
// BENCH_TOGGLE_END:kotlin_internal

// ============================================================================
// PUBLIC API CHANGE TOGGLE
// Changing this affects the exported Objective-C/Swift header
// ============================================================================

// BENCH_TOGGLE_START:kotlin_public
// BENCH_STATE_A
fun benchPublicFunction(): Int {
    return benchInternalConstant
}
// BENCH_STATE_B
// fun benchPublicFunction(): Int {
//     return benchInternalConstant
// }
// fun benchPublicFunctionV2(extra: String = "__BENCH_TIMESTAMP__"): Int {
//     return benchInternalConstant + extra.length
// }
// BENCH_TOGGLE_END:kotlin_public

// ============================================================================
// PUBLIC CLASS (Exported to iOS)
// ============================================================================

/**
 * A class exported to iOS for benchmark purposes.
 */
class BenchToggle {
    val value: Int
        get() = benchInternalConstant

    fun execute(): Int {
        return benchPublicFunction()
    }
}
