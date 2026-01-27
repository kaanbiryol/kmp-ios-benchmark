package com.example.shared

/**
 * Utility functions for SharedKit module.
 */
object Utilities {
    
    /**
     * Format a number with thousands separator.
     */
    fun formatNumber(value: Int): String {
        return value.toString()
            .reversed()
            .chunked(3)
            .joinToString(",")
            .reversed()
    }
    
    /**
     * Simple hash function.
     */
    fun simpleHash(input: String): Int {
        var hash = 0
        for (char in input) {
            hash = 31 * hash + char.code
        }
        return hash
    }
    
    /**
     * Check if a string is a valid email format (simple check).
     */
    fun isValidEmail(email: String): Boolean {
        return email.contains("@") && email.contains(".")
    }
}
