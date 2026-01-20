import Foundation
import SwiftUI
import CoreModule
import FeatureAModule

/// Feature B - demonstrates diamond dependency pattern.
/// Depends on both CoreModule (directly) and FeatureAModule.
/// This creates a diamond: App -> FeatureB -> FeatureA -> Core
///                         App -> FeatureB -> Core
public struct FeatureB {
    private static let tag = "FeatureB"
    
    public static func initialize() {
        CoreLogger.info(tag, "FeatureB initialized with id: \(CoreUtils.generateId())")
        FeatureA.initialize() // Also initialize Feature A
    }
    
    public static func createOrder(userId: String, items: [String]) -> CoreResult<OrderData> {
        CoreLogger.debug(tag, "Creating order for user: \(userId) with \(items.count) items")
        
        let userResult = FeatureA.processUser(userId: userId)
        guard let user = userResult.data else {
            return .error("Failed to process user")
        }
        
        return .success(
            OrderData(
                orderId: CoreUtils.generateId(),
                user: user,
                items: items,
                createdAt: CoreUtils.formatTimestamp(millis: CoreUtils.currentTimeMillis()),
                total: Double(items.count) * 9.99
            )
        )
    }
}

/// Order data model for Feature B.
public struct OrderData: Identifiable, Equatable {
    public let orderId: String
    public let user: UserData
    public let items: [String]
    public let createdAt: String
    public let total: Double
    
    public var id: String { orderId }
    
    public init(orderId: String, user: UserData, items: [String], createdAt: String, total: Double) {
        self.orderId = orderId
        self.user = user
        self.items = items
        self.createdAt = createdAt
        self.total = total
    }
    
    public var formattedTotal: String {
        String(format: "%.2f", total)
    }
}

/// A view card displaying order information.
public struct OrderCard: View {
    let orderData: OrderData
    
    public init(orderData: OrderData) {
        self.orderData = orderData
    }
    
    public var body: some View {
        CoreContainer {
            VStack(alignment: .leading, spacing: 8) {
                Text("Order: \(orderData.orderId)")
                    .font(.headline)
                
                Text("Customer: \(orderData.user.name)")
                    .font(.subheadline)
                
                Text("Items:")
                    .font(.caption)
                    .fontWeight(.medium)
                
                ForEach(orderData.items, id: \.self) { item in
                    Text("  • \(item)")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
                
                HStack {
                    Text(orderData.createdAt)
                        .font(.caption)
                        .foregroundColor(.secondary)
                    
                    Spacer()
                    
                    Text("Total: $\(orderData.formattedTotal)")
                        .font(.subheadline)
                        .fontWeight(.semibold)
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding()
            .background(Color(.systemBackground))
            .cornerRadius(12)
            .shadow(radius: 2)
        }
    }
}

/// A screen showing orders with user integration.
public struct FeatureBScreen: View {
    @State private var orders: [OrderData] = []
    
    public init() {}
    
    public var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("Feature B - Order Management")
                .font(.title2)
                .fontWeight(.bold)
            
            ScrollView {
                LazyVStack(spacing: 16) {
                    ForEach(orders) { order in
                        OrderCard(orderData: order)
                        
                        // Also show the user card from Feature A
                        HStack {
                            Spacer()
                            Text("User Details:")
                                .font(.caption)
                                .foregroundColor(.secondary)
                        }
                        UserCard(userData: order.user)
                    }
                }
            }
        }
        .padding()
        .onAppear {
            loadOrders()
        }
    }
    
    private func loadOrders() {
        orders = [
            FeatureB.createOrder(userId: "user-001", items: ["Widget A", "Widget B"]).data!,
            FeatureB.createOrder(userId: "user-002", items: ["Gadget X", "Gadget Y", "Gadget Z"]).data!
        ]
    }
}

/// Combined dashboard showing both Feature A and Feature B.
public struct CombinedDashboard: View {
    @State private var showFeatureA = true
    
    public init() {}
    
    public var body: some View {
        VStack(spacing: 16) {
            Text("Native iOS Multi-Module Demo")
                .font(.title)
                .fontWeight(.bold)
            
            HStack(spacing: 12) {
                Button("Feature A") {
                    showFeatureA = true
                }
                .buttonStyle(.borderedProminent)
                .tint(showFeatureA ? .blue : .gray)
                
                Button("Feature B") {
                    showFeatureA = false
                }
                .buttonStyle(.borderedProminent)
                .tint(!showFeatureA ? .blue : .gray)
            }
            
            if showFeatureA {
                FeatureAScreen()
            } else {
                FeatureBScreen()
            }
        }
        .padding()
    }
}

/// ViewModel for Feature B
@MainActor
public class FeatureBViewModel: ObservableObject {
    @Published public var orders: [OrderData] = []
    @Published public var isLoading = false
    
    public init() {}
    
    public func loadOrders() {
        isLoading = true
        
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.1) { [weak self] in
            self?.orders = [
                FeatureB.createOrder(userId: "user-001", items: ["Widget A", "Widget B"]).data!,
                FeatureB.createOrder(userId: "user-002", items: ["Gadget X", "Gadget Y", "Gadget Z"]).data!,
                FeatureB.createOrder(userId: "user-003", items: ["Item 1"]).data!
            ]
            self?.isLoading = false
        }
    }
    
    public func addOrder(userId: String, items: [String]) {
        if let order = FeatureB.createOrder(userId: userId, items: items).data {
            orders.append(order)
        }
    }
}

#Preview {
    CombinedDashboard()
}
