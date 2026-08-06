module ParkingImports
  class ImportError < StandardError
    attr_reader :issues, :warnings, :original_cause

    def self.validation(issues:, warnings:)
      new(
        "Parking import validation failed",
        issues:,
        warnings:
      )
    end

    def self.unexpected(cause:)
      new(
        "Parking import failed unexpectedly",
        original_cause: cause
      )
    end

    def initialize(
      message,
      issues: [],
      warnings: [],
      original_cause: nil
    )
      @issues = issues.freeze
      @warnings = warnings.freeze
      @original_cause = original_cause
      super(message)
    end
  end
end
