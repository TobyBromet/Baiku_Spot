require "test_helper"

module ParkingImports
  class RecordMapperTest < ActiveSupport::TestCase
    test "maps source identity and every nested spot section" do
      mapper = RecordMapper.new(record: import_record)

      assert_equal({
        source_site: "JMPSA",
        source_area_id: "area13",
        source_detail_id: "p-123"
      }, mapper.source_identity)

      assert_equal expected_spot_attributes, mapper.parking_spot_attributes
    end

    test "whitelists rate fields and ignores obsolete or unknown keys" do
      record = import_record
      record["prices"][0]["period_label"] = "daytime"
      record["prices"][0]["future_field"] = "ignored"

      mapped_rate = RecordMapper.new(
        record:
      ).parking_rate_attributes.first

      assert_equal({
        "rate_type" => "base",
        "price_yen" => 100,
        "duration_minutes" => 30,
        "day_type" => "all",
        "start_time" => "09:00",
        "end_time" => "18:00"
      }, mapped_rate)
    end

    test "requires contract sections instead of silently inventing them" do
      record = import_record.except("availability")
      mapper = RecordMapper.new(record:)

      assert_raises(KeyError) do
        mapper.parking_spot_attributes
      end
    end

    private

    def import_record
      {
        "source" => {
          "site" => "JMPSA",
          "area_id" => "area13",
          "detail_id" => "p-123",
          "listing_url" => "https://example.test/p-123",
          "provider_url" => "https://provider.test/p-123",
          "source_last_updated_on" => "2026-07-30",
          "fetched_at" => "2026-07-30T09:00:00+09:00",
          "parsed_at" => "2026-07-30T09:01:00+09:00",
          "normalised_at" => "2026-07-30T09:02:00+09:00"
        },
        "parking_spot" => {
          "name" => "Mapped Parking",
          "address" => "東京都杉並区",
          "latitude" => 35.7,
          "longitude" => 139.6,
          "parking_type" => "temporary",
          "capacity" => 5,
          "phone_number" => "03-1234-5678",
          "opening_hours" => "24H",
          "reservation_required" => false,
          "operator_name" => "Test Operator"
        },
        "availability" => {
          "ai" => false,
          "has_regular_closures" => false,
          "details_en" => "Always open",
          "details_jp" => "年中無休"
        },
        "vehicle_restrictions" => {
          "ai" => true,
          "supports_over_125cc" => true,
          "supports_large_motorcycles" => true,
          "max_length_cm" => 220,
          "max_width_cm" => 90,
          "max_height_cm" => 140,
          "max_displacement_cc" => 1_000,
          "covered" => true
        },
        "prices" => [ {
          "rate_type" => "base",
          "price_yen" => 100,
          "duration_minutes" => 30,
          "day_type" => "all",
          "start_time" => "09:00",
          "end_time" => "18:00"
        } ],
        "notes" => {
          "ai" => true,
          "en" => [ "English note" ],
          "jp" => [ "日本語の備考" ]
        },
        "source_evidence" => {
          "prices" => "30分100円"
        }
      }
    end

    def expected_spot_attributes
      {
        listing_url: "https://example.test/p-123",
        provider_url: "https://provider.test/p-123",
        source_last_updated_on: "2026-07-30",
        fetched_at: "2026-07-30T09:00:00+09:00",
        parsed_at: "2026-07-30T09:01:00+09:00",
        normalised_at: "2026-07-30T09:02:00+09:00",
        name: "Mapped Parking",
        address: "東京都杉並区",
        latitude: 35.7,
        longitude: 139.6,
        parking_type: "temporary",
        capacity: 5,
        phone_number: "03-1234-5678",
        opening_hours: "24H",
        reservation_required: false,
        operator_name: "Test Operator",
        has_regular_closures: false,
        availability_details_en: "Always open",
        availability_details_jp: "年中無休",
        availability_ai: false,
        supports_over_125cc: true,
        supports_large_motorcycles: true,
        max_length_cm: 220,
        max_width_cm: 90,
        max_height_cm: 140,
        max_displacement_cc: 1_000,
        covered: true,
        vehicle_restrictions_ai: true,
        notes_en: [ "English note" ],
        notes_jp: [ "日本語の備考" ],
        notes_ai: true,
        source_evidence: { "prices" => "30分100円" }
      }
    end
  end
end
