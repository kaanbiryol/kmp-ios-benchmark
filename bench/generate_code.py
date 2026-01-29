#!/usr/bin/env python3
"""
Generate additional source files to make benchmark results more meaningful.
This creates a realistic-sized codebase for build time comparison.
"""

import argparse
import os
import shutil
from pathlib import Path


def generate_swift_file(index: int, is_public: bool = True) -> str:
    """Generate a Swift source file with realistic code."""
    visibility = "public" if is_public else "internal"
    
    return f'''import Foundation

/// Generated module file {index:04d}
/// This file simulates a realistic Swift module component.

{visibility} struct Component{index:04d} {{
    {visibility} let id: String
    {visibility} let name: String
    {visibility} let value: Int
    {visibility} let createdAt: Date
    
    {visibility} init(id: String = UUID().uuidString, name: String = "Component{index:04d}", value: Int = {index}) {{
        self.id = id
        self.name = name
        self.value = value
        self.createdAt = Date()
    }}
    
    {visibility} func process() -> String {{
        return "Processing \\(name) with value \\(value)"
    }}
    
    {visibility} func compute(multiplier: Int) -> Int {{
        return value * multiplier + {index}
    }}
    
    {visibility} var description: String {{
        return "Component{index:04d}(id: \\(id), value: \\(value))"
    }}
}}

{visibility} class Service{index:04d} {{
    {visibility} static let shared = Service{index:04d}()
    
    private var components: [Component{index:04d}] = []
    private let queue = DispatchQueue(label: "service{index:04d}")
    
    private init() {{}}
    
    {visibility} func addComponent(_ component: Component{index:04d}) {{
        queue.async {{
            self.components.append(component)
        }}
    }}
    
    {visibility} func getComponents() -> [Component{index:04d}] {{
        return queue.sync {{ components }}
    }}
    
    {visibility} func processAll() -> [String] {{
        return getComponents().map {{ $0.process() }}
    }}
    
    {visibility} func computeTotal(multiplier: Int) -> Int {{
        return getComponents().reduce(0) {{ $0 + $1.compute(multiplier: multiplier) }}
    }}
}}

{visibility} enum Status{index:04d}: String, CaseIterable {{
    case pending = "pending"
    case processing = "processing"
    case completed = "completed"
    case failed = "failed"
    
    {visibility} var displayName: String {{
        switch self {{
        case .pending: return "Pending"
        case .processing: return "Processing"
        case .completed: return "Completed"
        case .failed: return "Failed"
        }}
    }}
    
    {visibility} var isTerminal: Bool {{
        switch self {{
        case .completed, .failed: return true
        default: return false
        }}
    }}
}}

{visibility} protocol Handler{index:04d} {{
    func handle(component: Component{index:04d}) -> Status{index:04d}
    func validate(component: Component{index:04d}) -> Bool
}}

extension Component{index:04d}: Equatable {{
    {visibility} static func == (lhs: Component{index:04d}, rhs: Component{index:04d}) -> Bool {{
        return lhs.id == rhs.id
    }}
}}

extension Component{index:04d}: Hashable {{
    {visibility} func hash(into hasher: inout Hasher) {{
        hasher.combine(id)
    }}
}}
'''


