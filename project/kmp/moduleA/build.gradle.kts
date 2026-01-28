import org.jetbrains.kotlin.gradle.plugin.mpp.apple.XCFramework
import org.jetbrains.kotlin.gradle.plugin.mpp.Framework
import org.jetbrains.kotlin.gradle.plugin.mpp.KotlinNativeTarget

plugins {
    alias(libs.plugins.kotlinMultiplatform)
}

// Check if fast LLVM mode is enabled (skips optimization passes for faster debug builds)
val fastLlvm = findProperty("kotlin.native.llvm.fast")?.toString()?.toBoolean() ?: false

kotlin {
    // Create XCFramework for separate strategy (ModuleAKit)
    val xcfSeparate = XCFramework("ModuleAKit")
    
    // Create XCFramework for umbrella strategy (MultiModuleKit)
    val xcfUmbrella = XCFramework("MultiModuleKit")
    
    // iOS targets (removed iosX64 - not needed on Apple Silicon Macs)
    listOf(
        iosArm64(),
        iosSimulatorArm64()
    ).forEach { iosTarget ->
        iosTarget.binaries {
            // Separate framework (just this module + exports)
            framework("ModuleAKit") {
                baseName = "ModuleAKit"
                isStatic = true
                export(project(":kmp:moduleB"))
                xcfSeparate.add(this)
            }
            
            // Umbrella framework (all modules in one)
            framework("MultiModuleKit") {
                baseName = "MultiModuleKit"
                isStatic = true
                export(project(":kmp:moduleB"))
                export(project(":kmp:moduleC"))
                xcfUmbrella.add(this)
            }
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
            // Depend on moduleB (which depends on moduleC)
            api(project(":kmp:moduleB"))
        }
        
        commonTest.dependencies {
            implementation(libs.kotlin.test)
        }
    }
}

// Task to copy separate framework to expected location for iOS project
tasks.register<Copy>("copyModuleAFrameworkToProject") {
    dependsOn("linkModuleAKitDebugFrameworkIosSimulatorArm64")
    
    from(layout.buildDirectory.dir("bin/iosSimulatorArm64/ModuleAKitDebugFramework"))
    into(rootProject.layout.projectDirectory.dir("Frameworks"))
}

// Task to copy umbrella framework
tasks.register<Copy>("copyMultiModuleFrameworkToProject") {
    dependsOn("linkMultiModuleKitDebugFrameworkIosSimulatorArm64")
    
    from(layout.buildDirectory.dir("bin/iosSimulatorArm64/MultiModuleKitDebugFramework"))
    into(rootProject.layout.projectDirectory.dir("Frameworks"))
}

// Convenience task to build all separate frameworks for the multi-module scenario
tasks.register("buildAllSeparateFrameworks") {
    dependsOn(":kmp:moduleC:linkDebugFrameworkIosSimulatorArm64")
    dependsOn(":kmp:moduleB:linkDebugFrameworkIosSimulatorArm64")
    dependsOn("linkModuleAKitDebugFrameworkIosSimulatorArm64")
}

// Convenience task to build umbrella framework
tasks.register("buildUmbrellaFramework") {
    dependsOn("linkMultiModuleKitDebugFrameworkIosSimulatorArm64")
}
