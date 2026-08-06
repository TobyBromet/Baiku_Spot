module ParkingImports
  class Importer
    Result = Data.define(
      :processed,
      :created,
      :updated,
      :observed,
      :unchanged,
      :reactivated,
      :rates_replaced,
      :warnings
    )

    COUNTERS = (Result.members - [ :warnings ]).freeze

    def self.call(batch:)
      new(batch:).call
    end

    def initialize(batch:)
      @batch = batch
    end

    def call
      validation = BatchValidator.call(batch:)
      unless validation.valid?
        raise ImportError.validation(
          issues: validation.issues,
          warnings: validation.warnings
        )
      end

      @metadata = batch.fetch("import")
      @records = batch.fetch("records")
      counters = COUNTERS.index_with(0)

      ParkingSpot.transaction do
        records.each do |record|
          import_record!(record, counters)
        end
      end

      Result.new(**counters, warnings: validation.warnings)
    rescue ImportError
      raise
    rescue StandardError => error
      import_error = ImportError.unexpected(cause: error)
      raise import_error, cause: error
    end

    private

    attr_reader :batch, :metadata, :records

    def import_record!(record, counters)
      mapper = RecordMapper.new(record:)
      spot = ParkingSpot.find_or_initialize_by(mapper.source_identity)
      created = spot.new_record?
      previously_inactive = !created && spot.listing_status != "active"

      spot.assign_attributes(mapper.parking_spot_attributes)
      content_changed = spot.changed?
      spot.assign_attributes(
        listing_status: "active",
        last_seen_at: metadata.fetch("observed_at"),
        missing_since_at: nil
      )
      spot_changed = spot.changed?
      spot.save! if created || spot_changed

      rates_replaced = synchronize_rates!(
        spot,
        mapper.parking_rate_attributes,
        created:
      )
      spot.touch if rates_replaced && !spot_changed

      count_result!(
        counters,
        created:,
        updated: content_changed || rates_replaced,
        observed: spot_changed,
        reactivated: previously_inactive,
        rates_replaced:
      )
    end

    def synchronize_rates!(spot, incoming_rates, created:)
      if created
        spot.parking_rates.create!(incoming_rates)
        return false
      end

      return false unless rates_changed?(spot, incoming_rates)

      spot.parking_rates.delete_all
      spot.parking_rates.create!(incoming_rates)
      true
    end

    def rates_changed?(spot, incoming_rates)
      existing_rates = spot.parking_rates.map do |rate|
        rate.attributes.slice(*RecordMapper::RATE_FIELDS)
      end

      canonicalize(existing_rates) != canonicalize(incoming_rates)
    end

    def canonicalize(rates)
      rates.map do |rate|
        RecordMapper::RATE_FIELDS.map { |field| [ field, rate[field] ] }
      end.sort_by(&:to_s)
    end

    def count_result!(
      counters,
      created:,
      updated:,
      observed:,
      reactivated:,
      rates_replaced:
    )
      counters[:processed] += 1
      counters[:reactivated] += 1 if reactivated
      counters[:rates_replaced] += 1 if rates_replaced

      if created
        counters[:created] += 1
      elsif updated
        counters[:updated] += 1
      elsif observed
        counters[:observed] += 1
      else
        counters[:unchanged] += 1
      end
    end
  end
end
