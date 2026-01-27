#!/usr/bin/env ruby
# Script to add generated Swift files to Xcode project
# Requires: gem install xcodeproj

require 'xcodeproj'
require 'pathname'

project_path = 'BenchmarkApp.xcodeproj'
generated_dir = 'SharedSwift/Sources/Generated'

project = Xcodeproj::Project.open(project_path)

# Find the SharedSwift target
target = project.targets.find { |t| t.name == 'SharedSwift' }
unless target
  puts "Error: SharedSwift target not found"
  exit 1
end

# Find or create the Generated group
shared_swift_group = project.main_group.find_subpath('SharedSwift/Sources', false)
unless shared_swift_group
  puts "Error: SharedSwift/Sources group not found"
  exit 1
end

generated_group = shared_swift_group.find_subpath('Generated', false)
unless generated_group
  generated_group = shared_swift_group.new_group('Generated', 'Generated')
end

# Add all Swift files from the generated directory
swift_files = Dir.glob("#{generated_dir}/*.swift")
added_count = 0

swift_files.each do |file_path|
  file_name = File.basename(file_path)
  
  # Check if file already exists in group
  existing = generated_group.files.find { |f| f.name == file_name }
  next if existing
  
  # Add file reference
  file_ref = generated_group.new_file(file_name)
  
  # Add to target's sources build phase
  target.source_build_phase.add_file_reference(file_ref)
  added_count += 1
end

project.save

puts "Added #{added_count} files to SharedSwift target"
puts "Total files in Generated group: #{generated_group.files.count}"
