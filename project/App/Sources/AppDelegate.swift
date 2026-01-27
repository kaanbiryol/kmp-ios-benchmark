import UIKit
import SharedSwift

@main
class AppDelegate: UIResponder, UIApplicationDelegate {
    
    var window: UIWindow?
    
    func application(
        _ application: UIApplication,
        didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?
    ) -> Bool {
        
        // Use SharedSwift module
        let toggle = BenchToggle()
        print("SharedSwift value: \(toggle.value)")
        print("App version: \(AppBenchToggle.currentVersion)")
        
        // Set up window
        window = UIWindow(frame: UIScreen.main.bounds)
        window?.rootViewController = ViewController()
        window?.makeKeyAndVisible()
        
        return true
    }
}
