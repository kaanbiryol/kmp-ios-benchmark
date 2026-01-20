// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "FeatureBModule",
    platforms: [.iOS(.v15)],
    products: [
        .library(
            name: "FeatureBModule",
            targets: ["FeatureBModule"]
        ),
    ],
    dependencies: [
        // Diamond dependency: depends on both CoreModule AND FeatureAModule
        .package(path: "../CoreModule"),
        .package(path: "../FeatureAModule"),
    ],
    targets: [
        .target(
            name: "FeatureBModule",
            dependencies: ["CoreModule", "FeatureAModule"]
        ),
        .testTarget(
            name: "FeatureBModuleTests",
            dependencies: ["FeatureBModule"]
        ),
    ]
)
