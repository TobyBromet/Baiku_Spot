require "test_helper"

class ParkingRateTest < ActiveSupport::TestCase
  test "accepts every supported rate type with its required shape" do
    spot = ParkingSpot.create!(valid_parking_spot_attributes)
    required_shapes = {
      "base" => { duration_minutes: 30 },
      "maximum" => { period_type: "calendar_day" },
      "long_term" => { duration_days: 30 },
      "monthly" => { duration_months: 1 }
    }

    required_shapes.each do |rate_type, shape|
      rate = ParkingRate.new(
        valid_parking_rate_attributes(
          spot,
          { rate_type: rate_type, duration_minutes: nil }.merge(shape)
        )
      )

      assert_predicate rate, :valid?, rate.errors.full_messages.to_sentence
    end
  end

  test "rejects unsupported rate, day, and period types" do
    spot = ParkingSpot.create!(valid_parking_spot_attributes)

    {
      rate_type: "hourly",
      day_type: "workday",
      period_type: "daily"
    }.each do |attribute, value|
      rate = ParkingRate.new(
        valid_parking_rate_attributes(spot, attribute => value)
      )

      assert_not rate.valid?
      assert rate.errors[attribute].any?
    end
  end

  test "accepts every supported day type including unknown" do
    spot = ParkingSpot.create!(valid_parking_spot_attributes)

    ParkingRate::DAY_TYPES.each do |day_type|
      rate = ParkingRate.new(
        valid_parking_rate_attributes(spot, day_type: day_type)
      )

      assert_predicate rate, :valid?
    end
  end

  test "accepts every supported period type" do
    spot = ParkingSpot.create!(valid_parking_spot_attributes)

    ParkingRate::PERIOD_TYPES.each do |period_type|
      rate = ParkingRate.new(
        valid_parking_rate_attributes(
          spot,
          rate_type: "maximum",
          duration_minutes: nil,
          period_type: period_type
        )
      )

      assert_predicate rate, :valid?
    end
  end

  test "requires a day type" do
    spot = ParkingSpot.create!(valid_parking_spot_attributes)
    rate = ParkingRate.new(
      valid_parking_rate_attributes(spot, day_type: nil)
    )

    assert_not rate.valid?
    assert_includes rate.errors[:day_type], "can't be blank"
  end

  test "accepts a zero-yen rate and rejects invalid prices" do
    spot = ParkingSpot.create!(valid_parking_spot_attributes)
    free_rate = ParkingRate.new(
      valid_parking_rate_attributes(spot, price_yen: 0)
    )
    negative_rate = ParkingRate.new(
      valid_parking_rate_attributes(spot, price_yen: -1)
    )
    fractional_rate = ParkingRate.new(
      valid_parking_rate_attributes(spot, price_yen: 100.5)
    )

    assert_predicate free_rate, :valid?
    assert_not negative_rate.valid?
    assert_not fractional_rate.valid?
  end

  test "accepts positive optional durations and rejects non-positive values" do
    spot = ParkingSpot.create!(valid_parking_spot_attributes)
    rate = ParkingRate.new(
      valid_parking_rate_attributes(
        spot,
        duration_minutes: 30,
        duration_days: 1,
        duration_months: 1
      )
    )

    assert_predicate rate, :valid?

    %i[duration_minutes duration_days duration_months].each do |attribute|
      invalid_rate = ParkingRate.new(
        valid_parking_rate_attributes(spot, attribute => 0)
      )

      assert_not invalid_rate.valid?
    end
  end

  test "requires the supporting field for each rate type" do
    spot = ParkingSpot.create!(valid_parking_spot_attributes)
    required_fields = {
      "base" => :duration_minutes,
      "maximum" => :period_type,
      "long_term" => :duration_days,
      "monthly" => :duration_months
    }

    required_fields.each do |rate_type, required_field|
      attributes = valid_parking_rate_attributes(
        spot,
        rate_type: rate_type,
        duration_minutes: nil
      )
      attributes[required_field] = nil
      rate = ParkingRate.new(attributes)

      assert_not rate.valid?
      assert_includes rate.errors[required_field], "can't be blank"
    end
  end

  test "requires paired time boundaries" do
    spot = ParkingSpot.create!(valid_parking_spot_attributes)

    [
      { start_time: "09:00", end_time: nil },
      { start_time: nil, end_time: "18:00" }
    ].each do |window|
      rate = ParkingRate.new(valid_parking_rate_attributes(spot, window))

      assert_not rate.valid?
      assert_includes rate.errors[:base],
                      "start and end times must both be present or absent"
    end
  end

  test "accepts same-day, overnight, and full-day windows" do
    spot = ParkingSpot.create!(valid_parking_spot_attributes)

    [
      { start_time: "09:00", end_time: "18:00" },
      { start_time: "22:00", end_time: "06:00" },
      { start_time: "00:00", end_time: "24:00" }
    ].each do |window|
      rate = ParkingRate.new(valid_parking_rate_attributes(spot, window))

      assert_predicate rate, :valid?, rate.errors.full_messages.to_sentence
    end
  end

  test "rejects malformed, invalid 24-hour, and equal time boundaries" do
    spot = ParkingSpot.create!(valid_parking_spot_attributes)

    [
      { start_time: "9:00", end_time: "18:00" },
      { start_time: "24:00", end_time: "06:00" },
      { start_time: "09:00", end_time: "24:01" },
      { start_time: "09:00", end_time: "09:00" },
      { start_time: 900, end_time: "18:00" }
    ].each do |window|
      rate = ParkingRate.new(valid_parking_rate_attributes(spot, window))

      assert_not rate.valid?, "expected #{window.inspect} to be invalid"
    end
  end

  private

  def valid_parking_spot_attributes(overrides = {})
    {
      source_site: "JMPSA",
      source_area_id: "area13",
      source_detail_id: "p-rate-test",
      listing_url: "https://example.test/p-rate-test",
      name: "Rate Test Parking",
      address: "東京都杉並区",
      latitude: 35.7,
      longitude: 139.6,
      parking_type: "temporary",
      supports_over_125cc: true
    }.merge(overrides)
  end

  def valid_parking_rate_attributes(parking_spot, overrides = {})
    {
      parking_spot: parking_spot,
      rate_type: "base",
      price_yen: 100,
      duration_minutes: 30,
      day_type: "all"
    }.merge(overrides)
  end
end
