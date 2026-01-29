#!/usr/bin/env ruby
# Script to create BenchmarkAppSwiftMulti.xcodeproj for Swift multi-module benchmarks
# Requires: gem install xcodeproj
#
# Creates a project with:
# - BenchmarkAppSwiftMulti app target
# - ModuleASwift, ModuleBSwift, ModuleCSwift framework targets
# - Dependency chain: ModuleA → ModuleB → ModuleC
#
# This is for apples-to-apples comparison with KMM multi-module (ModuleA/B/CKit)
#
# Usage:
#   ruby create_swift_multi_project.rb

require 'xcodeproj'
require 'pathname'
require 'fileutils'

# Find paths
script_dir = File.dirname(File.expand_path(__FILE__))
repo_root = File.expand_path('../..', script_dir)
project_dir = File.join(repo_root, 'project')
project_path = File.join(project_dir, 'BenchmarkAppSwiftMulti.xcodeproj')

puts "Creating BenchmarkAppSwiftMulti.xcodeproj..."
puts "  Project dir: #{project_dir}"

# Remove existing project if it exists
if File.exist?(project_path)
  puts "  Removing existing project..."
  FileUtils.rm_rf(project_path)
end

# Create new project
project = Xcodeproj::Project.new(project_path)

# Helper to find or create embed frameworks phase
def find_or_create_embed_phase(target)
  embed_phase = target.copy_files_build_phases.find { |p| p.name == 'Embed Frameworks' }
  unless embed_phase
    embed_phase = target.new_copy_files_build_phase('Embed Frameworks')
    embed_phase.dst_subfolder_spec = '10'  # Frameworks folder
  end
  embed_phase
end

# Helper to configure common build settings
def configure_common_settings(target, deployment_target = '15.0')
  target.build_configurations.each do |config|
    config.build_settings['IPHONEOS_DEPLOYMENT_TARGET'] = deployment_target
    config.build_settings['SWIFT_VERSION'] = '5.0'
    config.build_settings['CODE_SIGN_STYLE'] = 'Automatic'
    config.build_settings['TARGETED_DEVICE_FAMILY'] = '1,2'
    
    if config.name == 'Debug'
      config.build_settings['SWIFT_OPTIMIZATION_LEVEL'] = '-Onone'
      config.build_settings['DEBUG_INFORMATION_FORMAT'] = 'dwarf'
    else
      config.build_settings['SWIFT_OPTIMIZATION_LEVEL'] = '-O'
      config.build_settings['DEBUG_INFORMATION_FORMAT'] = 'dwarf-with-dsym'
    end
  end
end

# Helper to configure framework build settings
def configure_framework_settings(target, module_name, info_plist_path)
  target.build_configurations.each do |config|
    config.build_settings['INFOPLIST_FILE'] = info_plist_path
    config.build_settings['PRODUCT_BUNDLE_IDENTIFIER'] = "com.example.benchmark.#{module_name.downcase}"
    config.build_settings['PRODUCT_NAME'] = '$(TARGET_NAME:c99extidentifier)'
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
    config.build_settings['CLANG_ENABLE_MODULES'] = 'YES'
    config.build_settings['SWIFT_EMIT_LOC_STRINGS'] = 'YES'
  end
  configure_common_settings(target)
end

# Helper to add Swift sources (including Generated/)
def add_swift_sources(target, sources_group, sources_dir, label: nil)
  added = 0
  source_files = Dir.glob(File.join(sources_dir, "*.swift")).sort
  source_files.each do |path|
    file_ref = sources_group.new_file(File.basename(path))
    target.source_build_phase.add_file_reference(file_ref)
    added += 1
  end

  generated_dir = File.join(sources_dir, "Generated")
  if Dir.exist?(generated_dir)
    generated_group = sources_group.new_group("Generated", "Generated")
    generated_files = Dir.glob(File.join(generated_dir, "*.swift")).sort
    generated_files.each do |path|
      file_ref = generated_group.new_file(File.basename(path))
      target.source_build_phase.add_file_reference(file_ref)
      added += 1
    end
  end

  label = label || File.basename(sources_dir)
  puts "    Added #{added} Swift sources for #{label}"
end

# Create framework targets
framework_targets = {}

# Define multi-module Swift frameworks (NOT SharedSwift)
# Dependency chain: ModuleA → ModuleB → ModuleC
swift_modules = [
  { name: 'ModuleCSwift', path: 'swift/ModuleCSwift', depends_on: nil },
  { name: 'ModuleBSwift', path: 'swift/ModuleBSwift', depends_on: 'ModuleCSwift' },
  { name: 'ModuleASwift', path: 'swift/ModuleASwift', depends_on: 'ModuleBSwift' },
]

