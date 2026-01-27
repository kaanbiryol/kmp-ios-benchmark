package com.example.shared

/**
 * SharedKit - Kotlin Multiplatform shared module
 * This represents the "KMM" setup for benchmarking.
 */
class SharedKit {
    
    /**
     * Returns a greeting message.
     */
    fun greeting(): String {
        return "Hello from SharedKit (Kotlin)!"
    }
    
    /**
     * Returns the platform name.
     */
    fun platform(): String {
        return getPlatformName()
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

/**
 * Returns the platform name - implemented per platform.
 */
expect fun getPlatformName(): String
