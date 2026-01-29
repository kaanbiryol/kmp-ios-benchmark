package com.example.shared

/**
 * Benchmark toggle file for Kotlin shared module.
 * Copy this file to your shared module and update BENCH_KOTLIN_TOGGLE_FILE.
 *
 * This file contains toggleable code for measuring incremental builds.
 * The benchmark harness will switch between STATE_A and STATE_B to measure
 * the impact of internal vs public API changes on the iOS build.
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
// Changing this adds a new public method (affects Objective-C/Swift header)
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
// fun benchPublicFunctionV2(extra: String = ""): Int {
//     return benchInternalConstant + extra.length
// }
// BENCH_TOGGLE_END:kotlin_public

// ============================================================================
// PUBLIC CLASS (Exported to iOS)
// ============================================================================

/**
 * A class exported to iOS for benchmark purposes.
 * This class will be visible in the generated Objective-C header.
 */
class BenchToggle {
    /**
     * Returns the current benchmark value.
     */
    val value: Int
        get() = benchInternalConstant

    /**
     * Executes the public benchmark function.
     */
    fun execute(): Int {
        return benchPublicFunction()
    }
}
