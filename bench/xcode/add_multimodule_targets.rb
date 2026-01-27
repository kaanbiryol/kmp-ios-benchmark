#!/usr/bin/env ruby
# Script to add multi-module Swift framework targets to Xcode project
# Requires: gem install xcodeproj
#
# Creates three Swift framework targets with dependency chain:
#   ModuleASwift → ModuleBSwift → ModuleCSwift
#
# Also adds all three to BenchmarkApp target (linking + embedding)
#
# Usage:
#   ruby add_multimodule_targets.rb

require 'xcodeproj'
require 'pathname'

# Find project path
script_dir = File.dirname(File.expand_path(__FILE__))
repo_root = File.expand_path('../..', script_dir)
project_dir = File.join(repo_root, 'project')
project_path = File.join(project_dir, 'BenchmarkApp.xcodeproj')

unless File.exist?(project_path)
  project_path = 'project/BenchmarkApp.xcodeproj'
  project_dir = 'project'
  unless File.exist?(project_path)
    puts "Error: Cannot find project/BenchmarkApp.xcodeproj"
    exit 1
  end
  repo_root = '.'
end

puts "Adding multi-module Swift targets to Xcode project..."
puts "  Project: #{project_path}"

# Open project
project = Xcodeproj::Project.open(project_path)

# Find BenchmarkApp target
app_target = project.targets.find { |t| t.name == 'BenchmarkApp' }
unless app_target
  puts "Error: BenchmarkApp target not found"
  exit 1
end

# Define the modules (in dependency order: C is leaf, B depends on C, A depends on B)
modules = [
  {
    name: 'ModuleCSwift',
    path: 'swift/ModuleCSwift',
    sources: ['ModuleCSwift.swift', 'BenchToggle.swift'],
    depends_on: nil
  },
  {
    name: 'ModuleBSwift',
    path: 'swift/ModuleBSwift',
    sources: ['ModuleBSwift.swift'],
    depends_on: 'ModuleCSwift'
  },
  {
    name: 'ModuleASwift',
    path: 'swift/ModuleASwift',
    sources: ['ModuleASwift.swift'],
    depends_on: 'ModuleBSwift'
  }
]

# Track created targets for dependency linking
created_targets = {}

# Helper to find or create embed frameworks phase
def find_or_create_embed_phase(target)
  embed_phase = target.copy_files_build_phases.find { |p| p.name == 'Embed Frameworks' }
  unless embed_phase
    embed_phase = target.new_copy_files_build_phase('Embed Frameworks')
    embed_phase.dst_subfolder_spec = '10'  # Frameworks folder
  end
  embed_phase
end

