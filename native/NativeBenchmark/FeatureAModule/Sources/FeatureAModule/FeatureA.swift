import Foundation
import SwiftUI
import CoreModule

/// Feature A - demonstrates dependency on CoreModule.
/// This module provides user-related functionality.
public struct FeatureA {
    private static let tag = "FeatureA"
    
    public static func initialize() {
        CoreLogger.info(tag, "FeatureA initialized with id: \(CoreUtils.generateId())")
    }
    
    public static func processUser(userId: String) -> CoreResult<UserData> {
        CoreLogger.debug(tag, "Processing user: \(userId)")
        return .success(
            UserData(
                id: userId,
                name: "User \(userId)",
                createdAt: CoreUtils.formatTimestamp(millis: CoreUtils.currentTimeMillis())
            )
        )
    }
}

/// User data model for Feature A.
public struct UserData: Identifiable, Equatable {
    public let id: String
    public let name: String
    public let createdAt: String
    
    public init(id: String, name: String, createdAt: String) {
        self.id = id
        self.name = name
        self.createdAt = createdAt
    }
}

/// A view card displaying user information.
public struct UserCard: View {
    let userData: UserData
    
    public init(userData: UserData) {
        self.userData = userData
    }
    
    public var body: some View {
        CoreContainer {
            VStack(alignment: .leading, spacing: 4) {
                Text(userData.name)
                    .font(.headline)
                Text("ID: \(userData.id)")
                    .font(.caption)
                    .foregroundColor(.secondary)
                Text(userData.createdAt)
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding()
            .background(Color(.systemBackground))
            .cornerRadius(12)
            .shadow(radius: 2)
        }
    }
}

/// A screen showing a list of users.
public struct FeatureAScreen: View {
    @State private var users: [UserData] = []
    
    public init() {}
    
    public var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("Feature A - User Management")
                .font(.title2)
                .fontWeight(.bold)
            
            ForEach(users) { user in
                UserCard(userData: user)
            }
            
            Spacer()
        }
        .padding()
        .onAppear {
            loadUsers()
        }
    }
    
    private func loadUsers() {
        users = [
            FeatureA.processUser(userId: "user-001").data!,
            FeatureA.processUser(userId: "user-002").data!,
            FeatureA.processUser(userId: "user-003").data!
        ]
    }
}

/// ViewModel for Feature A
@MainActor
public class FeatureAViewModel: ObservableObject {
    @Published public var users: [UserData] = []
    @Published public var isLoading = false
    @Published public var errorMessage: String?
    
    public init() {}
    
    public func loadUsers() {
        isLoading = true
        
        // Simulate async loading
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.1) { [weak self] in
            self?.users = [
                FeatureA.processUser(userId: "user-001").data!,
                FeatureA.processUser(userId: "user-002").data!,
                FeatureA.processUser(userId: "user-003").data!,
                FeatureA.processUser(userId: "user-004").data!,
                FeatureA.processUser(userId: "user-005").data!
            ]
            self?.isLoading = false
        }
    }
    
    public func addUser() {
        let newId = "user-\(String(format: "%03d", users.count + 1))"
        if let userData = FeatureA.processUser(userId: newId).data {
            users.append(userData)
        }
    }
    
    public func removeUser(at index: Int) {
        guard index < users.count else { return }
        users.remove(at: index)
    }
}

#Preview {
    FeatureAScreen()
}