def generate_kotlin_file(index: int) -> str:
    """Generate a Kotlin source file with realistic multiplatform code."""
    
    return f'''package com.example.shared.generated

import kotlin.random.Random

/**
 * Generated module file {index:04d}
 * This file simulates a realistic Kotlin shared module component.
 */

data class Component{index:04d}(
    val id: String = "id-${{Random.nextInt(100000)}}",
    val name: String = "Component{index:04d}",
    val value: Int = {index},
    val createdAt: Long = 0L
) {{
    fun process(): String {{
        return "Processing $name with value $value"
    }}
    
    fun compute(multiplier: Int): Int {{
        return value * multiplier + {index}
    }}
    
    override fun toString(): String {{
        return "Component{index:04d}(id=$id, value=$value)"
    }}
}}

class Service{index:04d} private constructor() {{
    private val components = mutableListOf<Component{index:04d}>()
    
    fun addComponent(component: Component{index:04d}) {{
        components.add(component)
    }}
    
    fun getComponents(): List<Component{index:04d}> {{
        return components.toList()
    }}
    
    fun processAll(): List<String> {{
        return getComponents().map {{ it.process() }}
    }}
    
    fun computeTotal(multiplier: Int): Int {{
        return getComponents().sumOf {{ it.compute(multiplier) }}
    }}
    
    companion object {{
        val shared = Service{index:04d}()
    }}
}}

enum class Status{index:04d}(val displayName: String) {{
    PENDING("Pending"),
    PROCESSING("Processing"),
    COMPLETED("Completed"),
    FAILED("Failed");
    
    val isTerminal: Boolean
        get() = this == COMPLETED || this == FAILED
}}

interface Handler{index:04d} {{
    fun handle(component: Component{index:04d}): Status{index:04d}
    fun validate(component: Component{index:04d}): Boolean
}}

class DefaultHandler{index:04d} : Handler{index:04d} {{
    override fun handle(component: Component{index:04d}): Status{index:04d} {{
        return if (validate(component)) {{
            Status{index:04d}.COMPLETED
        }} else {{
            Status{index:04d}.FAILED
        }}
    }}
    
    override fun validate(component: Component{index:04d}): Boolean {{
        return component.value >= 0 && component.name.isNotEmpty()
    }}
}}

fun createComponent{index:04d}(name: String, value: Int): Component{index:04d} {{
    return Component{index:04d}(name = name, value = value)
}}

fun processComponent{index:04d}(component: Component{index:04d}): String {{
    val handler = DefaultHandler{index:04d}()
    val status = handler.handle(component)
    return "${{component.process()}} -> ${{status.displayName}}"
}}
'''


def generate_swift_files(output_dir: Path, count: int) -> int:
    """Generate Swift source files."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    generated = 0
    for i in range(1, count + 1):
        file_path = output_dir / f"Generated{i:04d}.swift"
        if not file_path.exists():
            content = generate_swift_file(i)
            file_path.write_text(content)
            generated += 1
    
    return generated


def generate_kotlin_files(output_dir: Path, count: int) -> int:
    """Generate Kotlin source files."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    generated = 0
    for i in range(1, count + 1):
        file_path = output_dir / f"Generated{i:04d}.kt"
        if not file_path.exists():
            content = generate_kotlin_file(i)
            file_path.write_text(content)
            generated += 1
    
    return generated


def remove_generated_files(output_dir: Path, pattern: str) -> int:
    """Remove generated files matching a pattern from a directory."""
    if not output_dir.exists():
        return 0

    removed = 0
    for file_path in output_dir.glob(pattern):
        if file_path.is_file():
            file_path.unlink()
            removed += 1

    return removed


def clean_swift_output_dir(output_dir: Path) -> None:
    """Clean generated Swift files without removing non-generated sources."""
    if not output_dir.exists():
        return

    if output_dir.name == "Generated":
        shutil.rmtree(output_dir)
        print(f"Removed: {output_dir}")
        return

    removed = remove_generated_files(output_dir, "Generated*.swift")
    if removed:
        print(f"Removed: {removed} Swift files from {output_dir}")

    generated_dir = output_dir / "Generated"
    if generated_dir.exists():
        shutil.rmtree(generated_dir)
        print(f"Removed: {generated_dir}")


def clean_kotlin_output_dir(output_dir: Path) -> None:
    """Clean generated Kotlin files without removing non-generated sources."""
    if not output_dir.exists():
        return

    if output_dir.name.lower() == "generated":
        shutil.rmtree(output_dir)
        print(f"Removed: {output_dir}")
        return

    removed = remove_generated_files(output_dir, "Generated*.kt")
    if removed:
        print(f"Removed: {removed} Kotlin files from {output_dir}")

    generated_dir = output_dir / "generated"
    if generated_dir.exists():
        shutil.rmtree(generated_dir)
        print(f"Removed: {generated_dir}")


