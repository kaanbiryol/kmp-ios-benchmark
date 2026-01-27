plugins {
    // Root project plugins
    alias(libs.plugins.kotlinMultiplatform) apply false
}

// Clean task for root project
tasks.register<Delete>("clean") {
    delete(rootProject.layout.buildDirectory)
}