# Create each module target
modules.each do |mod|
  module_name = mod[:name]
  module_path = mod[:path]
  
  # Check if target already exists
  existing_target = project.targets.find { |t| t.name == module_name }
  if existing_target
    puts "  Target #{module_name} already exists, skipping creation"
    created_targets[module_name] = existing_target
    next
  end
  
  puts "  Creating target: #{module_name}"
  
  # Create framework target
  target = project.new_target(:framework, module_name, :ios, '18.0')
  created_targets[module_name] = target
  
  # Create group structure for the module
  module_group = project.main_group.find_subpath(module_path, false)
  unless module_group
    module_group = project.main_group.new_group(module_name, module_path)
  end
  
  # Add Info.plist reference
  info_plist_path = File.join(project_dir, module_path, 'Info.plist')
  if File.exist?(info_plist_path)
    existing_plist = module_group.files.find { |f| f.path == 'Info.plist' }
    unless existing_plist
      module_group.new_file('Info.plist')
    end
  end
  
  # Create Sources group
  sources_group = module_group.find_subpath('Sources', false)
  unless sources_group
    sources_group = module_group.new_group('Sources', 'Sources')
  end
  
  # Add source files
  mod[:sources].each do |source_file|
    source_path = File.join(project_dir, module_path, 'Sources', source_file)
    if File.exist?(source_path)
      existing_file = sources_group.files.find { |f| f.path == source_file }
      unless existing_file
        file_ref = sources_group.new_file(source_file)
        target.source_build_phase.add_file_reference(file_ref)
        puts "    Added source: #{source_file}"
      end
    else
      puts "    Warning: Source file not found: #{source_path}"
    end
  end
  
  # Configure build settings
  target.build_configurations.each do |config|
    config.build_settings['INFOPLIST_FILE'] = "#{module_path}/Info.plist"
    config.build_settings['PRODUCT_BUNDLE_IDENTIFIER'] = "com.example.benchmark.#{module_name.downcase}"
    config.build_settings['PRODUCT_NAME'] = '$(TARGET_NAME:c99extidentifier)'
    config.build_settings['SWIFT_VERSION'] = '5.0'
    config.build_settings['IPHONEOS_DEPLOYMENT_TARGET'] = '18.0'
    config.build_settings['CODE_SIGN_STYLE'] = 'Automatic'
    config.build_settings['DEFINES_MODULE'] = 'YES'
    config.build_settings['DYLIB_COMPATIBILITY_VERSION'] = '1'
    config.build_settings['DYLIB_CURRENT_VERSION'] = '1'
    config.build_settings['DYLIB_INSTALL_NAME_BASE'] = '@rpath'
    config.build_settings['INSTALL_PATH'] = '$(LOCAL_LIBRARY_DIR)/Frameworks'
    config.build_settings['LD_RUNPATH_SEARCH_PATHS'] = [
      '$(inherited)',
      '@executable_path/Frameworks',
      '@loader_path/Frameworks'
    ]
    config.build_settings['SKIP_INSTALL'] = 'YES'
    config.build_settings['TARGETED_DEVICE_FAMILY'] = '1,2'
    config.build_settings['CLANG_ENABLE_MODULES'] = 'YES'
    config.build_settings['SWIFT_EMIT_LOC_STRINGS'] = 'YES'
    
    if config.name == 'Debug'
      config.build_settings['SWIFT_OPTIMIZATION_LEVEL'] = '-Onone'
    else
      config.build_settings['SWIFT_OPTIMIZATION_LEVEL'] = '-O'
    end
  end
  
  puts "    Created #{module_name} target"
end

# Set up dependencies between modules
modules.each do |mod|
  next unless mod[:depends_on]
  
  target = created_targets[mod[:name]]
  dependency_target = created_targets[mod[:depends_on]]
  
  next unless target && dependency_target
  
  # Check if dependency already exists
  existing_dep = target.dependencies.find { |d| d.target == dependency_target }
  unless existing_dep
    target.add_dependency(dependency_target)
    puts "  Added dependency: #{mod[:name]} → #{mod[:depends_on]}"
  end
  
  # Link the framework
  already_linked = target.frameworks_build_phase.files.any? do |f|
    f.file_ref == dependency_target.product_reference
  end
  unless already_linked
    target.frameworks_build_phase.add_file_reference(dependency_target.product_reference)
    puts "  Linked: #{mod[:name]} ← #{mod[:depends_on]}.framework"
  end
end

# Add all modules to BenchmarkApp
puts "  Adding modules to BenchmarkApp..."

embed_phase = find_or_create_embed_phase(app_target)

modules.each do |mod|
  module_target = created_targets[mod[:name]]
  next unless module_target
  
  # Add dependency
  existing_dep = app_target.dependencies.find { |d| d.target == module_target }
  unless existing_dep
    app_target.add_dependency(module_target)
    puts "    Added dependency: BenchmarkApp → #{mod[:name]}"
  end
  
  # Link framework
  already_linked = app_target.frameworks_build_phase.files.any? do |f|
    f.file_ref == module_target.product_reference
  end
  unless already_linked
    app_target.frameworks_build_phase.add_file_reference(module_target.product_reference)
    puts "    Linked: BenchmarkApp ← #{mod[:name]}.framework"
  end
  
  # Embed framework
  already_embedded = embed_phase.files.any? do |f|
    f.file_ref == module_target.product_reference
  end
  unless already_embedded
    build_file = embed_phase.add_file_reference(module_target.product_reference)
    build_file.settings = { 'ATTRIBUTES' => ['CodeSignOnCopy', 'RemoveHeadersOnCopy'] }
    puts "    Embedded: #{mod[:name]}.framework"
  end
end

project.save
puts "Done!"
puts ""
puts "Created targets:"
puts "  - ModuleCSwift (leaf module)"
puts "  - ModuleBSwift (depends on ModuleCSwift)"
puts "  - ModuleASwift (depends on ModuleBSwift)"
puts "  - BenchmarkApp now depends on all three"
