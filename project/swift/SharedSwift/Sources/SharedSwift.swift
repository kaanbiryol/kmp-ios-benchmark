import Foundation

/// SharedSwift module - A Swift framework used by the iOS app
/// This represents the "Swift-only" modular setup for benchmarking.

public final class SharedSwiftModule {
    public static let version = "1.0.0"
    
    public init() {}
    
    /// Example function that uses the benchmark toggle
    public func getValue() -> Int {
        return benchPublicFunction()
    }
    
    /// Example computation
    public func compute(_ input: Int) -> Int {
        return input * BenchToggle().value
    }
}
