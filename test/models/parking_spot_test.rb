require "test_helper"

class ParkingSpotTest < ActiveSupport::TestCase
  test "accesses all rates through the association" do
    spot = ParkingSpot.create!(
      valid_parking_spot_attributes(source_detail_id: "p-forward-test")
    )
    base_rate = spot.parking_rates.create!(
      rate_type: "base",
      price_yen: 100,
      duration_minutes: 30,
      day_type: "all"
    )
    maximum_rate = spot.parking_rates.create!(
      rate_type: "maximum",
      price_yen: 800,
      period_type: "calendar_day",
      day_type: "all"
    )

    assert_equal [ base_rate.id, maximum_rate.id ].sort,
                 spot.parking_rates.pluck(:id).sort
  end

  test "a rate resolves back to its parking spot" do
    spot = ParkingSpot.create!(
      valid_parking_spot_attributes(source_detail_id: "p-reverse-test")
    )
    rate = spot.parking_rates.create!(
      rate_type: "base",
      price_yen: 100,
      duration_minutes: 30,
      day_type: "all"
    )

    assert_equal spot, rate.parking_spot
  end

  test "creating a rate through the collection assigns its owner" do
    spot = ParkingSpot.create!(
      valid_parking_spot_attributes(source_detail_id: "p-owner-test")
    )

    rate = spot.parking_rates.create!(
      rate_type: "base",
      price_yen: 100,
      duration_minutes: 30,
      day_type: "all"
    )

    assert_equal spot.id, rate.parking_spot_id
  end

  test "a rate requires a parking spot" do
    rate = ParkingRate.new(
      rate_type: "base",
      price_yen: 100,
      duration_minutes: 30,
      day_type: "all"
    )

    assert_not rate.valid?
    assert_includes rate.errors[:parking_spot], "must exist"
  end

  test "destroying a parking spot destroys its rates" do
    spot = ParkingSpot.create!(
      valid_parking_spot_attributes(source_detail_id: "p-destroy-test")
    )
    spot.parking_rates.create!(
      rate_type: "base",
      price_yen: 100,
      duration_minutes: 30,
      day_type: "all"
    )
    spot.parking_rates.create!(
      rate_type: "maximum",
      price_yen: 800,
      period_type: "calendar_day",
      day_type: "all"
    )

    assert_difference("ParkingRate.count", -2) do
      spot.destroy!
    end
  end

  test "destroying one parking spot leaves another spot's rates untouched" do
    removed_spot = ParkingSpot.create!(
      valid_parking_spot_attributes(source_detail_id: "p-removed-test")
    )
    retained_spot = ParkingSpot.create!(
      valid_parking_spot_attributes(source_detail_id: "p-retained-test")
    )
    removed_rate = removed_spot.parking_rates.create!(
      rate_type: "base",
      price_yen: 100,
      duration_minutes: 30,
      day_type: "all"
    )
    retained_rate = retained_spot.parking_rates.create!(
      rate_type: "base",
      price_yen: 200,
      duration_minutes: 60,
      day_type: "all"
    )

    removed_spot.destroy!

    assert_not ParkingRate.exists?(removed_rate.id)
    assert ParkingRate.exists?(retained_rate.id)
  end

  private

  def valid_parking_spot_attributes(overrides = {})
    {
      source_site: "JMPSA",
      source_area_id: "area13",
      source_detail_id: "p-test-1",
      listing_url: "https://example.test/p-test-1",
      name: "Test Parking",
      address: "東京都杉並区",
      latitude: 35.7,
      longitude: 139.6,
      parking_type: "temporary",
      supports_over_125cc: true
    }.merge(overrides)
  end
end
