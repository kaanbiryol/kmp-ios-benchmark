package com.example.modulea

import com.example.moduleb.ServiceValue
import com.example.moduleb.serviceProcess
import com.example.moduleb.serviceModuleVersion
import com.example.moduleb.serviceBenchValue

/**
 * ModuleAKit - Feature/top module in the KMM dependency chain
 * This is the top of the chain: ModuleA → ModuleB → ModuleC
 * Depends on ModuleBKit (which depends on ModuleCKit)
 */

/**
 * Feature result wrapper class
 */
class FeatureResult(
    val serviceValue: ServiceValue,
    val featureName: String,
    val timestamp: Long = currentTimeMillis()
) {
    val finalValue: Int
        get() = serviceValue.rawValue
}

/**
 * Get current time in milliseconds (platform-agnostic)
 */
expect fun currentTimeMillis(): Long

/**
 * Execute feature computation
 */
fun featureExecute(input: Int, name: String = "DefaultFeature"): FeatureResult {
    val service = serviceProcess(input)
    return FeatureResult(service, name)
}

/**
 * Execute batch feature computation
 */
fun featureBatchExecute(inputs: List<Int>, name: String = "BatchFeature"): List<FeatureResult> {
    return inputs.map { featureExecute(it, name) }
}

/**
 * Get the full module chain version
 */
fun featureModuleVersion(): String {
    return "ModuleAKit v1.0.0 (using ${serviceModuleVersion()})"
}

/**
 * Feature-level toggle accessor (traverses full chain)
 */
fun featureBenchValue(): Int {
    return serviceBenchValue()
}

/**
 * Aggregate computation through the full chain
 */
fun featureAggregateCompute(values: List<Int>): Int {
    val results = featureBatchExecute(values)
    return results.sumOf { it.finalValue }
}
