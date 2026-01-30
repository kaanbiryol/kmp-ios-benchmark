package com.example.shared

/**
 * SharedKit - Kotlin Multiplatform shared module
 * This represents the "KMM" setup for benchmarking.
 */
class SharedKit {
    companion object {
        const val version: String = "1.0.0"
    }
    
    /**
     * Returns a computed value using the benchmark toggle.
     */
    fun getValue(): Int {
        return benchPublicFunction()
    }
    
    /**
     * Performs a simple computation.
     */
    fun compute(input: Int): Int {
        return input * BenchToggle().value
    }
}
