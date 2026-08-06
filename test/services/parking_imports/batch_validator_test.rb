require "test_helper"

module ParkingImports
  class BatchValidatorTest < ActiveSupport::TestCase
    test "accepts schema version one without writing or mutating input" do
      batch = valid_batch
      original = batch.deep_dup
      counts = database_counts

      result = BatchValidator.call(batch:)

      assert_predicate result, :valid?
      assert_empty result.issues
      assert_empty result.warnings
      assert_equal counts, database_counts
      assert_equal original, batch
    end

    test "rejects non-object roots and malformed envelope containers" do
      [ nil, [], "batch" ].each do |root|
        result = BatchValidator.call(batch: root)

        assert_not result.valid?
        assert_equal [ "$" ], result.issues.map(&:path)
      end

      result = BatchValidator.call(
        batch: { "import" => [], "records" => {} }
      )

      assert_equal %w[import records], result.issues.map(&:path)
    end

    test "rejects missing and unsupported schema versions" do
      missing = valid_batch
      missing["import"].delete("schema_version")
      unsupported = valid_batch
      unsupported["import"]["schema_version"] = 2

      missing_result = BatchValidator.call(batch: missing)
      unsupported_result = BatchValidator.call(batch: unsupported)

      assert_issue missing_result,
                   code: "missing_field",
                   path: "import.schema_version"
      assert_issue unsupported_result,
                   code: "unsupported_schema_version",
                   path: "import.schema_version"
    end

    test "collects invalid metadata, timestamp, scope, and completeness" do
      batch = valid_batch
      batch["import"].merge!(
        "source_site" => nil,
        "run_id" => 7,
        "observed_at" => "not-a-time",
        "scope" => {
          "area_id" => 13,
          "section" => nil,
          "parking_type" => "hourly"
        },
        "search_complete" => "false"
      )

      result = BatchValidator.call(batch:)

      assert_not result.valid?
      assert_equal [
        "import.observed_at",
        "import.run_id",
        "import.scope.area_id",
        "import.scope.parking_type",
        "import.scope.section",
        "import.search_complete",
        "import.source_site"
      ], result.issues.map(&:path)
    end

    test "rejects missing, malformed, and duplicate source identities" do
      batch = valid_batch
      malformed = valid_record(detail_id: "p-malformed")
      malformed["source"].delete("site")
      malformed["source"]["area_id"] = 13
      duplicate = valid_record
      batch["records"] = [ valid_record, malformed, duplicate ]

      result = BatchValidator.call(batch:)

      assert_issue result, code: "missing_field", path: "source.site"
      assert_issue result, code: "invalid_type", path: "source.area_id"
      duplicate_issues = result.issues.select do |issue|
        issue.code == "duplicate_identity"
      end
      assert_equal [ 0, 2 ], duplicate_issues.map(&:record_index)
    end

    test "rejects required record fields and nested sections" do
      batch = valid_batch
      record = batch["records"].first
      record["source"].delete("listing_url")
      record["parking_spot"]["name"] = nil
      record["parking_spot"].delete("latitude")
      record.delete("availability")
      record["vehicle_restrictions"].delete("supports_over_125cc")

      result = BatchValidator.call(batch:)

      assert_equal [
        "availability",
        "parking_spot.latitude",
        "parking_spot.name",
        "source.listing_url",
        "vehicle_restrictions.supports_over_125cc"
      ], result.issues.map(&:path)
    end

    test "accepts absent optional values and empty rates with a warning" do
      batch = valid_batch
      record = batch["records"].first
      %w[
        provider_url source_last_updated_on fetched_at parsed_at normalised_at
      ].each { |key| record["source"].delete(key) }
      %w[
        capacity phone_number opening_hours reservation_required operator_name
      ].each { |key| record["parking_spot"].delete(key) }
      record["notes"].delete("en")
      record["notes"].delete("jp")
      record.delete("source_evidence")
      record.delete("prices")

      result = BatchValidator.call(batch:)

      assert_predicate result, :valid?
      assert_equal [ "no_rates" ], result.warnings.map(&:code)
      assert_equal "prices", result.warnings.first.path
    end

    test "rejects malformed optional values instead of coercing them" do
      batch = valid_batch
      record = batch["records"].first
      record["source"]["fetched_at"] = "yesterday"
      record["parking_spot"]["capacity"] = "several"
      record["parking_spot"]["phone_number"] = 123
      record["vehicle_restrictions"]["covered"] = "unknown"
      record["notes"]["en"] = {}
      record["source_evidence"] = []

      result = BatchValidator.call(batch:)

      assert_equal [
        "notes.en",
        "parking_spot.capacity",
        "parking_spot.phone_number",
        "source.fetched_at",
        "source_evidence",
        "vehicle_restrictions.covered"
      ], result.issues.map(&:path)
    end

    test "requires strict non-null AI flags" do
      batch = valid_batch
      record = batch["records"].first
      record["availability"]["ai"] = nil
      record["vehicle_restrictions"]["ai"] = "true"
      record["notes"].delete("ai")

      result = BatchValidator.call(batch:)

      assert_equal [
        "availability.ai",
        "notes.ai",
        "vehicle_restrictions.ai"
      ], result.issues.map(&:path)
    end

    test "rejects all invalid rate shapes with exact array paths" do
      cases = [
        [ ->(rate) { rate.delete("rate_type") }, "prices[0].rate_type" ],
        [ ->(rate) { rate["rate_type"] = "hourly" }, "prices[0].rate_type" ],
        [ ->(rate) { rate.delete("price_yen") }, "prices[0].price_yen" ],
        [ ->(rate) { rate["price_yen"] = "100" }, "prices[0].price_yen" ],
        [ ->(rate) { rate["price_yen"] = -1 }, "prices[0].price_yen" ],
        [ ->(rate) { rate.delete("day_type") }, "prices[0].day_type" ],
        [ ->(rate) { rate["day_type"] = "workday" }, "prices[0].day_type" ],
        [ ->(rate) { rate.delete("duration_minutes") }, "prices[0].duration_minutes" ],
        [ ->(rate) { rate["duration_minutes"] = 0 }, "prices[0].duration_minutes" ],
        [
          lambda do |rate|
            rate["rate_type"] = "maximum"
            rate.delete("duration_minutes")
            rate.delete("period_type")
          end,
          "prices[0].period_type"
        ],
        [
          lambda do |rate|
            rate["rate_type"] = "long_term"
            rate.delete("duration_minutes")
            rate.delete("duration_days")
          end,
          "prices[0].duration_days"
        ],
        [
          lambda do |rate|
            rate["rate_type"] = "monthly"
            rate.delete("duration_minutes")
            rate.delete("duration_months")
          end,
          "prices[0].duration_months"
        ],
        [ ->(rate) { rate["period_type"] = "daily" }, "prices[0].period_type" ],
        [ ->(rate) { rate["start_time"] = "09:00" }, "prices[0]" ],
        [
          ->(rate) { rate.merge!("start_time" => "9:00", "end_time" => "18:00") },
          "prices[0].start_time"
        ],
        [
          ->(rate) { rate.merge!("start_time" => "24:00", "end_time" => "06:00") },
          "prices[0].start_time"
        ],
        [
          ->(rate) { rate.merge!("start_time" => "09:00", "end_time" => "09:00") },
          "prices[0]"
        ]
      ]

      cases.each do |mutation, expected_path|
        batch = valid_batch
        mutation.call(batch.dig("records", 0, "prices", 0))

        result = BatchValidator.call(batch:)

        assert_not result.valid?, "expected #{expected_path} to be invalid"
        assert_includes result.issues.map(&:path), expected_path
      end
    end

    test "returns deterministic concise issues without raw records" do
      batch = valid_batch
      batch["import"]["schema_version"] = 99
      batch["records"].first["parking_spot"]["capacity"] = "secret-payload"
      duplicate = valid_record
      batch["records"] << duplicate

      result = BatchValidator.call(batch:)

      assert_equal "unsupported_schema_version", result.issues.first.code
      duplicate_positions = result.issues.filter_map do |issue|
        issue.record_index if issue.code == "duplicate_identity"
      end
      assert_equal [ 0, 1 ], duplicate_positions
      ordered_summary = result.issues.map do |issue|
        [ issue.code, issue.record_index, issue.path ]
      end
      assert_equal [
        [ "unsupported_schema_version", nil, "import.schema_version" ],
        [ "duplicate_identity", 0, "source" ],
        [ "duplicate_identity", 1, "source" ],
        [ "invalid_type", 0, "parking_spot.capacity" ]
      ], ordered_summary
      assert_not_includes result.issues.map(&:to_h).to_s, "secret-payload"
    end

    test "returns warnings without preventing import validation" do
      batch = valid_batch
      record = batch["records"].first
      record["future_field"] = "ignored"
      record["prices"].first["future_rate_field"] = "ignored"
      record["prices"] = []

      result = BatchValidator.call(batch:)

      assert_predicate result, :valid?
      assert_equal %w[no_rates unknown_field],
                   result.warnings.map(&:code).sort
      assert_empty result.issues
    end

    test "validates an update to its existing source identity without writes" do
      Importer.call(batch: valid_batch)
      existing = ParkingSpot.sole
      original_attributes = existing.attributes
      batch = valid_batch
      batch.dig("records", 0, "parking_spot")["name"] = "Updated Name"
      counts = database_counts

      result = BatchValidator.call(batch:)

      assert_predicate result, :valid?
      assert_equal counts, database_counts
      assert_equal original_attributes, existing.reload.attributes
    end

    test "importer rejects the complete invalid batch before any write" do
      batch = valid_batch
      valid_second = valid_record(detail_id: "p-second")
      batch["records"] << valid_second
      batch.dig("records", 1, "parking_spot")["latitude"] = nil

      error = assert_raises(ImportError) do
        Importer.call(batch:)
      end

      assert_equal "Parking import validation failed", error.message
      assert_nil error.original_cause
      assert_equal 0, ParkingSpot.count
      assert_equal 0, ParkingRate.count
    end

    test "successful imports return non-blocking warnings" do
      batch = valid_batch
      batch.dig("records", 0)["prices"] = []

      result = Importer.call(batch:)

      assert_equal 1, result.created
      assert_equal [ "no_rates" ], result.warnings.map(&:code)
      assert_equal 1, ParkingSpot.count
      assert_equal 0, ParkingRate.count
    end

    private

    def valid_batch(records: [ valid_record ])
      {
        "import" => {
          "schema_version" => 1,
          "source_site" => "JMPSA",
          "run_id" => "2026-08-06_validation_test",
          "observed_at" => "2026-08-06T10:00:00+09:00",
          "scope" => {
            "area_id" => "area13",
            "section" => "杉並区",
            "parking_type" => "temporary"
          },
          "search_complete" => false
        },
        "records" => records
      }
    end

    def valid_record(detail_id: "p-validator")
      {
        "source" => {
          "site" => "JMPSA",
          "area_id" => "area13",
          "detail_id" => detail_id,
          "listing_url" => "https://example.test/#{detail_id}",
          "provider_url" => nil,
          "source_last_updated_on" => "2026-08-05",
          "fetched_at" => "2026-08-05T09:00:00+09:00",
          "parsed_at" => "2026-08-05T09:01:00+09:00",
          "normalised_at" => "2026-08-05T09:02:00+09:00"
        },
        "parking_spot" => {
          "name" => "Validator Parking",
          "address" => "東京都杉並区",
          "latitude" => 35.7,
          "longitude" => 139.6,
          "parking_type" => "temporary",
          "capacity" => nil,
          "phone_number" => nil,
          "opening_hours" => "24H",
          "reservation_required" => nil,
          "operator_name" => nil
        },
        "availability" => {
          "ai" => false,
          "has_regular_closures" => nil,
          "details_en" => nil,
          "details_jp" => nil
        },
        "vehicle_restrictions" => {
          "ai" => false,
          "supports_over_125cc" => true,
          "supports_large_motorcycles" => nil,
          "max_length_cm" => nil,
          "max_width_cm" => nil,
          "max_height_cm" => nil,
          "max_displacement_cc" => nil,
          "covered" => nil
        },
        "prices" => [
          {
            "rate_type" => "base",
            "price_yen" => 100,
            "duration_minutes" => 30,
            "day_type" => "all",
            "start_time" => nil,
            "end_time" => nil
          }
        ],
        "notes" => {
          "ai" => false,
          "en" => [],
          "jp" => []
        },
        "source_evidence" => {
          "prices" => "30分100円"
        }
      }
    end

    def database_counts
      [ ParkingSpot.count, ParkingRate.count ]
    end

    def assert_issue(result, code:, path:)
      found = result.issues.any? do |issue|
        issue.code == code && issue.path == path
      end
      assert found,
             "expected #{code} at #{path}, got #{result.issues.map(&:to_h)}"
    end
  end
end
