import Foundation

/// Utility functions for SharedSwift module

public struct Utilities {
    public init() {}
    
    /// Format a number with thousands separator.
    public func formatNumber(_ value: Int) -> String {
        let reversed = String(String(value).reversed())
        var chunks: [String] = []
        var index = reversed.startIndex
        
        while index < reversed.endIndex {
            let nextIndex = reversed.index(index, offsetBy: 3, limitedBy: reversed.endIndex) ?? reversed.endIndex
            chunks.append(String(reversed[index..<nextIndex]))
            index = nextIndex
        }
        
        return String(chunks.joined(separator: ",").reversed())
    }
    
    /// Simple hash function
    public func simpleHash(_ input: String) -> Int {
        var hash = 0
        for char in input.unicodeScalars {
            hash = 31 &* hash &+ Int(char.value)
        }
        return hash
    }
    
    /// Check if a string is a valid email format (simple check).
    public func isValidEmail(_ email: String) -> Bool {
        return email.contains("@") && email.contains(".")
    }
}
