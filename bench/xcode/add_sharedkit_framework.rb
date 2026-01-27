#!/usr/bin/env ruby
# Script to add SharedKit.framework (KMM framework) to Xcode project
# Requires: gem install xcodeproj
#
# This adds:
# - File reference for Frameworks/SharedKit.framework
# - Links the framework to BenchmarkApp target
# - Embeds the framework with code signing
# - Sets FRAMEWORK_SEARCH_PATHS
#
# Usage:
#   ruby add_sharedkit_framework.rb
#   ruby add_sharedkit_framework.rb [framework_name]  # e.g., "SharedKit" or "MultiModuleKit"

require 'xcodeproj'
require 'pathname'

# Parse arguments
framework_name = ARGV[0] || 'SharedKit'
framework_filename = "#{framework_name}.framework"
frameworks_dir = 'Frameworks'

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

puts "Adding #{framework_filename} to Xcode project..."
puts "  Project: #{project_path}"

# Open project
project = Xcodeproj::Project.open(project_path)

# Find BenchmarkApp target
app_target = project.targets.find { |t| t.name == 'BenchmarkApp' }
unless app_target
  puts "Error: BenchmarkApp target not found"
  exit 1
end

# Check if framework already added
existing_ref = project.files.find { |f| f.path == framework_filename || f.display_name == framework_filename }
if existing_ref
  puts "#{framework_filename} already in project, checking build phases..."
else
  # Find or create Frameworks group
  frameworks_group = project.main_group.find_subpath(frameworks_dir, false)
  unless frameworks_group
    frameworks_group = project.main_group.new_group(frameworks_dir, frameworks_dir)
    puts "  Created Frameworks group"
  end

  # Add framework file reference
  existing_ref = frameworks_group.new_file("#{framework_filename}")
  existing_ref.source_tree = '<group>'
  puts "  Added file reference for #{framework_filename}"
end

# Add to Frameworks build phase (linking)
frameworks_phase = app_target.frameworks_build_phase
already_linked = frameworks_phase.files.any? { |f| f.file_ref&.path == framework_filename }
unless already_linked
  frameworks_phase.add_file_reference(existing_ref)
  puts "  Added to Frameworks build phase (linking)"
end

# Find or create Embed Frameworks copy files phase
embed_phase = app_target.copy_files_build_phases.find { |p| p.name == 'Embed Frameworks' }
unless embed_phase
  embed_phase = app_target.new_copy_files_build_phase('Embed Frameworks')
  embed_phase.dst_subfolder_spec = '10'  # Frameworks folder
  puts "  Created Embed Frameworks build phase"
end

# Add to Embed Frameworks phase with code signing
already_embedded = embed_phase.files.any? { |f| f.file_ref&.path == framework_filename }
unless already_embedded
  build_file = embed_phase.add_file_reference(existing_ref)
  # Set attributes for code signing
  build_file.settings = { 'ATTRIBUTES' => ['CodeSignOnCopy', 'RemoveHeadersOnCopy'] }
  puts "  Added to Embed Frameworks phase (with code signing)"
end

# Add FRAMEWORK_SEARCH_PATHS to build configurations
framework_search_path = "$(PROJECT_DIR)/#{frameworks_dir}"
app_target.build_configurations.each do |config|
  current_paths = config.build_settings['FRAMEWORK_SEARCH_PATHS'] || ['$(inherited)']
  current_paths = [current_paths] if current_paths.is_a?(String)
  
  unless current_paths.include?(framework_search_path)
    current_paths << framework_search_path
    config.build_settings['FRAMEWORK_SEARCH_PATHS'] = current_paths
    puts "  Added FRAMEWORK_SEARCH_PATHS to #{config.name} configuration"
  end
end

project.save
puts "Done!"
