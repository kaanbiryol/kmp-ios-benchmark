import Foundation

/// ModuleCSwift - Core/leaf module in the Swift dependency chain
/// This is the bottom of the chain: ModuleA → ModuleB → ModuleC
/// Changes here should trigger rebuilds in ModuleB and ModuleA

// BENCH_TOGGLE_START:modulec_cascade
// BENCH_STATE_A
public struct CoreValue {
    public let rawValue: Int

    public init(_ value: Int) {
        self.rawValue = value
    }

    public func doubled() -> CoreValue {
        return CoreValue(rawValue * 2)
    }
}
// BENCH_STATE_B
// public struct CoreValue {
//     public let rawValue: Int
//     public let cascadeMarker: Int
//
//     public init(_ value: Int, cascadeMarker: Int = __BENCH_TIMESTAMP__) {
//         self.rawValue = value
//         self.cascadeMarker = cascadeMarker
//     }
//
//     public func doubled() -> CoreValue {
//         return CoreValue(rawValue * 2, cascadeMarker: cascadeMarker)
//     }
// }
// BENCH_TOGGLE_END:modulec_cascade

/// Core computation function
public func coreCompute(input: Int) -> CoreValue {
    let toggleValue = coreBenchToggleValue()
    return CoreValue(input + toggleValue)
}

/// Get the module version
public func coreModuleVersion() -> String {
    return "ModuleCSwift v1.0.0"
}
