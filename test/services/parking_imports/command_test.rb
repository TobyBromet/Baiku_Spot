require "test_helper"
require "fileutils"
require "json"
require "stringio"
require "tmpdir"

module ParkingImports
  class CommandTest < ActiveSupport::TestCase
    SAMPLE_PATH = Rails.root.join(
      "verification/parking_imports/suginami_verification_batch.json"
    ).freeze

    test "validates the real sample with metadata, warnings, and zero writes" do
      source = SAMPLE_PATH.binread
      counts = database_counts

      outcome, output, errors = run_command(
        path: SAMPLE_PATH.to_s,
        mode: :validate
      )

      assert_predicate outcome, :success?
      assert_empty errors
      assert_includes output, "Parking import validation passed"
      assert_includes output, "File: #{SAMPLE_PATH}"
      assert_includes output, "Schema version: 1"
      assert_includes output, "Source: JMPSA"
      assert_includes output, "Search complete: false"
      assert_includes output, "Records: 10"
      assert_includes output, "Warnings: 1"
      assert_includes output, "No database changes were made."
      assert_equal counts, database_counts
      assert_equal source, SAMPLE_PATH.binread
    end

    test "invalid validation reports every issue without raw records or writes" do
      batch = sample_batch
      batch.dig("records", 0, "parking_spot")["name"] = "SECRET NAME"
      batch.dig("records", 0, "parking_spot")["latitude"] = nil
      batch.dig("records", 1, "notes")["ai"] = "true"

      with_batch_file(batch) do |path|
        outcome, output, errors = run_command(path: path.to_s, mode: :validate)

        assert_not outcome.success?
        assert_empty output
        assert_includes errors, "Parking import validation failed"
        assert_includes errors, "Errors: 2"
        assert_includes errors, "parking_spot.latitude"
        assert_includes errors, "notes.ai"
        assert_not_includes errors, "SECRET NAME"
        assert_includes errors, "No database changes were made."
        assert_equal [ 0, 0 ], database_counts
      end
    end

    test "valid import prints accurate committed counters" do
      outcome, output, errors = run_command(
        path: SAMPLE_PATH.to_s,
        mode: :import
      )

      assert_predicate outcome, :success?
      assert_empty errors
      assert_includes output, "Parking import completed"
      assert_includes output, "Processed: 10"
      assert_includes output, "Created: 10"
      assert_includes output, "Rates replaced: 0"
      assert_includes output, "Warnings: 1"
      assert_includes output, "Database changes were committed."
      assert_equal [ 10, 35 ], database_counts
    end

    test "unchanged import reports that no database changes were required" do
      Importer.call(batch: sample_batch)

      outcome, output, errors = run_command(
        path: SAMPLE_PATH.to_s,
        mode: :import
      )

      assert_predicate outcome, :success?
      assert_empty errors
      assert_includes output, "Unchanged: 10"
      assert_includes output, "No database changes were required."
    end

    test "invalid import reports failure and commits nothing" do
      batch = sample_batch
      batch.dig("records", 1, "parking_spot")["longitude"] = nil

      with_batch_file(batch) do |path|
        outcome, output, errors = run_command(path: path.to_s, mode: :import)

        assert_not outcome.success?
        assert_empty output
        assert_includes errors, "parking_spot.longitude"
        assert errors.end_with?(
          "Import failed\nNo database changes were committed.\n"
        )
        assert_equal [ 0, 0 ], database_counts
      end
    end

    test "file errors are concise and return failure" do
      outcome, output, errors = run_command(
        path: "missing-file.json",
        mode: :validate
      )

      assert_not outcome.success?
      assert_instance_of FileError, outcome.error
      assert_empty output
      assert_includes errors, Rails.root.join("missing-file.json").to_s
      assert_includes errors, "file does not exist"
      assert_not_includes errors, "Traceback"
    end

    test "invalid JSON is reported without exposing file contents" do
      with_text_file('{"secret":"DO NOT SHOW"') do |path|
        outcome, output, errors = run_command(path: path.to_s, mode: :import)

        assert_not outcome.success?
        assert_empty output
        assert_includes errors, "invalid JSON"
        assert_not_includes errors, "DO NOT SHOW"
        assert errors.end_with?(
          "Import failed\nNo database changes were committed.\n"
        )
      end
    end

    test "validation remains available in production" do
      outcome, output, errors = run_command(
        path: SAMPLE_PATH.to_s,
        mode: :validate,
        environment: "production"
      )

      assert_predicate outcome, :success?
      assert_empty errors
      assert_includes output, "No database changes were made."
      assert_equal [ 0, 0 ], database_counts
    end

    test "production import refuses every authorization except exact one" do
      [ nil, "", "true", "01" ].each do |authorization|
        outcome, output, errors = run_command(
          path: SAMPLE_PATH.to_s,
          mode: :import,
          environment: "production",
          production_authorization: authorization
        )

        assert_not outcome.success?
        assert_empty output
        assert_includes errors, "Production import refused."
        assert_includes errors, "ALLOW_PRODUCTION_IMPORT=1"
        assert errors.end_with?(
          "Import failed\nNo database changes were committed.\n"
        )
      end
      assert_equal [ 0, 0 ], database_counts
    end

    test "exact production authorization permits a non-interactive import" do
      outcome, output, errors = run_command(
        path: SAMPLE_PATH.to_s,
        mode: :import,
        environment: "production",
        production_authorization: "1"
      )

      assert_predicate outcome, :success?
      assert_empty errors
      assert_includes output, "Created: 10"
      assert_equal [ 10, 35 ], database_counts
    end

    test "unexpected importer failure reports rollback without a stack trace" do
      original_call = Importer.method(:call)
      failure = RuntimeError.new("database exploded")
      Importer.define_singleton_method(:call) do |batch:|
        error = ImportError.unexpected(cause: failure)
        raise error, cause: failure
      end

      outcome, output, errors = run_command(
        path: SAMPLE_PATH.to_s,
        mode: :import
      )

      assert_not outcome.success?
      assert_empty output
      assert_same failure, outcome.error.original_cause
      assert_includes errors, "Parking import failed unexpectedly"
      assert_not_includes errors, "database exploded"
      assert errors.end_with?(
        "Import failed\nNo database changes were committed.\n"
      )
      assert_equal [ 0, 0 ], database_counts
    ensure
      Importer.define_singleton_method(:call, original_call)
    end

    test "unknown command modes are programming errors" do
      assert_raises(ArgumentError) do
        run_command(path: SAMPLE_PATH.to_s, mode: :destroy)
      end
    end

    private

    def run_command(
      path:,
      mode:,
      environment: "test",
      production_authorization: nil
    )
      output = StringIO.new
      errors = StringIO.new
      outcome = Command.call(
        path:,
        mode:,
        stdout: output,
        stderr: errors,
        environment:,
        production_authorization:
      )
      [ outcome, output.string, errors.string ]
    end

    def sample_batch
      JSON.parse(SAMPLE_PATH.read)
    end

    def with_batch_file(batch, &block)
      with_text_file(JSON.generate(batch), &block)
    end

    def with_text_file(contents)
      directory = Pathname(Dir.mktmpdir("baiku-import-command"))
      path = directory.join("batch")
      path.write(contents)
      yield path
    ensure
      FileUtils.remove_entry(directory) if directory&.exist?
    end

    def database_counts
      [ ParkingSpot.count, ParkingRate.count ]
    end
  end
end
