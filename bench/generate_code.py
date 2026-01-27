#!/usr/bin/env python3
"""
Generate additional source files to make benchmark results more meaningful.
This creates a realistic-sized codebase for build time comparison.
"""

import argparse
import os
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


def main():
    parser = argparse.ArgumentParser(
        description="Generate source files for more meaningful benchmark results"
    )
    parser.add_argument(
        "--swift-count", "-s",
        type=int,
        default=50,
        help="Number of Swift files to generate (default: 50)"
    )
    parser.add_argument(
        "--kotlin-count", "-k",
        type=int,
        default=50,
        help="Number of Kotlin files to generate (default: 50)"
    )
    parser.add_argument(
        "--swift-dir",
        type=str,
        default="SharedSwift/Sources/Generated",
        help="Output directory for Swift files"
    )
    parser.add_argument(
        "--kotlin-dir",
        type=str,
        default="shared/src/commonMain/kotlin/com/example/shared/generated",
        help="Output directory for Kotlin files"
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
        import shutil
        if swift_dir.exists():
            shutil.rmtree(swift_dir)
            print(f"Removed: {swift_dir}")
        if kotlin_dir.exists():
            shutil.rmtree(kotlin_dir)
            print(f"Removed: {kotlin_dir}")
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
    print("Note: You need to add the Swift files to your Xcode project!")
    print("      Open BenchmarkApp.xcodeproj and add the Generated folder to SharedSwift target.")
    
    return 0


if __name__ == "__main__":
    exit(main())
