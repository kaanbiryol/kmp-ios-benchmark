import Foundation
import SwiftUI

/// Core utility functions shared across all modules.
/// This module has no dependencies on other modules.
public struct CoreUtils {
    
    /// Generates a unique identifier for tracking purposes.
    public static func generateId() -> String {
        return "native-\(currentTimeMillis())"
    }
    
    /// Formats a timestamp for display.
    public static func formatTimestamp(millis: Int64) -> String {
        return "Time: \(millis)"
    }
    
    /// Returns current time in milliseconds.
    public static func currentTimeMillis() -> Int64 {
        return Int64(Date().timeIntervalSince1970 * 1000)
    }
}

/// A simple view wrapper that provides consistent padding.
public struct CoreContainer<Content: View>: View {
    let content: Content
    
    public init(@ViewBuilder content: () -> Content) {
        self.content = content()
    }
    
    public var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            content
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(16)
    }
}

/// Generic result wrapper for async operations.
public enum CoreResult<T> {
    case loading
    case success(T)
    case error(String)
    
    public var isLoading: Bool {
        if case .loading = self { return true }
        return false
    }
    
    public var isSuccess: Bool {
        if case .success = self { return true }
        return false
    }
    
    public var isError: Bool {
        if case .error = self { return true }
        return false
    }
    
    public var data: T? {
        if case .success(let value) = self { return value }
        return nil
    }
    
    public var errorMessage: String? {
        if case .error(let message) = self { return message }
        return nil
    }
}

/// Core logger for consistent logging across modules.
public struct CoreLogger {
    
    public static func debug(_ tag: String, _ message: String) {
        #if DEBUG
        print("[\(tag)] DEBUG: \(message)")
        #endif
    }
    
    public static func info(_ tag: String, _ message: String) {
        print("[\(tag)] INFO: \(message)")
    }
    
    public static func error(_ tag: String, _ message: String, error: Error? = nil) {
        if let error = error {
            print("[\(tag)] ERROR: \(message) - \(error.localizedDescription)")
        } else {
            print("[\(tag)] ERROR: \(message)")
        }
    }
}

/// Additional utility types to match KMP complexity
public struct CoreConfiguration {
    public let environment: String
    public let debugEnabled: Bool
    public let apiBaseUrl: String
    
    public init(environment: String, debugEnabled: Bool, apiBaseUrl: String) {
        self.environment = environment
        self.debugEnabled = debugEnabled
        self.apiBaseUrl = apiBaseUrl
    }
    
    public static let `default` = CoreConfiguration(
        environment: "development",
        debugEnabled: true,
        apiBaseUrl: "https://api.example.com"
    )
}

/// Observable state holder
@MainActor
public class CoreState<T>: ObservableObject {
    @Published public var value: T
    
    public init(_ initialValue: T) {
        self.value = initialValue
    }
    
    public func update(_ newValue: T) {
        self.value = newValue
    }
}
