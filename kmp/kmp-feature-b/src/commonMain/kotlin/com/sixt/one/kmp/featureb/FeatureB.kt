package com.sixt.one.kmp.featureb

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.sixt.one.kmp.core.CoreContainer
import com.sixt.one.kmp.core.CoreLogger
import com.sixt.one.kmp.core.CoreResult
import com.sixt.one.kmp.core.CoreUtils
import com.sixt.one.kmp.featurea.FeatureA
import com.sixt.one.kmp.featurea.UserCard
import com.sixt.one.kmp.featurea.UserData
import kotlin.math.roundToInt

/**
 * KMP-compatible price formatting extension.
 */
private fun Double.formatPrice(): String {
    val rounded = (this * 100).roundToInt() / 100.0
    val intPart = rounded.toInt()
    val decPart = ((rounded - intPart) * 100).roundToInt()
    return "$intPart.${decPart.toString().padStart(2, '0')}"
}

/**
 * Feature B - demonstrates diamond dependency pattern.
 * Depends on both kmp-core (directly) and kmp-feature-a.
 * This creates a diamond: appDS -> feature-b -> feature-a -> core
 *                         appDS -> feature-b -> core
 */
object FeatureB {
    private const val TAG = "FeatureB"

    fun initialize() {
        CoreLogger.info(TAG, "FeatureB initialized with id: ${CoreUtils.generateId()}")
        FeatureA.initialize() // Also initialize Feature A
    }

    fun createOrder(userId: String, items: List<String>): CoreResult<OrderData> {
        CoreLogger.debug(TAG, "Creating order for user: $userId with ${items.size} items")

        val userResult = FeatureA.processUser(userId)
        if (!userResult.isSuccess) {
            return CoreResult.error("Failed to process user")
        }

        return CoreResult.success(
            OrderData(
                orderId = CoreUtils.generateId(),
                user = userResult.data!!,
                items = items,
                createdAt = CoreUtils.formatTimestamp(com.sixt.one.kmp.core.currentTimeMillis()),
                total = items.size * 9.99
            )
        )
    }
}

/**
 * Order data model for Feature B.
 */
data class OrderData(
    val orderId: String,
    val user: UserData,
    val items: List<String>,
    val createdAt: String,
    val total: Double
)

/**
 * A composable card displaying order information.
 */
@Composable
fun OrderCard(
    orderData: OrderData,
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
                    text = "Order: ${orderData.orderId}",
                    style = MaterialTheme.typography.titleMedium
                )
                Spacer(modifier = Modifier.height(8.dp))

                // Show user info from Feature A
                Text(
                    text = "Customer: ${orderData.user.name}",
                    style = MaterialTheme.typography.bodyMedium
                )
                Spacer(modifier = Modifier.height(8.dp))

                Text(
                    text = "Items:",
                    style = MaterialTheme.typography.labelMedium
                )
                orderData.items.forEach { item ->
                    Text(
                        text = "  • $item",
                        style = MaterialTheme.typography.bodySmall
                    )
                }
                Spacer(modifier = Modifier.height(8.dp))

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Text(
                        text = orderData.createdAt,
                        style = MaterialTheme.typography.bodySmall
                    )
                    Text(
                        text = "Total: $${orderData.total.formatPrice()}",
                        style = MaterialTheme.typography.titleSmall
                    )
                }
            }
        }
    }
}

/**
 * A composable screen showing orders with user integration.
 */
@Composable
fun FeatureBScreen(
    modifier: Modifier = Modifier
) {
    var orders by remember {
        mutableStateOf(
            listOf(
                FeatureB.createOrder("user-001", listOf("Widget A", "Widget B")).data!!,
                FeatureB.createOrder("user-002", listOf("Gadget X", "Gadget Y", "Gadget Z")).data!!
            )
        )
    }

    Column(modifier = modifier.padding(16.dp)) {
        Text(
            text = "Feature B - Order Management",
            style = MaterialTheme.typography.headlineSmall
        )
        Spacer(modifier = Modifier.height(16.dp))

        orders.forEach { order ->
            OrderCard(orderData = order)
            Spacer(modifier = Modifier.height(8.dp))

            // Also show the user card from Feature A
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.End
            ) {
                Text(
                    text = "User Details:",
                    style = MaterialTheme.typography.labelSmall,
                    modifier = Modifier.align(Alignment.CenterVertically)
                )
                Spacer(modifier = Modifier.width(8.dp))
            }
            UserCard(userData = order.user)
            Spacer(modifier = Modifier.height(16.dp))
        }
    }
}

/**
 * Combined dashboard showing both Feature A and Feature B.
 */
@Composable
fun CombinedDashboard(
    modifier: Modifier = Modifier
) {
    var showFeatureA by remember { mutableStateOf(true) }

    Column(modifier = modifier.padding(16.dp)) {
        Text(
            text = "KMP Multi-Module Demo",
            style = MaterialTheme.typography.headlineMedium
        )
        Spacer(modifier = Modifier.height(16.dp))

        Row {
            Button(
                onClick = { showFeatureA = true }
            ) {
                Text("Feature A")
            }
            Spacer(modifier = Modifier.width(8.dp))
            Button(
                onClick = { showFeatureA = false }
            ) {
                Text("Feature B")
            }
        }

        Spacer(modifier = Modifier.height(16.dp))

        if (showFeatureA) {
            com.sixt.one.kmp.featurea.FeatureAScreen()
        } else {
            FeatureBScreen()
        }
    }
}
