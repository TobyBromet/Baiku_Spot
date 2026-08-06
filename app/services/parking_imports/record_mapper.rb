module ParkingImports
  class RecordMapper
    RATE_FIELDS = %w[
      rate_type
      price_yen
      duration_minutes
      duration_days
      duration_months
      period_type
      day_type
      start_time
      end_time
    ].freeze

    def initialize(record:)
      @record = record
    end

    def source_identity
      {
        source_site: source.fetch("site"),
        source_area_id: source.fetch("area_id"),
        source_detail_id: source.fetch("detail_id")
      }
    end

    def parking_spot_attributes
      {
        listing_url: source.fetch("listing_url"),
        provider_url: source["provider_url"],
        source_last_updated_on: source["source_last_updated_on"],
        fetched_at: source["fetched_at"],
        parsed_at: source["parsed_at"],
        normalised_at: source["normalised_at"],
        name: parking_spot.fetch("name"),
        address: parking_spot.fetch("address"),
        latitude: parking_spot.fetch("latitude"),
        longitude: parking_spot.fetch("longitude"),
        parking_type: parking_spot.fetch("parking_type"),
        capacity: parking_spot["capacity"],
        phone_number: parking_spot["phone_number"],
        opening_hours: parking_spot["opening_hours"],
        reservation_required: parking_spot["reservation_required"],
        operator_name: parking_spot["operator_name"],
        has_regular_closures: availability["has_regular_closures"],
        availability_details_en: availability["details_en"],
        availability_details_jp: availability["details_jp"],
        availability_ai: availability.fetch("ai"),
        supports_over_125cc: vehicle_restrictions.fetch(
          "supports_over_125cc"
        ),
        supports_large_motorcycles: vehicle_restrictions[
          "supports_large_motorcycles"
        ],
        max_length_cm: vehicle_restrictions["max_length_cm"],
        max_width_cm: vehicle_restrictions["max_width_cm"],
        max_height_cm: vehicle_restrictions["max_height_cm"],
        max_displacement_cc: vehicle_restrictions["max_displacement_cc"],
        covered: vehicle_restrictions["covered"],
        vehicle_restrictions_ai: vehicle_restrictions.fetch("ai"),
        notes_en: notes["en"] || [],
        notes_jp: notes["jp"] || [],
        notes_ai: notes.fetch("ai"),
        source_evidence: record["source_evidence"] || {}
      }
    end

    def parking_rate_attributes
      (record["prices"] || []).map do |rate|
        rate.slice(*RATE_FIELDS)
      end
    end

    private

    attr_reader :record

    def source
      @source ||= record.fetch("source")
    end

    def parking_spot
      @parking_spot ||= record.fetch("parking_spot")
    end

    def availability
      @availability ||= record.fetch("availability")
    end

    def vehicle_restrictions
      @vehicle_restrictions ||= record.fetch("vehicle_restrictions")
    end

    def notes
      @notes ||= record.fetch("notes")
    end
  end
end
