require "test_helper"

module ParkingImports
  class ImporterTest < ActiveSupport::TestCase
    test "creates a spot and all rates with accurate result counts" do
      result = Importer.call(batch: import_batch)
      spot = ParkingSpot.sole

      assert_equal 2, spot.parking_rates.count
      assert_equal "active", spot.listing_status
      assert_equal Time.zone.parse("2026-07-31T10:00:00+09:00"),
                   spot.last_seen_at
      assert_nil spot.missing_since_at
      assert_result result,
                    processed: 1,
                    created: 1
    end

    test "treats every composite source identity component as immutable" do
      different_site = import_record(name: "Different Site")
      different_site["source"]["site"] = "Other Source"
      different_area = import_record(
        area_id: "area14",
        name: "Different Area"
      )
      different_detail = import_record(
        detail_id: "p-456",
        name: "Different Detail"
      )
      batch = import_batch(
        records: [
          import_record,
          different_site,
          different_area,
          different_detail
        ]
      )

      result = Importer.call(batch:)

      assert_equal 4, ParkingSpot.count
      assert_equal [
        [ "JMPSA", "area13", "p-123" ],
        [ "JMPSA", "area13", "p-456" ],
        [ "JMPSA", "area14", "p-123" ],
        [ "Other Source", "area13", "p-123" ]
      ], ParkingSpot.order(
        :source_site,
        :source_area_id,
        :source_detail_id
      ).pluck(
        :source_site,
        :source_area_id,
        :source_detail_id
      )
      assert_result result,
                    processed: 4,
                    created: 4
    end

    test "re-imports an identical batch without writes or duplicate rates" do
      batch = import_batch
      Importer.call(batch:)
      spot = ParkingSpot.sole
      original_spot_timestamp = spot.updated_at
      original_rates = spot.parking_rates.order(:id).pluck(
        :id,
        :created_at,
        :updated_at
      )

      result = Importer.call(batch:)

      assert_equal 1, ParkingSpot.count
      assert_equal 2, ParkingRate.count
      assert_equal original_spot_timestamp, spot.reload.updated_at
      assert_equal original_rates,
                   spot.parking_rates.order(:id).pluck(
                     :id,
                     :created_at,
                     :updated_at
                   )
      assert_result result,
                    processed: 1,
                    unchanged: 1
    end

    test "treats rate input order as irrelevant" do
      batch = import_batch
      Importer.call(batch:)
      original_rate_ids = ParkingRate.order(:id).ids
      reordered_batch = batch.deep_dup
      reordered_batch["records"][0]["prices"].reverse!

      result = Importer.call(batch: reordered_batch)

      assert_equal original_rate_ids, ParkingRate.order(:id).ids
      assert_result result,
                    processed: 1,
                    unchanged: 1
    end

    test "updates changed scalar attributes without replacing rates" do
      batch = import_batch
      Importer.call(batch:)
      original_rate_ids = ParkingRate.order(:id).ids
      changed_batch = batch.deep_dup
      changed_batch["records"][0]["parking_spot"]["name"] = "Renamed"

      result = Importer.call(batch: changed_batch)

      assert_equal "Renamed", ParkingSpot.sole.name
      assert_equal original_rate_ids, ParkingRate.order(:id).ids
      assert_result result,
                    processed: 1,
                    updated: 1
    end

    test "atomically replaces changed rates and touches the parent once" do
      batch = import_batch
      Importer.call(batch:)
      spot = ParkingSpot.sole
      original_spot_timestamp = spot.updated_at
      original_rate_ids = spot.parking_rates.order(:id).ids
      changed_batch = batch.deep_dup
      changed_batch["records"][0]["prices"][0]["price_yen"] = 150

      travel 1.minute do
        parent_updates = []
        subscriber = lambda do |_name, _start, _finish, _id, payload|
          sql = payload[:sql]
          parent_updates << sql if sql.start_with?('UPDATE "parking_spots"')
        end
        result = ActiveSupport::Notifications.subscribed(
          subscriber,
          "sql.active_record"
        ) do
          Importer.call(batch: changed_batch)
        end

        assert_equal 150, spot.reload.parking_rates.find_by!(
          rate_type: "base"
        ).price_yen
        assert_empty original_rate_ids & spot.parking_rates.order(:id).ids
        assert_operator spot.updated_at, :>, original_spot_timestamp
        assert_equal 1, parent_updates.size
        assert_result result,
                      processed: 1,
                      updated: 1,
                      rates_replaced: 1
      end
    end

    test "rejects an invalid replacement before deleting existing rates" do
      batch = import_batch
      Importer.call(batch:)
      original_rates = ParkingRate.order(:id).pluck(:id, :price_yen)
      invalid_batch = batch.deep_dup
      invalid_batch["records"][0]["prices"][0]["price_yen"] = -1

      error = assert_raises(ImportError) do
        Importer.call(batch: invalid_batch)
      end

      assert_equal "Parking import validation failed", error.message
      assert_includes error.issues.map(&:path), "prices[0].price_yen"
      assert_equal original_rates,
                   ParkingRate.order(:id).pluck(:id, :price_yen)
    end

    test "counts a newer sighting as observed rather than updated" do
      batch = import_batch
      Importer.call(batch:)
      observed_batch = batch.deep_dup
      observed_batch["import"]["observed_at"] = (
        "2026-08-01T10:00:00+09:00"
      )

      result = Importer.call(batch: observed_batch)

      assert_equal Time.zone.parse("2026-08-01T10:00:00+09:00"),
                   ParkingSpot.sole.last_seen_at
      assert_result result,
                    processed: 1,
                    observed: 1
    end

    test "reactivates unverified and removed records" do
      %w[unverified removed].each do |status|
        batch = import_batch(
          records: [ import_record(detail_id: "p-#{status}") ]
        )
        Importer.call(batch:)
        spot = ParkingSpot.find_by!(source_detail_id: "p-#{status}")
        spot.update_columns(
          listing_status: status,
          missing_since_at: Time.zone.parse("2026-07-30T10:00:00+09:00")
        )

        result = Importer.call(batch:)

        assert_equal "active", spot.reload.listing_status
        assert_nil spot.missing_since_at
        assert_result result,
                      processed: 1,
                      observed: 1,
                      reactivated: 1
      end
    end

    test "rolls back the entire batch when a later record is invalid" do
      invalid_record = import_record(detail_id: "p-invalid")
      invalid_record["parking_spot"]["latitude"] = nil
      batch = import_batch(records: [ import_record, invalid_record ])

      error = assert_raises(ImportError) do
        Importer.call(batch:)
      end

      assert_includes error.issues.map(&:path), "parking_spot.latitude"
      assert_equal 0, ParkingSpot.count
      assert_equal 0, ParkingRate.count
    end

    test "leaves records absent from the batch unchanged" do
      first_batch = import_batch
      Importer.call(batch: first_batch)
      absent_spot = ParkingSpot.sole
      original_attributes = absent_spot.attributes
      second_batch = import_batch(
        records: [ import_record(detail_id: "p-456", name: "Second") ]
      )

      Importer.call(batch: second_batch)

      assert_equal original_attributes, absent_spot.reload.attributes
    end

    test "does not mutate the input batch" do
      batch = import_batch
      original_batch = batch.deep_dup

      Importer.call(batch:)

      assert_equal original_batch, batch
    end

    test "wraps unexpected failures and rolls back earlier writes" do
      batch = import_batch(
        records: [
          import_record,
          import_record(detail_id: "p-second", name: "Second")
        ]
      )
      importer = Importer.new(batch:)
      original_import = importer.method(:import_record!)
      failure = RuntimeError.new("simulated persistence failure")
      calls = 0
      replacement = lambda do |record, counters|
        calls += 1
        original_import.call(record, counters)
        raise failure if calls == 2
      end

      importer.define_singleton_method(:import_record!, &replacement)

      error = assert_raises(ImportError) { importer.call }

      assert_equal "Parking import failed unexpectedly", error.message
      assert_same failure, error.original_cause
      assert_same failure, error.cause
      assert_empty error.issues
      assert_equal 0, ParkingSpot.count
      assert_equal 0, ParkingRate.count
    end

    private

    def import_batch(records: [ import_record ])
      {
        "import" => {
          "schema_version" => 1,
          "source_site" => "JMPSA",
          "run_id" => "2026-07-31_100000_tokyo_suginami_temporary",
          "observed_at" => "2026-07-31T10:00:00+09:00",
          "scope" => {
            "area_id" => "area13",
            "section" => "杉並区",
            "parking_type" => "temporary"
          },
          "search_complete" => true
        },
        "records" => records
      }
    end

    def import_record(
      detail_id: "p-123",
      area_id: "area13",
      name: "Test Parking"
    )
      {
        "source" => {
          "site" => "JMPSA",
          "area_id" => area_id,
          "detail_id" => detail_id,
          "listing_url" => "https://example.test/#{detail_id}",
          "provider_url" => nil,
          "source_last_updated_on" => "2026-07-30",
          "fetched_at" => "2026-07-30T09:00:00+09:00",
          "parsed_at" => "2026-07-30T09:01:00+09:00",
          "normalised_at" => "2026-07-30T09:02:00+09:00"
        },
        "parking_spot" => {
          "name" => name,
          "address" => "東京都杉並区",
          "latitude" => 35.7,
          "longitude" => 139.6,
          "parking_type" => "temporary",
          "capacity" => 5,
          "phone_number" => nil,
          "opening_hours" => "24H",
          "reservation_required" => false,
          "operator_name" => "Test Operator"
        },
        "availability" => {
          "ai" => false,
          "has_regular_closures" => false,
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
          },
          {
            "rate_type" => "maximum",
            "price_yen" => 800,
            "period_type" => "calendar_day",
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
          "prices" => "30分100円、当日最大800円"
        }
      }
    end

    def assert_result(result, expected)
      defaults = ParkingImports::Importer::COUNTERS.index_with(0)
      expected_result = defaults.merge(expected)

      assert_equal expected_result,
                   result.to_h.slice(*ParkingImports::Importer::COUNTERS)
      assert_kind_of Array, result.warnings
    end
  end
end
