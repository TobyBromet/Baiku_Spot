require "date"
require "time"

module ParkingImports
  class BatchValidator
    BOOLEAN_VALUES = [ true, false ].freeze
    RECORD_KEYS = %w[
      source
      parking_spot
      availability
      vehicle_restrictions
      prices
      notes
      source_evidence
    ].freeze
    SECTION_KEYS = {
      "source" => %w[
        site area_id detail_id listing_url provider_url
        source_last_updated_on fetched_at parsed_at normalised_at
      ],
      "parking_spot" => %w[
        name address latitude longitude parking_type capacity phone_number
        opening_hours reservation_required operator_name
      ],
      "availability" => %w[
        ai has_regular_closures details_en details_jp
      ],
      "vehicle_restrictions" => %w[
        ai supports_over_125cc supports_large_motorcycles max_length_cm
        max_width_cm max_height_cm max_displacement_cc covered
      ],
      "notes" => %w[ai en jp]
    }.freeze
    RATE_KEYS = RecordMapper::RATE_FIELDS.freeze
    SPOT_PATHS = {
      "listing_url" => "source.listing_url",
      "provider_url" => "source.provider_url",
      "source_last_updated_on" => "source.source_last_updated_on",
      "fetched_at" => "source.fetched_at",
      "parsed_at" => "source.parsed_at",
      "normalised_at" => "source.normalised_at",
      "name" => "parking_spot.name",
      "address" => "parking_spot.address",
      "latitude" => "parking_spot.latitude",
      "longitude" => "parking_spot.longitude",
      "parking_type" => "parking_spot.parking_type",
      "capacity" => "parking_spot.capacity",
      "phone_number" => "parking_spot.phone_number",
      "opening_hours" => "parking_spot.opening_hours",
      "reservation_required" => "parking_spot.reservation_required",
      "operator_name" => "parking_spot.operator_name",
      "has_regular_closures" => "availability.has_regular_closures",
      "availability_details_en" => "availability.details_en",
      "availability_details_jp" => "availability.details_jp",
      "availability_ai" => "availability.ai",
      "supports_over_125cc" => (
        "vehicle_restrictions.supports_over_125cc"
      ),
      "supports_large_motorcycles" => (
        "vehicle_restrictions.supports_large_motorcycles"
      ),
      "max_length_cm" => "vehicle_restrictions.max_length_cm",
      "max_width_cm" => "vehicle_restrictions.max_width_cm",
      "max_height_cm" => "vehicle_restrictions.max_height_cm",
      "max_displacement_cc" => (
        "vehicle_restrictions.max_displacement_cc"
      ),
      "covered" => "vehicle_restrictions.covered",
      "vehicle_restrictions_ai" => "vehicle_restrictions.ai",
      "notes_en" => "notes.en",
      "notes_jp" => "notes.jp",
      "notes_ai" => "notes.ai",
      "source_evidence" => "source_evidence"
    }.freeze

    def self.call(batch:)
      new(batch:).call
    end

    def initialize(batch:)
      @batch = batch
      @document_issues = []
      @identity_issues = []
      @record_issues = []
      @warnings = []
      @identities = {}
    end

    def call
      unless batch.is_a?(Hash)
        add_document_issue("invalid_type", "$", "must be an object")
        return result
      end

      validate_document
      validate_identities if records.is_a?(Array)
      validate_records if records.is_a?(Array)
      result
    end

    private

    attr_reader :batch,
                :document_issues,
                :identity_issues,
                :record_issues,
                :warnings,
                :identities

    def metadata
      batch["import"]
    end

    def records
      batch["records"]
    end

    def validate_document
      warn_unknown_keys(batch, %w[import records], nil, nil, "$")

      unless metadata.is_a?(Hash)
        code = batch.key?("import") ? "invalid_type" : "missing_field"
        add_document_issue(code, "import", "must be an object")
      end
      unless records.is_a?(Array)
        code = batch.key?("records") ? "invalid_type" : "missing_field"
        add_document_issue(code, "records", "must be an array")
      end
      return unless metadata.is_a?(Hash)

      warn_unknown_keys(
        metadata,
        %w[
          schema_version source_site run_id observed_at scope search_complete
        ],
        nil,
        nil,
        "import"
      )
      validate_schema_version
      required_string(metadata, "source_site", "import.source_site")
      required_string(metadata, "run_id", "import.run_id")
      validate_timestamp(metadata, "observed_at", "import.observed_at", true)
      validate_scope
      validate_required_boolean(
        metadata,
        "search_complete",
        "import.search_complete"
      )
    end

    def validate_schema_version
      unless metadata.key?("schema_version")
        add_document_issue(
          "missing_field",
          "import.schema_version",
          "is required"
        )
        return
      end
      version = metadata["schema_version"]
      unless version.is_a?(Integer)
        add_document_issue(
          "invalid_type",
          "import.schema_version",
          "must be an integer"
        )
        return
      end
      return if SUPPORTED_SCHEMA_VERSIONS.include?(version)

      add_document_issue(
        "unsupported_schema_version",
        "import.schema_version",
        "is not supported"
      )
    end

    def validate_scope
      scope = metadata["scope"]
      unless scope.is_a?(Hash)
        code = metadata.key?("scope") ? "invalid_type" : "missing_field"
        add_document_issue(code, "import.scope", "must be an object")
        return
      end

      warn_unknown_keys(
        scope,
        %w[area_id section parking_type],
        nil,
        nil,
        "import.scope"
      )
      required_string(scope, "area_id", "import.scope.area_id")
      required_string(scope, "section", "import.scope.section")
      return unless required_string(
        scope,
        "parking_type",
        "import.scope.parking_type"
      )
      return if ParkingSpot::PARKING_TYPES.include?(scope["parking_type"])

      add_document_issue(
        "unsupported_value",
        "import.scope.parking_type",
        "is not supported"
      )
    end

    def validate_identities
      complete_identities = Hash.new { |hash, key| hash[key] = [] }

      records.each_with_index do |record, index|
        unless record.is_a?(Hash)
          add_identity_issue(
            "invalid_type",
            index,
            nil,
            "records[#{index}]",
            "must be an object"
          )
          next
        end
        source = record["source"]
        unless source.is_a?(Hash)
          code = record.key?("source") ? "invalid_type" : "missing_field"
          add_identity_issue(code, index, nil, "source", "must be an object")
          next
        end

        identity = partial_identity(source)
        identities[index] = identity
        components = {
          "site" => :source_site,
          "area_id" => :source_area_id,
          "detail_id" => :source_detail_id
        }
        component_results = components.map do |field, _attribute|
          validate_identity_component(source, field, index, identity)
        end
        complete = component_results.all?
        if complete
          key = components.values.map { |attribute| identity[attribute] }
          complete_identities[key] << index
        end
      end

      complete_identities.each_value do |indexes|
        next unless indexes.length > 1

        indexes.each do |index|
          add_identity_issue(
            "duplicate_identity",
            index,
            identities[index],
            "source",
            "is duplicated within the batch"
          )
        end
      end
    end

    def validate_identity_component(source, field, index, identity)
      path = "source.#{field}"
      unless source.key?(field)
        add_identity_issue(
          "missing_field", index, identity, path, "is required"
        )
        return false
      end
      value = source[field]
      unless value.is_a?(String) && value.present?
        add_identity_issue(
          "invalid_type", index, identity, path, "must be a non-empty string"
        )
        return false
      end
      true
    end

    def partial_identity(source)
      {
        source_site: source["site"],
        source_area_id: source["area_id"],
        source_detail_id: source["detail_id"]
      }.select { |_key, value| value.is_a?(String) }
    end

    def validate_records
      records.each_with_index do |record, index|
        next unless record.is_a?(Hash)

        identity = identities[index]
        starting_issue_count = record_issues.length
        warn_unknown_keys(record, RECORD_KEYS, index, identity, "record")
        validate_record_contract(record, index, identity)
        next if identity_issues.any? do |issue|
          issue.record_index == index && issue.code != "duplicate_identity"
        end
        next unless record_issues.length == starting_issue_count

        validate_with_models(record, index, identity)
      end
    end

    def validate_record_contract(record, index, identity)
      source = record["source"]
      validate_source(source, index, identity) if source.is_a?(Hash)

      spot = required_section(record, "parking_spot", index, identity)
      validate_spot(spot, index, identity) if spot

      availability = required_section(
        record, "availability", index, identity
      )
      validate_availability(availability, index, identity) if availability

      restrictions = required_section(
        record, "vehicle_restrictions", index, identity
      )
      validate_restrictions(restrictions, index, identity) if restrictions

      notes = required_section(record, "notes", index, identity)
      validate_notes(notes, index, identity) if notes
      validate_source_evidence(record, index, identity)
      validate_prices(record, index, identity)
    end

    def validate_source(source, index, identity)
      warn_unknown_keys(
        source, SECTION_KEYS.fetch("source"), index, identity, "source"
      )
      required_string_record(
        source, "listing_url", index, identity, "source.listing_url"
      )
      optional_string_fields(
        source,
        %w[provider_url],
        "source",
        index,
        identity
      )
      validate_date(
        source,
        "source_last_updated_on",
        "source.source_last_updated_on",
        index,
        identity
      )
      %w[fetched_at parsed_at normalised_at].each do |field|
        validate_record_timestamp(source, field, "source.#{field}", index, identity)
      end
    end

    def validate_spot(spot, index, identity)
      warn_unknown_keys(
        spot, SECTION_KEYS.fetch("parking_spot"), index, identity,
        "parking_spot"
      )
      %w[name address parking_type].each do |field|
        required_string_record(
          spot, field, index, identity, "parking_spot.#{field}"
        )
      end
      %w[latitude longitude].each do |field|
        required_type_record(
          spot, field, Numeric, index, identity, "parking_spot.#{field}"
        )
      end
      optional_type_fields(
        spot, %w[capacity], Integer, "parking_spot", index, identity
      )
      optional_string_fields(
        spot,
        %w[phone_number opening_hours operator_name],
        "parking_spot",
        index,
        identity
      )
      optional_boolean_fields(
        spot, %w[reservation_required], "parking_spot", index, identity
      )
    end

    def validate_availability(section, index, identity)
      warn_unknown_keys(
        section, SECTION_KEYS.fetch("availability"), index, identity,
        "availability"
      )
      required_boolean_record(section, "ai", index, identity, "availability.ai")
      optional_boolean_fields(
        section,
        %w[has_regular_closures],
        "availability",
        index,
        identity
      )
      optional_string_fields(
        section,
        %w[details_en details_jp],
        "availability",
        index,
        identity
      )
    end

    def validate_restrictions(section, index, identity)
      warn_unknown_keys(
        section,
        SECTION_KEYS.fetch("vehicle_restrictions"),
        index,
        identity,
        "vehicle_restrictions"
      )
      required_boolean_record(
        section, "ai", index, identity, "vehicle_restrictions.ai"
      )
      required_nullable_boolean_record(
        section,
        "supports_over_125cc",
        index,
        identity,
        "vehicle_restrictions.supports_over_125cc"
      )
      optional_boolean_fields(
        section,
        %w[supports_large_motorcycles covered],
        "vehicle_restrictions",
        index,
        identity
      )
      optional_type_fields(
        section,
        %w[max_length_cm max_width_cm max_height_cm max_displacement_cc],
        Integer,
        "vehicle_restrictions",
        index,
        identity
      )
    end

    def validate_notes(section, index, identity)
      warn_unknown_keys(
        section, SECTION_KEYS.fetch("notes"), index, identity, "notes"
      )
      required_boolean_record(section, "ai", index, identity, "notes.ai")
      optional_type_fields(
        section, %w[en jp], Array, "notes", index, identity
      )
    end

    def validate_source_evidence(record, index, identity)
      return unless record.key?("source_evidence")
      return if record["source_evidence"].nil?
      return if record["source_evidence"].is_a?(Hash)

      add_record_issue(
        "invalid_type",
        index,
        identity,
        "source_evidence",
        "must be an object or null"
      )
    end

    def validate_prices(record, index, identity)
      prices = record["prices"]
      if prices.nil?
        add_warning(
          "no_rates", index, identity, "prices", "contains no rates"
        )
        return
      end
      unless prices.is_a?(Array)
        add_record_issue(
          "invalid_type", index, identity, "prices", "must be an array"
        )
        return
      end
      if prices.empty?
        add_warning(
          "no_rates", index, identity, "prices", "contains no rates"
        )
      end

      prices.each_with_index do |rate, rate_index|
        path = "prices[#{rate_index}]"
        unless rate.is_a?(Hash)
          add_record_issue(
            "invalid_type", index, identity, path, "must be an object"
          )
          next
        end
        warn_unknown_keys(rate, RATE_KEYS, index, identity, path)
        %w[rate_type day_type].each do |field|
          required_string_record(
            rate, field, index, identity, "#{path}.#{field}"
          )
        end
        required_type_record(
          rate, "price_yen", Integer, index, identity, "#{path}.price_yen"
        )
        optional_type_fields(
          rate,
          %w[duration_minutes duration_days duration_months],
          Integer,
          path,
          index,
          identity
        )
        optional_string_fields(
          rate,
          %w[period_type start_time end_time],
          path,
          index,
          identity
        )
      end
    end

    def validate_with_models(record, index, identity)
      mapper = RecordMapper.new(record:)
      spot = ParkingSpot.find_or_initialize_by(mapper.source_identity)
      spot.assign_attributes(mapper.parking_spot_attributes)
      add_model_errors(spot, index, identity)

      mapper.parking_rate_attributes.each_with_index do |attributes, rate_index|
        rate = spot.parking_rates.build(attributes)
        add_rate_errors(rate, index, identity, rate_index)
      end
    end

    def add_model_errors(spot, index, identity)
      return if spot.valid?

      spot.errors.each do |error|
        attribute = error.attribute.to_s
        add_record_issue(
          "invalid_#{attribute}",
          index,
          identity,
          SPOT_PATHS.fetch(attribute, "parking_spot.#{attribute}"),
          error.message
        )
      end
    end

    def add_rate_errors(rate, index, identity, rate_index)
      return if rate.valid?

      rate.errors.each do |error|
        attribute = error.attribute.to_s
        path = "prices[#{rate_index}]"
        path = "#{path}.#{attribute}" unless attribute == "base"
        add_record_issue(
          "invalid_#{attribute}",
          index,
          identity,
          path,
          error.message
        )
      end
    end

    def required_section(record, key, index, identity)
      unless record.key?(key)
        add_record_issue(
          "missing_field", index, identity, key, "is required"
        )
        return
      end
      value = record[key]
      unless value.is_a?(Hash)
        add_record_issue(
          "invalid_type", index, identity, key, "must be an object"
        )
        return
      end
      value
    end

    def required_string(hash, key, path)
      unless hash.key?(key)
        add_document_issue("missing_field", path, "is required")
        return false
      end
      unless hash[key].is_a?(String) && hash[key].present?
        add_document_issue(
          "invalid_type", path, "must be a non-empty string"
        )
        return false
      end
      true
    end

    def required_string_record(hash, key, index, identity, path)
      required_type_record(hash, key, String, index, identity, path) do |value|
        value.present?
      end
    end

    def required_type_record(
      hash,
      key,
      type,
      index,
      identity,
      path
    )
      unless hash.key?(key)
        add_record_issue(
          "missing_field", index, identity, path, "is required"
        )
        return false
      end
      value = hash[key]
      valid = value.is_a?(type)
      valid &&= yield(value) if valid && block_given?
      return true if valid

      add_record_issue(
        "invalid_type",
        index,
        identity,
        path,
        "must be a #{type.name.downcase}"
      )
      false
    end

    def validate_required_boolean(hash, key, path)
      unless hash.key?(key)
        add_document_issue("missing_field", path, "is required")
        return
      end
      return if BOOLEAN_VALUES.include?(hash[key])

      add_document_issue("invalid_type", path, "must be true or false")
    end

    def required_boolean_record(hash, key, index, identity, path)
      unless hash.key?(key)
        add_record_issue(
          "missing_field", index, identity, path, "is required"
        )
        return
      end
      return if BOOLEAN_VALUES.include?(hash[key])

      add_record_issue(
        "invalid_type", index, identity, path, "must be true or false"
      )
    end

    def required_nullable_boolean_record(hash, key, index, identity, path)
      unless hash.key?(key)
        add_record_issue(
          "missing_field", index, identity, path, "is required"
        )
        return
      end
      return if hash[key].nil? || BOOLEAN_VALUES.include?(hash[key])

      add_record_issue(
        "invalid_type", index, identity, path, "must be true, false, or null"
      )
    end

    def optional_type_fields(hash, fields, type, prefix, index, identity)
      fields.each do |field|
        value = hash[field]
        next if value.nil? || value.is_a?(type)

        add_record_issue(
          "invalid_type",
          index,
          identity,
          "#{prefix}.#{field}",
          "must be #{type.name.downcase} or null"
        )
      end
    end

    def optional_string_fields(hash, fields, prefix, index, identity)
      optional_type_fields(hash, fields, String, prefix, index, identity)
    end

    def optional_boolean_fields(hash, fields, prefix, index, identity)
      fields.each do |field|
        value = hash[field]
        next if value.nil? || BOOLEAN_VALUES.include?(value)

        add_record_issue(
          "invalid_type",
          index,
          identity,
          "#{prefix}.#{field}",
          "must be true, false, or null"
        )
      end
    end

    def validate_timestamp(hash, key, path, required)
      unless hash.key?(key)
        add_document_issue("missing_field", path, "is required") if required
        return
      end
      value = hash[key]
      unless value.is_a?(String)
        add_document_issue("invalid_type", path, "must be an ISO 8601 string")
        return
      end
      Time.iso8601(value)
    rescue ArgumentError
      add_document_issue("invalid_timestamp", path, "must be a valid ISO 8601 timestamp")
    end

    def validate_record_timestamp(hash, key, path, index, identity)
      value = hash[key]
      return if value.nil?
      unless value.is_a?(String)
        add_record_issue(
          "invalid_type", index, identity, path, "must be an ISO 8601 string or null"
        )
        return
      end
      Time.iso8601(value)
    rescue ArgumentError
      add_record_issue(
        "invalid_timestamp", index, identity, path, "must be a valid ISO 8601 timestamp"
      )
    end

    def validate_date(hash, key, path, index, identity)
      value = hash[key]
      return if value.nil?
      unless value.is_a?(String)
        add_record_issue(
          "invalid_type", index, identity, path, "must be an ISO 8601 date or null"
        )
        return
      end
      Date.iso8601(value)
    rescue Date::Error
      add_record_issue(
        "invalid_date", index, identity, path, "must be a valid ISO 8601 date"
      )
    end

    def warn_unknown_keys(hash, allowed, index, identity, prefix)
      unknown_keys = hash.keys.reject do |key|
        key.is_a?(String) && allowed.include?(key)
      end
      unknown_keys.sort_by(&:to_s).each do |key|
        path = prefix == "$" ? key : "#{prefix}.#{key}"
        add_warning(
          "unknown_field",
          index,
          identity,
          path,
          "is ignored"
        )
      end
    end

    def add_document_issue(code, path, message)
      document_issues << Issue.new(
        code:, record_index: nil, source_identity: nil, path:, message:
      )
    end

    def add_identity_issue(code, index, identity, path, message)
      identity_issues << Issue.new(
        code:,
        record_index: index,
        source_identity: identity,
        path:,
        message:
      )
    end

    def add_record_issue(code, index, identity, path, message)
      record_issues << Issue.new(
        code:,
        record_index: index,
        source_identity: identity,
        path:,
        message:
      )
    end

    def add_warning(code, index, identity, path, message)
      warnings << Warning.new(
        code:,
        record_index: index,
        source_identity: identity,
        path:,
        message:
      )
    end

    def result
      ValidationResult.new(
        issues: (
          sort_items(document_issues) +
          sort_items(identity_issues) +
          sort_items(record_issues)
        ).freeze,
        warnings: sort_items(warnings).freeze
      )
    end

    def sort_items(items)
      items.sort_by do |item|
        [
          item.record_index || -1,
          item.path.gsub(/\[(\d+)\]/) do
            format("[%08d]", Regexp.last_match(1))
          end,
          item.code,
          item.message
        ]
      end
    end
  end
end
