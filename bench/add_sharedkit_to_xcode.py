#!/usr/bin/env python3
"""Add SharedKit.framework to the Xcode project."""

import re
from pathlib import Path

def add_sharedkit_framework():
    """Add SharedKit.framework to BenchmarkApp target."""
    
    proj_path = Path(__file__).parent.parent / "BenchmarkApp.xcodeproj" / "project.pbxproj"
    content = proj_path.read_text()
    
    # Check if already added
    if "SharedKit.framework" in content:
        print("SharedKit.framework already in project")
        return
    
    # IDs for new entries
    file_ref_id = "B1000000"  # PBXFileReference for SharedKit.framework
    build_file_link_id = "B1000001"  # PBXBuildFile for linking
    build_file_embed_id = "B1000002"  # PBXBuildFile for embedding
    
    # 1. Add PBXBuildFile entries (after existing ones)
    # Find the last PBXBuildFile entry before the section ends
    build_file_pattern = r'(A1000005 /\* SharedSwift\.framework in Embed Frameworks \*/ = \{isa = PBXBuildFile;[^}]+\};)'
    build_file_additions = f'''\\1
		{build_file_link_id} /* SharedKit.framework in Frameworks */ = {{isa = PBXBuildFile; fileRef = {file_ref_id} /* SharedKit.framework */; }};
		{build_file_embed_id} /* SharedKit.framework in Embed Frameworks */ = {{isa = PBXBuildFile; fileRef = {file_ref_id} /* SharedKit.framework */; settings = {{ATTRIBUTES = (CodeSignOnCopy, RemoveHeadersOnCopy, ); }}; }};'''
    
    content = re.sub(build_file_pattern, build_file_additions, content)
    
    # 2. Add PBXFileReference (after SharedSwift.framework reference)
    file_ref_pattern = r'(A2000000 /\* SharedSwift\.framework \*/ = \{isa = PBXFileReference;[^}]+\};)'
    file_ref_addition = f'''\\1
		{file_ref_id} /* SharedKit.framework */ = {{isa = PBXFileReference; lastKnownFileType = wrapper.framework; path = SharedKit.framework; sourceTree = "<group>"; }};'''
    
    content = re.sub(file_ref_pattern, file_ref_addition, content)
    
    # 3. Add to Frameworks build phase (A1000080)
    frameworks_phase_pattern = r'(A1000080 /\* Frameworks \*/ = \{\s*isa = PBXFrameworksBuildPhase;[^}]*files = \(\s*)(A1000004 /\* SharedSwift\.framework in Frameworks \*/,)'
    frameworks_phase_addition = f'\\1\\2\n				{build_file_link_id} /* SharedKit.framework in Frameworks */,'
    
    content = re.sub(frameworks_phase_pattern, frameworks_phase_addition, content)
    
    # 4. Add to Embed Frameworks phase (A1000090)
    embed_phase_pattern = r'(A1000090 /\* Embed Frameworks \*/ = \{[^}]*files = \(\s*)(A1000005 /\* SharedSwift\.framework in Embed Frameworks \*/,)'
    embed_phase_addition = f'\\1\\2\n				{build_file_embed_id} /* SharedKit.framework in Embed Frameworks */,'
    
    content = re.sub(embed_phase_pattern, embed_phase_addition, content)
    
    # 5. Add Frameworks group reference (in the main group, add a Frameworks folder)
    # First, let's add a Frameworks group that contains SharedKit.framework
    # Find the main group and add Frameworks group to it
    
    # Add a group for Frameworks folder
    frameworks_group_id = "B1000010"
    
    # Add the group definition before the Products group section
    group_def_pattern = r'(/\* Begin PBXGroup section \*/\s*)'
    group_addition = f'''\\1		{frameworks_group_id} /* Frameworks */ = {{
			isa = PBXGroup;
			children = (
				{file_ref_id} /* SharedKit.framework */,
			);
			name = Frameworks;
			path = Frameworks;
			sourceTree = "<group>";
		}};
'''
    
    content = re.sub(group_def_pattern, group_addition, content)
    
    # Add Frameworks group to main group (A0000001)
    main_group_pattern = r'(A0000001 = \{\s*isa = PBXGroup;\s*children = \()'
    main_group_addition = f'\\1\n				{frameworks_group_id} /* Frameworks */,'
    
    content = re.sub(main_group_pattern, main_group_addition, content)
    
    # 6. Add FRAMEWORK_SEARCH_PATHS to BenchmarkApp target build settings
    # Debug config (A1000400)
    debug_settings_pattern = r'(A1000400 /\* Debug \*/ = \{\s*isa = XCBuildConfiguration;\s*buildSettings = \{)'
    debug_settings_addition = '''\\1
				FRAMEWORK_SEARCH_PATHS = (
					"$(inherited)",
					"$(PROJECT_DIR)/Frameworks",
				);'''
    
    content = re.sub(debug_settings_pattern, debug_settings_addition, content)
    
    # Release config (A1000401)
    release_settings_pattern = r'(A1000401 /\* Release \*/ = \{\s*isa = XCBuildConfiguration;\s*buildSettings = \{)'
    release_settings_addition = '''\\1
				FRAMEWORK_SEARCH_PATHS = (
					"$(inherited)",
					"$(PROJECT_DIR)/Frameworks",
				);'''
    
    content = re.sub(release_settings_pattern, release_settings_addition, content)
    
    # Write back
    proj_path.write_text(content)
    print("Added SharedKit.framework to BenchmarkApp project")
    print("  - Added file reference")
    print("  - Added to Frameworks build phase")
    print("  - Added to Embed Frameworks phase")
    print("  - Added FRAMEWORK_SEARCH_PATHS")

if __name__ == "__main__":
    add_sharedkit_framework()
