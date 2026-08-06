require "test_helper"
require "json"

module ParkingImports
  class SuginamiReimportTest < ActiveSupport::TestCase
    BATCH_PATH = Rails.root.join(
      "verification/parking_imports/suginami_verification_batch.json"
    ).freeze
    CONTENT_EXCLUSIONS = %w[
      created_at
      updated_at
      listing_status
      last_seen_at
      missing_since_at
    ].freeze

    setup do
      @baseline_source = BATCH_PATH.binread
      @baseline_batch = JSON.parse(@baseline_source)
      Importer.call(batch: @baseline_batch)
    end

    teardown do
      assert_equal @baseline_source, BATCH_PATH.binread
    end

    test "exact and reordered replays preserve every row and timestamp" do
      baseline = snapshots

      exact_result = Importer.call(batch: @baseline_batch)

      assert_equal baseline, snapshots
      assert_result exact_result, processed: 10, unchanged: 10

      reordered = @baseline_batch.deep_dup
      reordered["records"].reverse!
      reordered["records"].find do |record|
        record["prices"].length > 1
      end.fetch("prices").reverse!

      reordered_result = Importer.call(batch: reordered)

      assert_equal baseline, snapshots
      assert_equal 10, ParkingSpot.count
      assert_equal 35, ParkingRate.count
      assert_empty duplicate_identities
      assert_result reordered_result, processed: 10, unchanged: 10
    end

    test "a later observation advances only spot observation timestamps" do
      baseline = snapshots
      observed = @baseline_batch.deep_dup
      observed["import"]["run_id"] += "_later_observation"
      observed["import"]["observed_at"] = "2026-08-01T18:49:16+09:00"
      expected_last_seen = Time.zone.parse(
        observed.dig("import", "observed_at")
      )

      travel 1.minute do
        result = Importer.call(batch: observed)

        snapshots.each do |detail_id, current|
          previous = baseline.fetch(detail_id)
          assert_equal previous[:id], current[:id]
          assert_equal previous[:created_at], current[:created_at]
          assert_equal previous[:content], current[:content]
          assert_equal previous[:rates], current[:rates]
          assert_operator current[:updated_at], :>, previous[:updated_at]
          assert_equal expected_last_seen, current[:last_seen_at]
          assert_equal "active", current[:listing_status]
          assert_nil current[:missing_since_at]
        end
        assert_result result, processed: 10, observed: 10
      end
    end

    test "one scalar update changes only its spot and preserves rates" do
      detail_id = "p-1165"
      baseline = snapshots
      changed = @baseline_batch.deep_dup
      record(changed, detail_id)["parking_spot"]["operator_name"] = (
        "Verification Operator"
      )

      travel 1.minute do
        result = Importer.call(batch: changed)
        current = snapshots
        before = baseline.fetch(detail_id)
        after = current.fetch(detail_id)

        assert_equal before[:id], after[:id]
        assert_equal before[:created_at], after[:created_at]
        assert_equal before[:last_seen_at], after[:last_seen_at]
        assert_equal before[:rates], after[:rates]
        assert_operator after[:updated_at], :>, before[:updated_at]
        assert_equal before[:content].merge(
          "operator_name" => "Verification Operator"
        ), after[:content]
        assert_equal baseline.except(detail_id), current.except(detail_id)
        assert_result result, processed: 10, updated: 1, unchanged: 9
      end
    end

    test "one changed rate set is replaced and touches its parent once" do
      detail_id = "p-1165"
      baseline = snapshots
      changed = @baseline_batch.deep_dup
      record(changed, detail_id)["prices"][0]["price_yen"] += 10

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
          Importer.call(batch: changed)
        end
        current = snapshots
        before = baseline.fetch(detail_id)
        after = current.fetch(detail_id)

        assert_equal before[:id], after[:id]
        assert_equal before[:created_at], after[:created_at]
        assert_equal before[:last_seen_at], after[:last_seen_at]
        assert_equal before[:content], after[:content]
        assert_operator after[:updated_at], :>, before[:updated_at]
        assert_empty rate_ids(before) & rate_ids(after)
        assert_equal baseline.except(detail_id), current.except(detail_id)
        assert_equal 1, parent_updates.length
        assert_result result,
                      processed: 10,
                      updated: 1,
                      unchanged: 9,
                      rates_replaced: 1
      end
    end

    test "a spot can move from rates to zero rates and back" do
      detail_id = "p-1165"
      baseline_rate_ids = rate_ids(snapshots.fetch(detail_id))
      without_rates = @baseline_batch.deep_dup
      record(without_rates, detail_id)["prices"] = []

      removal_result = Importer.call(batch: without_rates)

      assert_empty spot(detail_id).parking_rates
      assert spot(detail_id).valid?
      assert_result removal_result,
                    processed: 10,
                    updated: 1,
                    unchanged: 9,
                    rates_replaced: 1

      addition_result = Importer.call(batch: @baseline_batch)
      restored = spot(detail_id)

      assert_equal 2, restored.parking_rates.count
      assert_empty baseline_rate_ids & restored.parking_rate_ids
      assert_result addition_result,
                    processed: 10,
                    updated: 1,
                    unchanged: 9,
                    rates_replaced: 1
    end

    test "absence from an incomplete sample leaves the spot untouched" do
      detail_id = "p-1165"
      baseline = snapshots
      incomplete = @baseline_batch.deep_dup
      incomplete["records"].reject! do |candidate|
        candidate.dig("source", "detail_id") == detail_id
      end

      result = Importer.call(batch: incomplete)

      assert_equal false, incomplete.dig("import", "search_complete")
      assert_equal baseline, snapshots
      assert_equal 10, ParkingSpot.count
      assert_equal 35, ParkingRate.count
      assert_result result, processed: 9, unchanged: 9
    end

    test "an unverified realistic listing reactivates without rate writes" do
      detail_id = "p-1165"
      target = spot(detail_id)
      rate_snapshot = snapshot(target)[:rates]
      target.update_columns(
        listing_status: "unverified",
        missing_since_at: Time.zone.parse("2026-07-29T18:49:16+09:00")
      )

      travel 1.minute do
        result = Importer.call(batch: @baseline_batch)
        reactivated = spot(detail_id)

        assert_equal target.id, reactivated.id
        assert_equal "active", reactivated.listing_status
        assert_nil reactivated.missing_since_at
        assert_equal Time.zone.parse(
          @baseline_batch.dig("import", "observed_at")
        ), reactivated.last_seen_at
        assert_equal rate_snapshot, snapshot(reactivated)[:rates]
        assert_result result,
                      processed: 10,
                      observed: 1,
                      unchanged: 9,
                      reactivated: 1
      end
    end

    private

    def record(batch, detail_id)
      batch.fetch("records").find do |candidate|
        candidate.dig("source", "detail_id") == detail_id
      end
    end

    def spot(detail_id)
      ParkingSpot.find_by!(
        source_site: "JMPSA",
        source_area_id: "area13",
        source_detail_id: detail_id
      )
    end

    def snapshots
      ParkingSpot.includes(:parking_rates).order(:source_detail_id).to_h do |spot|
        [ spot.source_detail_id, snapshot(spot) ]
      end
    end

    def snapshot(spot)
      {
        id: spot.id,
        created_at: spot.created_at,
        updated_at: spot.updated_at,
        last_seen_at: spot.last_seen_at,
        listing_status: spot.listing_status,
        missing_since_at: spot.missing_since_at,
        content: spot.attributes.except(*CONTENT_EXCLUSIONS),
        rates: spot.parking_rates.sort_by(&:id).map do |rate|
          {
            id: rate.id,
            created_at: rate.created_at,
            updated_at: rate.updated_at,
            attributes: rate.attributes.slice(*RecordMapper::RATE_FIELDS)
          }
        end
      }
    end

    def rate_ids(spot_snapshot)
      spot_snapshot.fetch(:rates).pluck(:id)
    end

    def duplicate_identities
      ParkingSpot.group(
        :source_site,
        :source_area_id,
        :source_detail_id
      ).having("COUNT(*) > 1").count
    end

    def assert_result(result, expected)
      defaults = Importer::COUNTERS.index_with(0)
      assert_equal defaults.merge(expected),
                   result.to_h.slice(*Importer::COUNTERS)
      assert_kind_of Array, result.warnings
    end
  end
end
