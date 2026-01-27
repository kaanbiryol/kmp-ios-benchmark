import Foundation
import ModuleCSwift

/// ModuleBSwift - Service/middle module in the Swift dependency chain
/// This is the middle of the chain: ModuleA → ModuleB → ModuleC
/// Depends on ModuleCSwift

public struct ServiceValue {
    public let coreValue: CoreValue
    public let processed: Bool
    
    public init(core: CoreValue, processed: Bool = false) {
        self.coreValue = core
        self.processed = processed
    }
    
    public var rawValue: Int {
        return coreValue.rawValue
    }
}

/// Process input through the service layer
public func serviceProcess(input: Int) -> ServiceValue {
    let core = coreCompute(input: input)
    return ServiceValue(core: core, processed: true)
}

/// Chain multiple core computations
public func serviceChainedCompute(inputs: [Int]) -> [ServiceValue] {
    return inputs.map { serviceProcess(input: $0) }
}

/// Get the module version including dependency version
public func serviceModuleVersion() -> String {
    return "ModuleBSwift v1.0.0 (using \(coreModuleVersion()))"
}

/// Service-level toggle accessor
public func serviceBenchValue() -> Int {
    return coreBenchToggleValue()
}
