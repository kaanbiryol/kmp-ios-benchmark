package com.example.modulec

/**
 * ModuleCKit - Core/leaf module in the KMM dependency chain
 * This is the bottom of the chain: ModuleA → ModuleB → ModuleC
 * Changes here trigger rebuilds in ModuleB and ModuleA
 */

/**
 * Core value wrapper class
 */
// BENCH_TOGGLE_START:modulec_kotlin_cascade
// BENCH_STATE_A
class CoreValue(val rawValue: Int) {
    fun doubled(): CoreValue {
        return CoreValue(rawValue * 2)
    }
}
// BENCH_STATE_B
// private const val cascadeTimestamp = __BENCH_TIMESTAMP__
// class CoreValue(val rawValue: Int) {
//     val cascadeMarker: Int = cascadeTimestamp  // Property, not constructor param - changes ABI
//     fun doubled(): CoreValue {
//         return CoreValue(rawValue * 2)
//     }
// }
// BENCH_TOGGLE_END:modulec_kotlin_cascade

/**
 * Core computation function
 */
fun coreCompute(input: Int): CoreValue {
    val toggleValue = coreBenchToggleValue()
    return CoreValue(input + toggleValue)
}

/**
 * Get the module version
 */
fun coreModuleVersion(): String {
    return "ModuleCKit v1.0.0"
}
