module ParkingImports
  class Command
    MODES = %i[validate import].freeze
    Outcome = Data.define(:success, :error) do
      def success?
        success
      end
    end

    def self.call(
      path:,
      mode:,
      stdout: $stdout,
      stderr: $stderr,
      environment: Rails.env,
      production_authorization: ENV["ALLOW_PRODUCTION_IMPORT"]
    )
      new(
        path:,
        mode:,
        stdout:,
        stderr:,
        environment:,
        production_authorization:
      ).call
    end

    def initialize(
      path:,
      mode:,
      stdout:,
      stderr:,
      environment:,
      production_authorization:
    )
      raise ArgumentError, "unsupported mode: #{mode}" unless MODES.include?(mode)

      @path = path
      @mode = mode
      @stdout = stdout
      @stderr = stderr
      @environment = environment.to_s
      @production_authorization = production_authorization
    end

    def call
      loaded_file = FileLoader.call(path:)
      return refuse_production_import(loaded_file) if production_import_refused?

      mode == :validate ? validate(loaded_file) : import(loaded_file)
    rescue FileError => error
      file_failure(error)
    end

    private

    attr_reader :path,
                :mode,
                :stdout,
                :stderr,
                :environment,
                :production_authorization

    def validate(loaded_file)
      validation = BatchValidator.call(batch: loaded_file.batch)
      if validation.valid?
        validation_success(loaded_file, validation)
      else
        validation_failure(loaded_file, validation)
      end
    end

    def import(loaded_file)
      result = Importer.call(batch: loaded_file.batch)
      import_success(loaded_file, result)
    rescue ImportError => error
      import_failure(loaded_file, error)
    end

    def validation_success(loaded_file, validation)
      stdout.puts "Parking import validation passed", ""
      print_metadata(stdout, loaded_file)
      print_warnings(stdout, validation.warnings)
      stdout.puts "", "No database changes were made."
      Outcome.new(success: true, error: nil)
    end

    def validation_failure(loaded_file, validation)
      stderr.puts "Parking import validation failed", ""
      print_metadata(stderr, loaded_file)
      stderr.puts "Errors: #{validation.issues.length}"
      print_warnings(stderr, validation.warnings)
      print_items(stderr, validation.issues)
      stderr.puts "", "No database changes were made."
      Outcome.new(success: false, error: validation)
    end

    def import_success(loaded_file, result)
      stdout.puts "Parking import completed", ""
      print_metadata(stdout, loaded_file)
      stdout.puts ""
      Importer::COUNTERS.each do |counter|
        stdout.puts "#{counter.to_s.humanize}: #{result.public_send(counter)}"
      end
      print_warnings(stdout, result.warnings)
      stdout.puts ""
      if database_changed?(result)
        stdout.puts "Database changes were committed."
      else
        stdout.puts "No database changes were required."
      end
      Outcome.new(success: true, error: nil)
    end

    def import_failure(loaded_file, error)
      stderr.puts "Parking import validation failed", "" if error.issues.any?
      print_metadata(stderr, loaded_file)
      if error.issues.any?
        stderr.puts "Errors: #{error.issues.length}"
        print_warnings(stderr, error.warnings)
        print_items(stderr, error.issues)
      else
        stderr.puts "Error: #{error.message}"
      end
      stderr.puts "", "Import failed", "No database changes were committed."
      Outcome.new(success: false, error: error)
    end

    def file_failure(error)
      stderr.puts failure_heading, ""
      stderr.puts "File: #{error.path}" if error.path
      stderr.puts "Error: #{error.message}"
      if mode == :import
        stderr.puts "", "Import failed", "No database changes were committed."
      else
        stderr.puts "", "No database changes were made."
      end
      Outcome.new(success: false, error: error)
    end

    def refuse_production_import(loaded_file)
      stderr.puts "Production import refused.", ""
      stderr.puts "File: #{loaded_file.path}"
      stderr.puts "Set ALLOW_PRODUCTION_IMPORT=1 to confirm this operation."
      stderr.puts "No database changes were made."
      stderr.puts "", "Import failed", "No database changes were committed."
      Outcome.new(success: false, error: nil)
    end

    def production_import_refused?
      mode == :import &&
        environment == "production" &&
        production_authorization != "1"
    end

    def failure_heading
      mode == :import ? "Parking import file error" :
        "Parking import validation failed"
    end

    def print_metadata(output, loaded_file)
      batch = loaded_file.batch
      metadata = batch.is_a?(Hash) && batch["import"].is_a?(Hash) ?
        batch["import"] : {}
      scope = metadata["scope"].is_a?(Hash) ? metadata["scope"] : {}
      records = batch.is_a?(Hash) && batch["records"].is_a?(Array) ?
        batch["records"].length : "invalid"

      output.puts "File: #{loaded_file.path}"
      output.puts "Schema version: #{display(metadata['schema_version'])}"
      output.puts "Source: #{display(metadata['source_site'])}"
      output.puts "Run: #{display(metadata['run_id'])}"
      output.puts "Scope: #{scope_summary(scope)}"
      output.puts "Search complete: #{display(metadata['search_complete'])}"
      output.puts "Records: #{records}"
    end

    def scope_summary(scope)
      %w[area_id section parking_type].map do |field|
        display(scope[field])
      end.join(" / ")
    end

    def display(value)
      value.nil? ? "missing" : value
    end

    def print_warnings(output, warnings)
      output.puts "Warnings: #{warnings.length}"
      print_items(output, warnings)
    end

    def print_items(output, items)
      items.each do |item|
        output.puts ""
        output.puts item_location(item)
        output.puts "  #{item.path}: #{item.message}"
      end
    end

    def item_location(item)
      record = item.record_index.nil? ? "document" :
        "record #{item.record_index + 1}"
      identity = item.source_identity&.values_at(
        :source_site,
        :source_area_id,
        :source_detail_id
      )&.compact
      identity&.any? ? "[#{record}] #{identity.join('/')}" : "[#{record}]"
    end

    def database_changed?(result)
      result.created.positive? ||
        result.updated.positive? ||
        result.observed.positive?
    end
  end
end
