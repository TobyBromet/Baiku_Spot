require "test_helper"
require "json"

module ParkingImports
  class SuginamiInvalidBatchTest < ActiveSupport::TestCase
    BATCH_PATH = Rails.root.join(
      "verification/parking_imports/suginami_verification_batch.json"
    ).freeze

    test "one realistic invalid record rejects every pending update" do
      source = BATCH_PATH.binread
      baseline = JSON.parse(source)
      Importer.call(batch: baseline)
      original_database = database_snapshot
      invalid = baseline.deep_dup
      invalid.dig("records", 0, "parking_spot")["name"] = (
        "Must Not Persist"
      )
      invalid.dig("records", 1, "parking_spot")["latitude"] = nil
      invalid.dig("records", 2, "prices", 0)["price_yen"] = -1

      error = assert_raises(ImportError) do
        Importer.call(batch: invalid)
      end

      assert_equal [
        "parking_spot.latitude",
        "prices[0].price_yen"
      ], error.issues.map(&:path)
      assert_equal original_database, database_snapshot
      assert_equal source, BATCH_PATH.binread
      assert_not_includes error.message, "Must Not Persist"
      assert_not_includes error.issues.map(&:to_h).to_s, "Must Not Persist"
    end

    private

    def database_snapshot
      {
        spots: ParkingSpot.order(:id).map(&:attributes),
        rates: ParkingRate.order(:id).map(&:attributes)
      }
    end
  end
end
