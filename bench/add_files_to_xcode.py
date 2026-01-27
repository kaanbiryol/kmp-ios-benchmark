#!/usr/bin/env python3
"""
Add generated Swift files to Xcode project.
"""

import re
import uuid
from pathlib import Path


def generate_uuid():
    """Generate a 24-character hex UUID for Xcode."""
    return uuid.uuid4().hex[:24].upper()


def add_generated_files_to_project(project_path: Path, source_dir: Path):
    """Add Generated*.swift files from source_dir to the Xcode project."""
    
    pbxproj_path = project_path / "project.pbxproj"
    content = pbxproj_path.read_text()
    
    # Find all Generated Swift files
    swift_files = sorted(source_dir.glob("Generated*.swift"))
    print(f"Found {len(swift_files)} Generated*.swift files")
    
    if not swift_files:
        return True
    
    # Check what's already in project
    existing = set(re.findall(r'Generated\d+\.swift', content))
    files_to_add = [f for f in swift_files if f.name not in existing]
    
    print(f"Already in project: {len(existing)}")
    print(f"To add: {len(files_to_add)}")
    
    if not files_to_add:
        print("All files already in project")
        return True
    
    # Generate UUIDs and entries
    new_file_refs = []
    new_build_files = []
    new_group_children = []
    new_source_files = []
    
    for f in files_to_add:
        file_uuid = generate_uuid()
        build_uuid = generate_uuid()
        
        new_file_refs.append(
            f'\t\t{file_uuid} /* {f.name} */ = {{isa = PBXFileReference; '
            f'lastKnownFileType = sourcecode.swift; path = {f.name}; sourceTree = "<group>"; }};'
        )
        new_build_files.append(
            f'\t\t{build_uuid} /* {f.name} in Sources */ = {{isa = PBXBuildFile; '
            f'fileRef = {file_uuid} /* {f.name} */; }};'
        )
        new_group_children.append(f'\t\t\t\t{file_uuid} /* {f.name} */,')
        new_source_files.append(f'\t\t\t\t{build_uuid} /* {f.name} in Sources */,')
    
    # Insert file references before "/* End PBXFileReference section */"
    marker = "/* End PBXFileReference section */"
    insert = "\n".join(new_file_refs) + "\n"
    content = content.replace(marker, insert + marker)
    
    # Insert build files before "/* End PBXBuildFile section */"
    marker = "/* End PBXBuildFile section */"
    insert = "\n".join(new_build_files) + "\n"
    content = content.replace(marker, insert + marker)
    
    # Add to Sources group (A2000201)
    # Find: children = ( ... ); in A2000201
    pattern = r'(A2000201 /\* Sources \*/ = \{[^}]*children = \([^)]*)(Utilities\.swift \*/,)'
    replacement = r'\1\2\n' + "\n".join(new_group_children)
    content = re.sub(pattern, replacement, content)
    
    # Add to Sources build phase (A2000070)
    pattern = r'(A2000070 /\* Sources \*/ = \{[^}]*files = \([^)]*)(Utilities\.swift in Sources \*/,)'
    replacement = r'\1\2\n' + "\n".join(new_source_files)
    content = re.sub(pattern, replacement, content)
    
    pbxproj_path.write_text(content)
    print(f"Added {len(files_to_add)} files to project")
    return True


def main():
    project = Path("BenchmarkApp.xcodeproj")
    source = Path("SharedSwift/Sources")
    
    if not project.exists():
        print(f"Project not found: {project}")
        return 1
    
    add_generated_files_to_project(project, source)
    return 0


if __name__ == "__main__":
    exit(main())
