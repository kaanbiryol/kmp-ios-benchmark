package com.example.moduleb

import com.example.modulec.CoreValue
import com.example.modulec.coreCompute
import com.example.modulec.coreModuleVersion
import com.example.modulec.coreBenchToggleValue

/**
 * ModuleBKit - Service/middle module in the KMM dependency chain
 * This is the middle of the chain: ModuleA → ModuleB → ModuleC
 * Depends on ModuleCKit
 */

/**
 * Service value wrapper class
 */
class ServiceValue(
    val coreValue: CoreValue,
    val processed: Boolean = false
) {
    val rawValue: Int
        get() = coreValue.rawValue
}

/**
 * Process input through the service layer
 */
fun serviceProcess(input: Int): ServiceValue {
    val core = coreCompute(input)
    return ServiceValue(core, processed = true)
}

/**
 * Chain multiple core computations
 */
fun serviceChainedCompute(inputs: List<Int>): List<ServiceValue> {
    return inputs.map { serviceProcess(it) }
}

/**
 * Get the module version including dependency version
 */
fun serviceModuleVersion(): String {
    return "ModuleBKit v1.0.0 (using ${coreModuleVersion()})"
}

/**
 * Service-level toggle accessor
 */
fun serviceBenchValue(): Int {
    return coreBenchToggleValue()
}
