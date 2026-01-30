#!/usr/bin/env ruby
# Script to create BenchmarkAppSwiftSingle.xcodeproj for Swift single-module benchmarks
# Requires: gem install xcodeproj
#
# Creates a project with:
# - BenchmarkAppSwiftSingle app target
# - SharedSwift framework target (single module)
#
# This is for apples-to-apples comparison with KMM single-module (SharedKit)
#
# Usage:
#   ruby create_swift_single_project.rb

require 'xcodeproj'
require 'pathname'
require 'fileutils'

# Find paths
script_dir = File.dirname(File.expand_path(__FILE__))
repo_root = File.expand_path('../..', script_dir)
project_dir = File.join(repo_root, 'project')
project_path = File.join(project_dir, 'BenchmarkAppSwiftSingle.xcodeproj')

puts "Creating BenchmarkAppSwiftSingle.xcodeproj..."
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

# Create SharedSwift framework target
puts "  Creating framework target: SharedSwift"
shared_swift_target = project.new_target(:framework, 'SharedSwift', :ios, '15.0')

# Create group structure for SharedSwift
module_group = project.main_group.new_group('SharedSwift', 'swift/SharedSwift')
sources_group = module_group.new_group('Sources', 'Sources')

# Add Info.plist reference
info_plist_path = File.join(project_dir, 'swift/SharedSwift', 'Info.plist')
if File.exist?(info_plist_path)
  module_group.new_file('Info.plist')
end

# Add source files (including Generated/)
shared_sources_dir = File.join(project_dir, 'swift/SharedSwift/Sources')
if Dir.exist?(shared_sources_dir)
  add_swift_sources(shared_swift_target, sources_group, shared_sources_dir, label: "SharedSwift")
else
  puts "    Warning: Sources directory not found: #{shared_sources_dir}"
end

# Configure framework build settings
configure_framework_settings(shared_swift_target, 'SharedSwift', 'swift/SharedSwift/Info.plist')

# Create app target
puts "  Creating app target: BenchmarkAppSwiftSingle"
app_target = project.new_target(:application, 'BenchmarkAppSwiftSingle', :ios, '15.0')

# Create app source group - use AppSwift directory
app_group = project.main_group.new_group('AppSwift', 'AppSwift')
app_sources_group = app_group.new_group('Sources', 'Sources')

# Add app Info.plist
app_info_plist = File.join(project_dir, 'AppSwift', 'Info.plist')
if File.exist?(app_info_plist)
  app_group.new_file('Info.plist')
end

# Add app source files
app_source_files = ['AppDelegate.swift', 'ViewController.swift', 'BenchToggle.swift']
app_source_files.each do |source_file|
  source_path = File.join(project_dir, 'AppSwift', 'Sources', source_file)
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
  config.build_settings['INFOPLIST_FILE'] = 'AppSwift/Info.plist'
  config.build_settings['PRODUCT_BUNDLE_IDENTIFIER'] = 'com.example.benchmark.appswift.single'
  config.build_settings['PRODUCT_NAME'] = '$(TARGET_NAME)'
  config.build_settings['ASSETCATALOG_COMPILER_APPICON_NAME'] = 'AppIcon'
  config.build_settings['LD_RUNPATH_SEARCH_PATHS'] = [
    '$(inherited)',
    '@executable_path/Frameworks'
  ]
  config.build_settings['GENERATE_INFOPLIST_FILE'] = 'NO'
end
configure_common_settings(app_target)

# Add framework dependency to app
embed_phase = find_or_create_embed_phase(app_target)

# Link SharedSwift to app
app_target.add_dependency(shared_swift_target)
app_target.frameworks_build_phase.add_file_reference(shared_swift_target.product_reference)
build_file = embed_phase.add_file_reference(shared_swift_target.product_reference)
build_file.settings = { 'ATTRIBUTES' => ['CodeSignOnCopy', 'RemoveHeadersOnCopy'] }
puts "  Linked and embedded: SharedSwift.framework"

# Save project
project.save

# Create scheme
puts "  Creating scheme: BenchmarkAppSwiftSingle"
scheme = Xcodeproj::XCScheme.new
scheme.add_build_target(app_target)
scheme.add_build_target(shared_swift_target)
scheme.set_launch_target(app_target)

# Save scheme
schemes_dir = File.join(project_path, 'xcshareddata', 'xcschemes')
FileUtils.mkdir_p(schemes_dir)
scheme.save_as(project_path, 'BenchmarkAppSwiftSingle')

puts "Done! Created BenchmarkAppSwiftSingle.xcodeproj"
puts ""
puts "This project contains:"
puts "  - SharedSwift.framework (single module)"
puts "  - BenchmarkAppSwiftSingle.app (imports SharedSwift)"
