import SwiftUI
import CoreModule
import FeatureAModule
import FeatureBModule

struct ContentView: View {
    var body: some View {
        NavigationStack {
            CombinedDashboard()
                .navigationTitle("Native Benchmark")
        }
    }
}

#Preview {
    ContentView()
}
