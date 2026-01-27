package com.example.modulec

/**
 * ModuleCKit - Core/leaf module in the KMM dependency chain
 * This is the bottom of the chain: ModuleA → ModuleB → ModuleC
 * Changes here trigger rebuilds in ModuleB and ModuleA
 */

/**
 * Core value wrapper class
 */
class CoreValue(val rawValue: Int) {
    fun doubled(): CoreValue {
        return CoreValue(rawValue * 2)
    }
}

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
