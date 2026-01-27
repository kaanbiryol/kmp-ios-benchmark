import Foundation

/// ModuleCSwift - Core/leaf module in the Swift dependency chain
/// This is the bottom of the chain: ModuleA → ModuleB → ModuleC
/// Changes here should trigger rebuilds in ModuleB and ModuleA

public struct CoreValue {
    public let rawValue: Int
    
    public init(_ value: Int) {
        self.rawValue = value
    }
    
    public func doubled() -> CoreValue {
        return CoreValue(rawValue * 2)
    }
}

/// Core computation function
public func coreCompute(input: Int) -> CoreValue {
    let toggleValue = coreBenchToggleValue()
    return CoreValue(input + toggleValue)
}

/// Get the module version
public func coreModuleVersion() -> String {
    return "ModuleCSwift v1.0.0"
}
