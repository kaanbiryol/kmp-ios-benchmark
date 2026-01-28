import org.jetbrains.kotlin.gradle.plugin.mpp.apple.XCFramework
import org.jetbrains.kotlin.gradle.plugin.mpp.KotlinNativeTarget

plugins {
    alias(libs.plugins.kotlinMultiplatform)
}

// Check if fast LLVM mode is enabled (skips optimization passes for faster debug builds)
val fastLlvm = findProperty("kotlin.native.llvm.fast")?.toString()?.toBoolean() ?: false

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
        
        // Configure fast LLVM mode if enabled
        if (fastLlvm) {
            iosTarget.compilations.all {
                compileTaskProvider.configure {
                    compilerOptions {
                        // Skip LLVM optimization passes for faster debug builds
                        // This trades runtime performance for build speed
                        freeCompilerArgs.addAll(
                            "-Xllvm-module-passes=default<O0>",
                            "-Xllvm-lto-passes=internalize,globaldce,lto<O0>"
                        )
                    }
                }
            }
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
