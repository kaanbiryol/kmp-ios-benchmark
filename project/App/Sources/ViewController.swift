import UIKit
import SharedSwift
import SharedKit

class ViewController: UIViewController {
    
    private let label = UILabel()
    
    override func viewDidLoad() {
        super.viewDidLoad()
        
        view.backgroundColor = .systemBackground
        
        // Use both SharedSwift (native Swift module) and SharedKit (KMM framework)
        let swiftValue = benchPublicFunction()
        // In KMM, top-level functions are exported as static methods on a Kt-suffixed class
        let kmmValue = BenchToggleKt.benchPublicFunction()
        
        // Configure label
        label.text = """
            iOS/KMM Benchmark App
            
            SharedSwift (Native): \(swiftValue)
            SharedKit (KMM): \(kmmValue)
            App: \(AppBenchToggle.currentVersion)
            """
        label.textAlignment = .center
        label.numberOfLines = 0
        label.font = .systemFont(ofSize: 18)
        label.translatesAutoresizingMaskIntoConstraints = false
        
        view.addSubview(label)
        
        NSLayoutConstraint.activate([
            label.centerXAnchor.constraint(equalTo: view.centerXAnchor),
            label.centerYAnchor.constraint(equalTo: view.centerYAnchor),
            label.leadingAnchor.constraint(greaterThanOrEqualTo: view.leadingAnchor, constant: 20),
            label.trailingAnchor.constraint(lessThanOrEqualTo: view.trailingAnchor, constant: -20),
        ])
    }
}
