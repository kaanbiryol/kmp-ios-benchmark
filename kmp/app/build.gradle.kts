plugins {
    kotlin("multiplatform")
}

kotlin {
    // iOS targets
    iosArm64()
    iosSimulatorArm64()
    
    listOf(
        iosArm64(),
        iosSimulatorArm64()
    ).forEach { iosTarget ->
        iosTarget.binaries.framework {
            baseName = "BenchmarkFramework"
            isStatic = true
            
            // Include all modules
            export(project(":kmp-core"))
            export(project(":kmp-feature-a"))
            export(project(":kmp-feature-b"))
        }
    }
    
    sourceSets {
        val commonMain by getting {
            dependencies {
                // Export modules so they're accessible from iOS
                api(project(":kmp-core"))
                api(project(":kmp-feature-a"))
                api(project(":kmp-feature-b"))
            }
        }
    }
}
