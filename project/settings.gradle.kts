pluginManagement {
    repositories {
        google()
        gradlePluginPortal()
        mavenCentral()
    }
}

dependencyResolutionManagement {
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "KMPBenchmark"
include(":kmp:shared")

// Multi-module chain for cascade build benchmarking
// Chain: moduleA → moduleB → moduleC (leaf)
include(":kmp:moduleC")  // Leaf module (no dependencies)
include(":kmp:moduleB")  // Depends on :kmp:moduleC
include(":kmp:moduleA")  // Depends on :kmp:moduleB (top of chain)
