package com.sixt.one.kmp.core

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

/**
 * Core utility functions shared across all KMP modules.
 * This module has no dependencies on other KMP modules.
 */
object CoreUtils {
    /**
     * Generates a unique identifier for tracking purposes.
     */
    fun generateId(): String = "kmp-${currentTimeMillis()}"

    /**
     * Formats a timestamp for display.
     */
    fun formatTimestamp(millis: Long): String {
        return "Time: $millis"
    }
}

/**
 * Platform-specific time provider.
 */
expect fun currentTimeMillis(): Long

/**
 * A simple composable wrapper that provides consistent padding.
 */
@Composable
fun CoreContainer(
    modifier: Modifier = Modifier,
    content: @Composable () -> Unit
) {
    Column(
        modifier = modifier
            .fillMaxWidth()
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        content()
    }
}

/**
 * Data class representing a core result wrapper.
 */
data class CoreResult<T>(
    val data: T?,
    val isLoading: Boolean = false,
    val error: String? = null
) {
    val isSuccess: Boolean get() = data != null && error == null
    val isError: Boolean get() = error != null

    companion object {
        fun <T> loading(): CoreResult<T> = CoreResult(data = null, isLoading = true)
        fun <T> success(data: T): CoreResult<T> = CoreResult(data = data)
        fun <T> error(message: String): CoreResult<T> = CoreResult(data = null, error = message)
    }
}

/**
 * Core logger for consistent logging across modules.
 */
object CoreLogger {
    fun debug(tag: String, message: String) {
        co.touchlab.kermit.Logger.d(tag) { message }
    }

    fun info(tag: String, message: String) {
        co.touchlab.kermit.Logger.i(tag) { message }
    }

    fun error(tag: String, message: String, throwable: Throwable? = null) {
        co.touchlab.kermit.Logger.e(tag, throwable) { message }
    }
}
