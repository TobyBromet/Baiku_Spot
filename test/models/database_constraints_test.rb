require "test_helper"

class DatabaseConstraintsTest < ActiveSupport::TestCase
  test "database rejects invalid parking spot invariants" do
    spot = ParkingSpot.create!(valid_parking_spot_attributes)

    [
      { latitude: 91 },
      { longitude: 181 },
      { capacity: -1 },
      { parking_type: "hourly" },
      { listing_status: "missing" },
      { max_length_cm: 0 },
      { max_width_cm: 0 },
      { max_height_cm: 0 },
      { max_displacement_cc: 0 }
    ].each do |attributes|
      assert_database_rejects_update(spot, attributes)
    end
  end

  test "database rejects duplicate source identities" do
    spot = ParkingSpot.create!(valid_parking_spot_attributes)
    duplicate_attributes = spot.attributes.except("id")

    assert_raises(ActiveRecord::RecordNotUnique) do
      ParkingSpot.transaction(requires_new: true) do
        ParkingSpot.insert_all!([ duplicate_attributes ])
      end
    end
  end

  test "database rejects invalid parking rate invariants" do
    spot = ParkingSpot.create!(valid_parking_spot_attributes)
    rate = spot.parking_rates.create!(
      rate_type: "base",
      price_yen: 100,
      duration_minutes: 30,
      day_type: "all"
    )

    [
      { price_yen: -1 },
      { duration_minutes: 0 },
      { duration_days: 0 },
      { duration_months: 0 },
      { rate_type: "hourly" },
      { day_type: "workday" },
      { period_type: "daily" },
      { start_time: "09:00", end_time: nil }
    ].each do |attributes|
      assert_database_rejects_update(rate, attributes)
    end
  end

  private

  def assert_database_rejects_update(record, attributes)
    assert_raises(ActiveRecord::StatementInvalid) do
      record.class.transaction(requires_new: true) do
        record.update_columns(attributes)
      end
    end
  end

  def valid_parking_spot_attributes
    {
      source_site: "JMPSA",
      source_area_id: "area13",
      source_detail_id: "p-constraint-test",
      listing_url: "https://example.test/p-constraint-test",
      name: "Constraint Test Parking",
      address: "東京都杉並区",
      latitude: 35.7,
      longitude: 139.6,
      parking_type: "temporary",
      supports_over_125cc: true
    }
  end
end
