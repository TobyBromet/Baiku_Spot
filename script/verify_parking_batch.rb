#!/usr/bin/env ruby

require_relative "../config/environment"
require "json"

RATE_FIELDS = ParkingImports::RecordMapper::RATE_FIELDS.freeze
SPOT_LIFECYCLE_FIELDS = %w[
  listing_status
  last_seen_at
  missing_since_at
].freeze

expect_empty = ARGV.delete("--expect-empty")
path = File.expand_path(ARGV.fetch(0))
batch = JSON.parse(File.read(path))
metadata = batch.fetch("import")
records = batch.fetch("records")
errors = []

errors << "schema_version must be 1" unless metadata["schema_version"] == 1
errors << "source_site must be JMPSA" unless metadata["source_site"] == "JMPSA"
errors << "search_complete must be false" unless metadata["search_complete"] == false
errors << "scope must target area13" unless metadata.dig("scope", "area_id") == "area13"
errors << "scope must target 杉並区" unless metadata.dig("scope", "section") == "杉並区"
errors << "scope must be temporary" unless metadata.dig("scope", "parking_type") == "temporary"
errors << "batch must contain exactly 10 records" unless records.length == 10

identities = records.map do |record|
  source = record.fetch("source")
  [ source["site"], source["area_id"], source["detail_id"] ]
end
errors << "source identities must be unique" unless identities.uniq.length == records.length

records.each do |record|
  identity = record.fetch("source")
  label = identity.fetch("detail_id")
  errors << "#{label}: source site mismatch" unless identity["site"] == "JMPSA"
  errors << "#{label}: source area mismatch" unless identity["area_id"] == "area13"

  spot_data = record.fetch("parking_spot")
  %w[name address latitude longitude parking_type].each do |field|
    errors << "#{label}: #{field} is missing" if spot_data[field].nil?
  end
  errors << "#{label}: parking type mismatch" unless spot_data["parking_type"] == "temporary"

  %w[availability vehicle_restrictions notes].each do |section|
    ai = record.fetch(section).fetch("ai")
    errors << "#{label}: #{section}.ai must be boolean" unless [ true, false ].include?(ai)
  end
  unless record.dig("vehicle_restrictions").key?("supports_over_125cc")
    errors << "#{label}: supports_over_125cc must be explicit"
  end
  record.fetch("prices").each do |rate|
    errors << "#{label}: obsolete period_label present" if rate.key?("period_label")
  end

  mapper = ParkingImports::RecordMapper.new(record:)
  candidate = ParkingSpot.new(
    mapper.source_identity.merge(mapper.parking_spot_attributes).merge(
      listing_status: "active",
      last_seen_at: metadata.fetch("observed_at"),
      missing_since_at: nil
    )
  )
  if expect_empty && !candidate.valid?
    errors << "#{label}: #{candidate.errors.full_messages.join(', ')}"
  end
  mapper.parking_rate_attributes.each_with_index do |attributes, index|
    rate = candidate.parking_rates.build(attributes)
    next if rate.valid?

    errors << "#{label} rate #{index}: #{rate.errors.full_messages.join(', ')}"
  end
end

expected_rate_count = records.sum { |record| record.fetch("prices").length }

if expect_empty
  errors << "database must have zero parking spots" unless ParkingSpot.count.zero?
  errors << "database must have zero parking rates" unless ParkingRate.count.zero?
else
  errors << "parking spot count mismatch" unless ParkingSpot.count == records.length
  errors << "parking rate count mismatch" unless ParkingRate.count == expected_rate_count

  records.each do |record|
    mapper = ParkingImports::RecordMapper.new(record:)
    label = record.dig("source", "detail_id")
    spot = ParkingSpot.find_by(mapper.source_identity)
    if spot.nil?
      errors << "#{label}: missing from database"
      next
    end

    expected_spot = ParkingSpot.new(
      mapper.source_identity.merge(mapper.parking_spot_attributes).merge(
        listing_status: "active",
        last_seen_at: metadata.fetch("observed_at"),
        missing_since_at: nil
      )
    )
    fields = mapper.parking_spot_attributes.keys.map(&:to_s) +
      SPOT_LIFECYCLE_FIELDS
    expected_attributes = expected_spot.attributes.slice(*fields)
    actual_attributes = spot.attributes.slice(*fields)
    errors << "#{label}: mapped spot attributes differ" unless actual_attributes == expected_attributes
    errors << "#{label}: persisted spot is invalid" unless spot.valid?

    expected_rates = mapper.parking_rate_attributes.map do |attributes|
      ParkingRate.new(attributes).attributes.slice(*RATE_FIELDS)
    end
    actual_rates = spot.parking_rates.map do |rate|
      errors << "#{label}: persisted rate is invalid" unless rate.valid?
      rate.attributes.slice(*RATE_FIELDS)
    end
    canonical = ->(rates) { rates.sort_by(&:to_s) }
    unless canonical.call(actual_rates) == canonical.call(expected_rates)
      errors << "#{label}: mapped rates differ"
    end
  end

  orphan_count = ParkingRate.left_joins(:parking_spot).where(
    parking_spots: { id: nil }
  ).count
  errors << "found #{orphan_count} orphan rates" unless orphan_count.zero?
end

report = {
  status: errors.empty? ? "passed" : "failed",
  mode: expect_empty ? "pre_import" : "post_import",
  batch_run_id: metadata["run_id"],
  expected: {
    parking_spots: records.length,
    parking_rates: expected_rate_count
  },
  database: {
    parking_spots: ParkingSpot.count,
    parking_rates: ParkingRate.count
  },
  checked_identities: identities,
  errors:
}
puts JSON.pretty_generate(report)
exit 1 unless errors.empty?
