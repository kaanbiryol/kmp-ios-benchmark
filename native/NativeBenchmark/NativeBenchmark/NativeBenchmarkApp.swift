import SwiftUI
import CoreModule
import FeatureAModule
import FeatureBModule

@main
struct NativeBenchmarkApp: App {
    
    init() {
        // Initialize modules
        FeatureB.initialize()
    }
    
    var body: some Scene {
        WindowGroup {
            ContentView()
        }
    }
}
