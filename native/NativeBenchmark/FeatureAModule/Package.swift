// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "FeatureAModule",
    platforms: [.iOS(.v15)],
    products: [
        .library(
            name: "FeatureAModule",
            targets: ["FeatureAModule"]
        ),
    ],
    dependencies: [
        .package(path: "../CoreModule"),
    ],
    targets: [
        .target(
            name: "FeatureAModule",
            dependencies: ["CoreModule"]
        ),
        .testTarget(
            name: "FeatureAModuleTests",
            dependencies: ["FeatureAModule"]
        ),
    ]
)
