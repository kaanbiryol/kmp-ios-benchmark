import Foundation
import ModuleBSwift

/// ModuleASwift - Feature/top module in the Swift dependency chain
/// This is the top of the chain: ModuleA → ModuleB → ModuleC
/// Depends on ModuleBSwift (which depends on ModuleCSwift)

public struct FeatureResult {
    public let serviceValue: ServiceValue
    public let featureName: String
    public let timestamp: Date
    
    public init(service: ServiceValue, name: String) {
        self.serviceValue = service
        self.featureName = name
        self.timestamp = Date()
    }
    
    public var finalValue: Int {
        return serviceValue.rawValue
    }
}

/// Execute feature computation
public func featureExecute(input: Int, name: String = "DefaultFeature") -> FeatureResult {
    let service = serviceProcess(input: input)
    return FeatureResult(service: service, name: name)
}

/// Execute batch feature computation
public func featureBatchExecute(inputs: [Int], name: String = "BatchFeature") -> [FeatureResult] {
    return inputs.map { featureExecute(input: $0, name: name) }
}

/// Get the full module chain version
public func featureModuleVersion() -> String {
    return "ModuleASwift v1.0.0 (using \(serviceModuleVersion()))"
}

/// Feature-level toggle accessor (traverses full chain)
public func featureBenchValue() -> Int {
    return serviceBenchValue()
}

/// Aggregate computation through the full chain
public func featureAggregateCompute(values: [Int]) -> Int {
    let results = featureBatchExecute(inputs: values)
    return results.reduce(0) { $0 + $1.finalValue }
}
