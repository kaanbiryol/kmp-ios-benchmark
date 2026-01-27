#!/usr/bin/env ruby
# Script to add generated Swift files to Xcode project
# Requires: gem install xcodeproj
#
# Usage:
#   ruby add_generated_files.rb [target_name] [generated_dir]
#
# Examples:
#   ruby add_generated_files.rb                                           # SharedSwift (default)
#   ruby add_generated_files.rb SharedSwift swift/SharedSwift/Sources/Generated
#   ruby add_generated_files.rb ModuleASwift swift/ModuleASwift/Sources/Generated
#   ruby add_generated_files.rb ModuleBSwift swift/ModuleBSwift/Sources/Generated
#   ruby add_generated_files.rb ModuleCSwift swift/ModuleCSwift/Sources/Generated

require 'xcodeproj'
require 'pathname'

# Parse arguments with defaults
target_name = ARGV[0] || 'SharedSwift'
generated_dir = ARGV[1] || "swift/#{target_name}/Sources/Generated"

# Find project path (script may be run from bench/xcode/ or repo root)
script_dir = File.dirname(File.expand_path(__FILE__))
repo_root = File.expand_path('../..', script_dir)
project_dir = File.join(repo_root, 'project')
project_path = File.join(project_dir, 'BenchmarkApp.xcodeproj')

unless File.exist?(project_path)
  # Try current directory
  project_path = 'project/BenchmarkApp.xcodeproj'
  project_dir = 'project'
  unless File.exist?(project_path)
    puts "Error: Cannot find project/BenchmarkApp.xcodeproj"
    exit 1
  end
  repo_root = '.'
end

generated_dir_full = File.join(project_dir, generated_dir)

puts "Adding generated files to Xcode project..."
puts "  Project: #{project_path}"
puts "  Target: #{target_name}"
puts "  Generated dir: #{generated_dir}"

# Open project
project = Xcodeproj::Project.open(project_path)

# Find the target
target = project.targets.find { |t| t.name == target_name }
unless target
  puts "Error: Target '#{target_name}' not found"
  puts "Available targets: #{project.targets.map(&:name).join(', ')}"
  exit 1
end

# Parse the directory structure to find/create the group path
# e.g., "ModuleASwift/Sources/Generated" -> ["ModuleASwift", "Sources", "Generated"]
dir_parts = generated_dir.split('/')
module_name = dir_parts[0]  # e.g., "ModuleASwift"

# Find or create the parent group (e.g., "ModuleASwift/Sources")
parent_path = dir_parts[0..-2].join('/')  # e.g., "ModuleASwift/Sources"
parent_group = project.main_group.find_subpath(parent_path, false)

unless parent_group
  # Create the group hierarchy if it doesn't exist
  current_group = project.main_group
  dir_parts[0..-2].each do |part|
    child = current_group.find_subpath(part, false)
    if child
      current_group = child
    else
      current_group = current_group.new_group(part, part)
    end
  end
  parent_group = current_group
end

# Find or create the Generated group
generated_group_name = dir_parts[-1]  # e.g., "Generated"
generated_group = parent_group.find_subpath(generated_group_name, false)
unless generated_group
  generated_group = parent_group.new_group(generated_group_name, generated_group_name)
end

# Check if generated directory exists on disk
unless File.directory?(generated_dir_full)
  puts "Warning: Generated directory does not exist: #{generated_dir_full}"
  puts "No files to add."
  exit 0
end

# Add all Swift files from the generated directory
swift_files = Dir.glob("#{generated_dir_full}/*.swift").sort
added_count = 0
skipped_count = 0

swift_files.each do |file_path|
  file_name = File.basename(file_path)
  
  # Check if file already exists in group
  existing = generated_group.files.find { |f| f.name == file_name || f.path == file_name }
  if existing
    skipped_count += 1
    next
  end
  
  # Add file reference
  file_ref = generated_group.new_file(file_name)
  
  # Add to target's sources build phase
  target.source_build_phase.add_file_reference(file_ref)
  added_count += 1
end

project.save

puts "Done!"
puts "  Added: #{added_count} files"
puts "  Skipped (already in project): #{skipped_count}"
puts "  Total files in Generated group: #{generated_group.files.count}"
