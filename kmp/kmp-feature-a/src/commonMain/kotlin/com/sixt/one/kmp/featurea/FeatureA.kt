package com.sixt.one.kmp.featurea

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.sixt.one.kmp.core.CoreContainer
import com.sixt.one.kmp.core.CoreLogger
import com.sixt.one.kmp.core.CoreResult
import com.sixt.one.kmp.core.CoreUtils

/**
 * Feature A - demonstrates dependency on kmp-core module.
 * This module provides user-related functionality.
 */
object FeatureA {
    private const val TAG = "FeatureA"

    fun initialize() {
        CoreLogger.info(TAG, "FeatureA initialized with id: ${CoreUtils.generateId()}")
    }

    fun processUser(userId: String): CoreResult<UserData> {
        CoreLogger.debug(TAG, "Processing user: $userId")
        return CoreResult.success(
            UserData(
                id = userId,
                name = "User $userId",
                createdAt = CoreUtils.formatTimestamp(com.sixt.one.kmp.core.currentTimeMillis())
            )
        )
    }
}

/**
 * User data model for Feature A.
 */
data class UserData(
    val id: String,
    val name: String,
    val createdAt: String
)

/**
 * A composable card displaying user information.
 */
@Composable
fun UserCard(
    userData: UserData,
    modifier: Modifier = Modifier
) {
    CoreContainer(modifier = modifier) {
        Card(
            modifier = Modifier.fillMaxWidth()
        ) {
            Column(
                modifier = Modifier.padding(16.dp)
            ) {
                Text(
                    text = userData.name,
                    style = MaterialTheme.typography.titleMedium
                )
                Spacer(modifier = Modifier.height(4.dp))
                Text(
                    text = "ID: ${userData.id}",
                    style = MaterialTheme.typography.bodySmall
                )
                Spacer(modifier = Modifier.height(4.dp))
                Text(
                    text = userData.createdAt,
                    style = MaterialTheme.typography.bodySmall
                )
            }
        }
    }
}

/**
 * A composable screen showing a list of users.
 */
@Composable
fun FeatureAScreen(
    modifier: Modifier = Modifier
) {
    var users by remember {
        mutableStateOf(
            listOf(
                FeatureA.processUser("user-001").data!!,
                FeatureA.processUser("user-002").data!!,
                FeatureA.processUser("user-003").data!!
            )
        )
    }

    Column(modifier = modifier.padding(16.dp)) {
        Text(
            text = "Feature A - User Management",
            style = MaterialTheme.typography.headlineSmall
        )
        Spacer(modifier = Modifier.height(16.dp))
        users.forEach { user ->
            UserCard(userData = user)
            Spacer(modifier = Modifier.height(8.dp))
        }
    }
}
