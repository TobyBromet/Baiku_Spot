require "test_helper"

class ParkingSpotTest < ActiveSupport::TestCase
  test "requires source identity, core fields, and coordinates" do
    required_attributes = %i[
      source_site
      source_area_id
      source_detail_id
      listing_url
      name
      address
      latitude
      longitude
      parking_type
    ]

    required_attributes.each do |attribute|
      spot = ParkingSpot.new(valid_parking_spot_attributes(attribute => nil))

      assert_not spot.valid?, "expected #{attribute} to be required"
      assert spot.errors[attribute].any?, "expected an error on #{attribute}"
    end
  end

  test "rejects a duplicate composite source identity" do
    ParkingSpot.create!(valid_parking_spot_attributes)
    duplicate = ParkingSpot.new(
      valid_parking_spot_attributes(name: "Another Parking")
    )

    assert_not duplicate.valid?
    assert_includes duplicate.errors[:source_detail_id], "has already been taken"
  end

  test "accepts coordinate boundaries" do
    [
      { latitude: -90, longitude: -180 },
      { latitude: 90, longitude: 180 }
    ].each do |coordinates|
      spot = ParkingSpot.new(valid_parking_spot_attributes(coordinates))

      assert_predicate spot, :valid?
    end
  end

  test "rejects coordinates outside their valid ranges" do
    [
      { latitude: -90.0000001 },
      { latitude: 90.0000001 },
      { longitude: -180.0000001 },
      { longitude: 180.0000001 }
    ].each do |coordinates|
      spot = ParkingSpot.new(valid_parking_spot_attributes(coordinates))

      assert_not spot.valid?
    end
  end

  test "accepts zero capacity and positive vehicle limits" do
    spot = ParkingSpot.new(
      valid_parking_spot_attributes(
        capacity: 0,
        max_length_cm: 220,
        max_width_cm: 90,
        max_height_cm: 140,
        max_displacement_cc: 1_000
      )
    )

    assert_predicate spot, :valid?
  end

  test "rejects invalid capacity and vehicle limits" do
    [
      { capacity: -1 },
      { capacity: 1.5 },
      { max_length_cm: 0 },
      { max_width_cm: -1 },
      { max_height_cm: 1.5 },
      { max_displacement_cc: 0 }
    ].each do |attributes|
      spot = ParkingSpot.new(valid_parking_spot_attributes(attributes))

      assert_not spot.valid?, "expected #{attributes.inspect} to be invalid"
    end
  end

  test "accepts false and nil for three-state booleans" do
    boolean_attributes = %i[
      reservation_required
      has_regular_closures
      supports_over_125cc
      supports_large_motorcycles
      covered
    ]

    [ false, nil ].each do |value|
      values = boolean_attributes.index_with { value }
      spot = ParkingSpot.new(valid_parking_spot_attributes(values))

      assert_predicate spot, :valid?
    end
  end

  test "rejects an unsupported parking type" do
    spot = ParkingSpot.new(
      valid_parking_spot_attributes(parking_type: "hourly")
    )

    assert_not spot.valid?
    assert_includes spot.errors[:parking_type], "is not included in the list"
  end

  test "rejects an unsupported listing status" do
    spot = ParkingSpot.new(
      valid_parking_spot_attributes(listing_status: "missing")
    )

    assert_not spot.valid?
    assert_includes spot.errors[:listing_status],
                    "is not included in the list"
  end

  test "requires note arrays and a source evidence object" do
    invalid_containers = {
      notes_en: {},
      notes_jp: "備考",
      source_evidence: []
    }

    invalid_containers.each do |attribute, value|
      spot = ParkingSpot.new(valid_parking_spot_attributes(attribute => value))

      assert_not spot.valid?
      assert spot.errors[attribute].any?
    end
  end

  test "remains valid without rates" do
    spot = ParkingSpot.new(valid_parking_spot_attributes)

    assert_predicate spot, :valid?
    assert_empty spot.parking_rates
  end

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
