#!/usr/bin/env ruby
# Script to create BenchmarkAppKMM.xcodeproj for KMM benchmarks
# Requires: gem install xcodeproj
#
# Creates an Xcode project with:
# - BenchmarkAppKMM app target
# - Framework search paths for Frameworks/ directory (where Gradle outputs go)
# - Links and embeds SharedKit.framework (built by Gradle)
#
# For multi-module scenarios, also links ModuleA, ModuleB, ModuleC frameworks
#
# Usage:
#   ruby create_kmm_project.rb

require 'xcodeproj'
require 'pathname'
require 'fileutils'

# Find paths
script_dir = File.dirname(File.expand_path(__FILE__))
repo_root = File.expand_path('../..', script_dir)
project_dir = File.join(repo_root, 'project')
project_path = File.join(project_dir, 'BenchmarkAppKMM.xcodeproj')
frameworks_dir = File.join(project_dir, 'Frameworks')

puts "Creating BenchmarkAppKMM.xcodeproj..."
puts "  Project dir: #{project_dir}"

# Remove existing project if it exists
if File.exist?(project_path)
  puts "  Removing existing project..."
  FileUtils.rm_rf(project_path)
end

# Ensure Frameworks directory exists
FileUtils.mkdir_p(frameworks_dir)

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

# Helper to add a pre-built framework
def add_prebuilt_framework(project, target, embed_phase, framework_name, frameworks_group)
  framework_filename = "#{framework_name}.framework"
  
  # Add file reference
  file_ref = frameworks_group.new_file(framework_filename)
  file_ref.source_tree = '<group>'
  
  # Link framework
  target.frameworks_build_phase.add_file_reference(file_ref)
  
  # Embed framework
  build_file = embed_phase.add_file_reference(file_ref)
  build_file.settings = { 'ATTRIBUTES' => ['CodeSignOnCopy', 'RemoveHeadersOnCopy'] }
  
  puts "  Added framework: #{framework_filename}"
  file_ref
end

# Create Frameworks group
frameworks_group = project.main_group.new_group('Frameworks', 'Frameworks')

# Create app target
puts "  Creating app target: BenchmarkAppKMM"
app_target = project.new_target(:application, 'BenchmarkAppKMM', :ios, '15.0')

# Create app source group
app_group = project.main_group.new_group('AppKMM', 'AppKMM')
app_sources_group = app_group.new_group('Sources', 'Sources')

# Add app Info.plist
app_info_plist = File.join(project_dir, 'AppKMM', 'Info.plist')
if File.exist?(app_info_plist)
  app_group.new_file('Info.plist')
end

# Add app source files
app_source_files = ['AppDelegate.swift', 'ViewController.swift', 'BenchToggle.swift']
app_source_files.each do |source_file|
  source_path = File.join(project_dir, 'AppKMM', 'Sources', source_file)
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
  config.build_settings['INFOPLIST_FILE'] = 'AppKMM/Info.plist'
  config.build_settings['PRODUCT_BUNDLE_IDENTIFIER'] = 'com.example.benchmark.appkmm'
  config.build_settings['PRODUCT_NAME'] = '$(TARGET_NAME)'
  config.build_settings['ASSETCATALOG_COMPILER_APPICON_NAME'] = 'AppIcon'
  config.build_settings['IPHONEOS_DEPLOYMENT_TARGET'] = '15.0'
  config.build_settings['SWIFT_VERSION'] = '5.0'
  config.build_settings['CODE_SIGN_STYLE'] = 'Automatic'
  config.build_settings['TARGETED_DEVICE_FAMILY'] = '1,2'
  config.build_settings['GENERATE_INFOPLIST_FILE'] = 'NO'
  
  # Framework search paths for pre-built KMM frameworks
  config.build_settings['FRAMEWORK_SEARCH_PATHS'] = [
    '$(inherited)',
    '$(PROJECT_DIR)/Frameworks'
  ]
  
  config.build_settings['LD_RUNPATH_SEARCH_PATHS'] = [
    '$(inherited)',
    '@executable_path/Frameworks'
  ]
  
  if config.name == 'Debug'
    config.build_settings['SWIFT_OPTIMIZATION_LEVEL'] = '-Onone'
    config.build_settings['DEBUG_INFORMATION_FORMAT'] = 'dwarf'
  else
    config.build_settings['SWIFT_OPTIMIZATION_LEVEL'] = '-O'
    config.build_settings['DEBUG_INFORMATION_FORMAT'] = 'dwarf-with-dsym'
  end
end

# Add embed frameworks phase
embed_phase = find_or_create_embed_phase(app_target)

# Add SharedKit framework (main KMM framework for single-module scenarios)
add_prebuilt_framework(project, app_target, embed_phase, 'SharedKit', frameworks_group)

# Note: Multi-module KMM frameworks (ModuleA, ModuleB, ModuleC) are NOT linked here.
# For multi-module scenarios (kmm_multimodule, kmm_multimodule_opt), a separate project or dynamic linking is needed.
# This keeps the single-module benchmarks working cleanly.

# Save project
project.save

# Create scheme
puts "  Creating scheme: BenchmarkAppKMM"
scheme = Xcodeproj::XCScheme.new
scheme.add_build_target(app_target)
scheme.set_launch_target(app_target)

# Save scheme
schemes_dir = File.join(project_path, 'xcshareddata', 'xcschemes')
FileUtils.mkdir_p(schemes_dir)
scheme.save_as(project_path, 'BenchmarkAppKMM')

puts "Done! Created BenchmarkAppKMM.xcodeproj"
puts ""
puts "Note: This project expects KMM frameworks to be in project/Frameworks/"
puts "      Run Gradle to build SharedKit.framework before building the app."
