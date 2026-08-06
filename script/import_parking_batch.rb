#!/usr/bin/env ruby

require_relative "../config/environment"
require "json"

path = File.expand_path(ARGV.fetch(0))
batch = JSON.parse(File.read(path))
result = ParkingImports::Importer.call(batch:)

puts JSON.pretty_generate(result.to_h)
