import Foundation

/// Utility functions for SharedSwift module

public struct Utilities {
    public init() {}
    
    /// Format a number with thousands separator
    public func formatNumber(_ value: Int) -> String {
        let formatter = NumberFormatter()
        formatter.numberStyle = .decimal
        return formatter.string(from: NSNumber(value: value)) ?? String(value)
    }
    
    /// Get current timestamp
    public func currentTimestamp() -> String {
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy-MM-dd HH:mm:ss"
        return formatter.string(from: Date())
    }
    
    /// Simple hash function
    public func simpleHash(_ input: String) -> Int {
        var hash = 0
        for char in input.unicodeScalars {
            hash = 31 &* hash &+ Int(char.value)
        }
        return hash
    }
}