def generate_kotlin_file_with_package(index: int, package: str) -> str:
    """Generate a Kotlin source file with a specific package."""
    
    return f'''package {package}

import kotlin.random.Random

/**
 * Generated module file {index:04d}
 * This file simulates a realistic Kotlin shared module component.
 */

data class Component{index:04d}(
    val id: String = "id-${{Random.nextInt(100000)}}",
    val name: String = "Component{index:04d}",
    val value: Int = {index},
    val createdAt: Long = 0L
) {{
    fun process(): String {{
        return "Processing $name with value $value"
    }}
    
    fun compute(multiplier: Int): Int {{
        return value * multiplier + {index}
    }}
    
    override fun toString(): String {{
        return "Component{index:04d}(id=$id, value=$value)"
    }}
}}

class Service{index:04d} private constructor() {{
    private val components = mutableListOf<Component{index:04d}>()
    
    fun addComponent(component: Component{index:04d}) {{
        components.add(component)
    }}
    
    fun getComponents(): List<Component{index:04d}> {{
        return components.toList()
    }}
    
    fun processAll(): List<String> {{
        return getComponents().map {{ it.process() }}
    }}
    
    fun computeTotal(multiplier: Int): Int {{
        return getComponents().sumOf {{ it.compute(multiplier) }}
    }}
    
    companion object {{
        val shared = Service{index:04d}()
    }}
}}

enum class Status{index:04d}(val displayName: String) {{
    PENDING("Pending"),
    PROCESSING("Processing"),
    COMPLETED("Completed"),
    FAILED("Failed");
    
    val isTerminal: Boolean
        get() = this == COMPLETED || this == FAILED
}}

interface Handler{index:04d} {{
    fun handle(component: Component{index:04d}): Status{index:04d}
    fun validate(component: Component{index:04d}): Boolean
}}

class DefaultHandler{index:04d} : Handler{index:04d} {{
    override fun handle(component: Component{index:04d}): Status{index:04d} {{
        return if (validate(component)) {{
            Status{index:04d}.COMPLETED
        }} else {{
            Status{index:04d}.FAILED
        }}
    }}
    
    override fun validate(component: Component{index:04d}): Boolean {{
        return component.value >= 0 && component.name.isNotEmpty()
    }}
}}

fun createComponent{index:04d}(name: String, value: Int): Component{index:04d} {{
    return Component{index:04d}(name = name, value = value)
}}

fun processComponent{index:04d}(component: Component{index:04d}): String {{
    val handler = DefaultHandler{index:04d}()
    val status = handler.handle(component)
    return "${{component.process()}} -> ${{status.displayName}}"
}}
'''


