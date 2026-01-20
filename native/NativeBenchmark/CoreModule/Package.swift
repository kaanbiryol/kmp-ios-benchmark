// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "CoreModule",
    platforms: [.iOS(.v15)],
    products: [
        .library(
            name: "CoreModule",
            targets: ["CoreModule"]
        ),
    ],
    targets: [
        .target(
            name: "CoreModule",
            dependencies: []
        ),
        .testTarget(
            name: "CoreModuleTests",
            dependencies: ["CoreModule"]
        ),
    ]
)
