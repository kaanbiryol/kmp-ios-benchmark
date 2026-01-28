import org.jetbrains.kotlin.gradle.plugin.mpp.apple.XCFramework

plugins {
    alias(libs.plugins.kotlinMultiplatform)
}

kotlin {
    // Create XCFramework for this module
    val xcf = XCFramework("ModuleCKit")
    
    // iOS targets (removed iosX64 - not needed on Apple Silicon Macs)
    listOf(
        iosArm64(),
        iosSimulatorArm64()
    ).forEach { iosTarget ->
        iosTarget.binaries.framework {
            baseName = "ModuleCKit"
            isStatic = true
            xcf.add(this)
        }
    }
    
    sourceSets {
        commonMain.dependencies {
            // No dependencies - this is the leaf module
        }
        
        commonTest.dependencies {
            implementation(libs.kotlin.test)
        }
    }
}

// Task to copy framework to expected location for iOS project
tasks.register<Copy>("copyModuleCFrameworkToProject") {
    dependsOn("linkDebugFrameworkIosSimulatorArm64")
    
    from(layout.buildDirectory.dir("bin/iosSimulatorArm64/debugFramework"))
    into(rootProject.layout.projectDirectory.dir("Frameworks"))
}