def generate_kotlin_files_with_package(output_dir: Path, count: int, package: str) -> int:
    """Generate Kotlin source files with a specific package."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    generated = 0
    for i in range(1, count + 1):
        file_path = output_dir / f"Generated{i:04d}.kt"
        if not file_path.exists():
            content = generate_kotlin_file_with_package(i, package)
            file_path.write_text(content)
            generated += 1
    
    return generated


def generate_multimodule_files(repo_root: Path, count_per_module: int, clean: bool = False) -> dict:
    """Generate files for the multi-module chain (ModuleA/B/C)."""
    import shutil
    
    # Define the module directories
    modules = {
        "swift": [
            ("project/swift/ModuleASwift/Sources/Generated", "ModuleASwift"),
            ("project/swift/ModuleBSwift/Sources/Generated", "ModuleBSwift"),
            ("project/swift/ModuleCSwift/Sources/Generated", "ModuleCSwift"),
        ],
        "kotlin": [
            ("project/kmp/moduleA/src/commonMain/kotlin/com/example/modulea/generated", "com.example.modulea.generated"),
            ("project/kmp/moduleB/src/commonMain/kotlin/com/example/moduleb/generated", "com.example.moduleb.generated"),
            ("project/kmp/moduleC/src/commonMain/kotlin/com/example/modulec/generated", "com.example.modulec.generated"),
        ]
    }
    
    results = {"swift": {}, "kotlin": {}}
    
    # Swift modules
    for dir_path, module_name in modules["swift"]:
        full_path = repo_root / dir_path
        if clean:
            if full_path.exists():
                shutil.rmtree(full_path)
                print(f"  Removed: {dir_path}")
        else:
            generated = generate_swift_files(full_path, count_per_module)
            results["swift"][module_name] = generated
    
    # Kotlin modules
    for dir_path, package in modules["kotlin"]:
        full_path = repo_root / dir_path
        if clean:
            if full_path.exists():
                shutil.rmtree(full_path)
                print(f"  Removed: {dir_path}")
        else:
            generated = generate_kotlin_files_with_package(full_path, count_per_module, package)
            results["kotlin"][package.split(".")[-2]] = generated
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Generate source files for more meaningful benchmark results"
    )
    parser.add_argument(
        "--swift-count", "-s",
        type=int,
        default=100,
        help="Number of Swift files to generate (default: 100)"
    )
    parser.add_argument(
        "--kotlin-count", "-k",
        type=int,
        default=100,
        help="Number of Kotlin files to generate (default: 100)"
    )
    parser.add_argument(
        "--swift-dir",
        type=str,
        default="project/swift/SharedSwift/Sources",
        help="Output directory for Swift files"
    )
    parser.add_argument(
        "--kotlin-dir",
        type=str,
        default="project/kmp/shared/src/commonMain/kotlin/com/example/shared/generated",
        help="Output directory for Kotlin files"
    )
    parser.add_argument(
        "--multimodule",
        action="store_true",
        help="Generate files for multi-module chain (ModuleA/B/C)"
    )
    parser.add_argument(
        "--multimodule-count",
        type=int,
        default=100,
        help="Number of files per module for multi-module chain (default: 100)"
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Remove all generated files"
    )
    
    args = parser.parse_args()
    
    repo_root = Path.cwd()
    swift_dir = repo_root / args.swift_dir
    kotlin_dir = repo_root / args.kotlin_dir
    
    if args.clean:
        # Clean single-module generated files
        clean_swift_output_dir(swift_dir)
        clean_kotlin_output_dir(kotlin_dir)
        
        # Clean multi-module generated files
        print("Cleaning multi-module generated files...")
        generate_multimodule_files(repo_root, 0, clean=True)
        return 0
    
    if args.multimodule:
        print("Generating shared module source files...")
        print(f"  Swift directory: {swift_dir}")
        print(f"  Kotlin directory: {kotlin_dir}")
        print()
        
        swift_count = generate_swift_files(swift_dir, args.swift_count)
        kotlin_count = generate_kotlin_files(kotlin_dir, args.kotlin_count)
        
        print(f"Generated {swift_count} Swift files")
        print(f"Generated {kotlin_count} Kotlin files")
        print()
        
        print(f"Generating multi-module source files ({args.multimodule_count} per module)...")
        results = generate_multimodule_files(repo_root, args.multimodule_count)
        
        print("\nSwift modules:")
        for module, count in results["swift"].items():
            print(f"  {module}: {count} files generated")
        
        print("\nKotlin modules:")
        for module, count in results["kotlin"].items():
            print(f"  {module}: {count} files generated")
        
        print("\nNote: Re-run the Xcode project generators to pick up new Swift files.")
        print("      ruby bench/xcode/create_swift_single_project.rb")
        print("      ruby bench/xcode/create_swift_multi_project.rb")
        return 0
    
    print(f"Generating source files...")
    print(f"  Swift directory: {swift_dir}")
    print(f"  Kotlin directory: {kotlin_dir}")
    print()
    
    swift_count = generate_swift_files(swift_dir, args.swift_count)
    kotlin_count = generate_kotlin_files(kotlin_dir, args.kotlin_count)
    
    print(f"Generated {swift_count} Swift files")
    print(f"Generated {kotlin_count} Kotlin files")
    print()
    print("Note: Re-run the Xcode project generator to pick up new Swift files.")
    print("      ruby bench/xcode/create_swift_single_project.rb")
    
    return 0


if __name__ == "__main__":
    exit(main())
