import org.jetbrains.kotlin.gradle.plugin.mpp.apple.XCFramework

plugins {
    alias(libs.plugins.kotlinMultiplatform)
}

// Check if fast LLVM mode is enabled (skips optimization passes for faster debug builds)
val fastLlvm = findProperty("kotlin.native.llvm.fast")?.toString()?.toBoolean() ?: false

kotlin {
    // Create XCFramework for this module
    val xcf = XCFramework("ModuleBKit")
    
    // iOS targets (removed iosX64 - not needed on Apple Silicon Macs)
    listOf(
        iosArm64(),
        iosSimulatorArm64()
    ).forEach { iosTarget ->
        iosTarget.binaries.framework {
            baseName = "ModuleBKit"
            isStatic = true
            // Export moduleC so it's accessible through this framework
            export(project(":kmp:moduleC"))
            xcf.add(this)
        }
        
        // Configure fast LLVM mode if enabled
        if (fastLlvm) {
            iosTarget.compilations.all {
                compileTaskProvider.configure {
                    compilerOptions {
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
            // Depend on moduleC (leaf module)
            api(project(":kmp:moduleC"))
        }
        
        commonTest.dependencies {
            implementation(libs.kotlin.test)
        }
    }
}

// Task to copy framework to expected location for iOS project
tasks.register<Copy>("copyModuleBFrameworkToProject") {
    dependsOn("linkDebugFrameworkIosSimulatorArm64")
    
    from(layout.buildDirectory.dir("bin/iosSimulatorArm64/debugFramework"))
    into(rootProject.layout.projectDirectory.dir("Frameworks"))
}