swift_modules.each do |mod|
  module_name = mod[:name]
  module_path = mod[:path]
  
  puts "  Creating framework target: #{module_name}"
  
  # Create framework target
  target = project.new_target(:framework, module_name, :ios, '15.0')
  framework_targets[module_name] = target
  
  # Create group structure
  module_group = project.main_group.new_group(module_name, module_path)
  sources_group = module_group.new_group('Sources', 'Sources')
  
  # Add Info.plist reference
  info_plist_path = File.join(project_dir, module_path, 'Info.plist')
  if File.exist?(info_plist_path)
    module_group.new_file('Info.plist')
  end
  
  # Add source files (including Generated/)
  sources_dir = File.join(project_dir, module_path, 'Sources')
  if Dir.exist?(sources_dir)
    add_swift_sources(target, sources_group, sources_dir, label: module_name)
  else
    puts "    Warning: Sources directory not found: #{sources_dir}"
  end
  
  # Configure build settings
  configure_framework_settings(target, module_name, "#{module_path}/Info.plist")
end

# Set up inter-framework dependencies
swift_modules.each do |mod|
  next unless mod[:depends_on]
  
  target = framework_targets[mod[:name]]
  dependency_target = framework_targets[mod[:depends_on]]
  
  next unless target && dependency_target
  
  target.add_dependency(dependency_target)
  target.frameworks_build_phase.add_file_reference(dependency_target.product_reference)
  puts "  Added dependency: #{mod[:name]} → #{mod[:depends_on]}"
end

# Create app target
puts "  Creating app target: BenchmarkAppSwiftMulti"
app_target = project.new_target(:application, 'BenchmarkAppSwiftMulti', :ios, '15.0')

# Create app source group - use AppSwiftMulti directory
app_group = project.main_group.new_group('AppSwiftMulti', 'AppSwiftMulti')
app_sources_group = app_group.new_group('Sources', 'Sources')

# Add app Info.plist
app_info_plist = File.join(project_dir, 'AppSwiftMulti', 'Info.plist')
if File.exist?(app_info_plist)
  app_group.new_file('Info.plist')
end

# Add app source files
app_source_files = ['AppDelegate.swift', 'ViewController.swift', 'BenchToggle.swift']
app_source_files.each do |source_file|
  source_path = File.join(project_dir, 'AppSwiftMulti', 'Sources', source_file)
  if File.exist?(source_path)
    file_ref = app_sources_group.new_file(source_file)
    app_target.source_build_phase.add_file_reference(file_ref)
    puts "    Added app source: #{source_file}"
  else
    puts "    Warning: App source not found: #{source_path}"
  end
end

# Configure app build settings
app_target.build_configurations.each do |config|
  config.build_settings['INFOPLIST_FILE'] = 'AppSwiftMulti/Info.plist'
  config.build_settings['PRODUCT_BUNDLE_IDENTIFIER'] = 'com.example.benchmark.appswift.multi'
  config.build_settings['PRODUCT_NAME'] = '$(TARGET_NAME)'
  config.build_settings['ASSETCATALOG_COMPILER_APPICON_NAME'] = 'AppIcon'
  config.build_settings['LD_RUNPATH_SEARCH_PATHS'] = [
    '$(inherited)',
    '@executable_path/Frameworks'
  ]
  config.build_settings['GENERATE_INFOPLIST_FILE'] = 'NO'
end
configure_common_settings(app_target)

# Add framework dependencies to app
embed_phase = find_or_create_embed_phase(app_target)

# Link all multi-module frameworks to app
# App imports ModuleASwift (top of chain), which depends on B and C
['ModuleASwift', 'ModuleBSwift', 'ModuleCSwift'].each do |module_name|
  module_target = framework_targets[module_name]
  app_target.add_dependency(module_target)
  app_target.frameworks_build_phase.add_file_reference(module_target.product_reference)
  build_file = embed_phase.add_file_reference(module_target.product_reference)
  build_file.settings = { 'ATTRIBUTES' => ['CodeSignOnCopy', 'RemoveHeadersOnCopy'] }
  puts "  Linked and embedded: #{module_name}.framework"
end

# Save project
project.save

# Create scheme
puts "  Creating scheme: BenchmarkAppSwiftMulti"
scheme = Xcodeproj::XCScheme.new
scheme.add_build_target(app_target)
framework_targets.values.each do |framework_target|
  scheme.add_build_target(framework_target)
end
scheme.set_launch_target(app_target)

# Save scheme
schemes_dir = File.join(project_path, 'xcshareddata', 'xcschemes')
FileUtils.mkdir_p(schemes_dir)
scheme.save_as(project_path, 'BenchmarkAppSwiftMulti')

puts "Done! Created BenchmarkAppSwiftMulti.xcodeproj"
puts ""
puts "This project contains:"
puts "  - ModuleCSwift.framework (leaf module)"
puts "  - ModuleBSwift.framework (depends on C)"
puts "  - ModuleASwift.framework (depends on B)"
puts "  - BenchmarkAppSwiftMulti.app (imports ModuleASwift)"
