import org.jetbrains.kotlin.gradle.plugin.mpp.apple.XCFramework

plugins {
    alias(libs.plugins.kotlinMultiplatform)
}

kotlin {
    // Create XCFramework
    val xcf = XCFramework("SharedKit")
    
    // iOS targets (removed iosX64 - not needed on Apple Silicon Macs)
    listOf(
        iosArm64(),
        iosSimulatorArm64()
    ).forEach { iosTarget ->
        iosTarget.binaries.framework {
            baseName = "SharedKit"
            isStatic = true
            xcf.add(this)
        }
    }
    
    sourceSets {
        commonMain.dependencies {
            // Add common dependencies here
        }
        
        commonTest.dependencies {
            implementation(libs.kotlin.test)
        }
        
        iosMain.dependencies {
            // Add iOS-specific dependencies here
        }
    }
}

// Task to copy framework to expected location for iOS project
tasks.register<Copy>("copyFrameworkToProject") {
    dependsOn("linkDebugFrameworkIosSimulatorArm64")
    
    from(layout.buildDirectory.dir("bin/iosSimulatorArm64/debugFramework"))
    into(rootProject.layout.projectDirectory.dir("Frameworks"))
}
