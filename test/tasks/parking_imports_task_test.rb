require "test_helper"
require "rake"

module ParkingImports
  class ParkingImportsTaskTest < ActiveSupport::TestCase
    setup do
      Rails.application.load_tasks unless Rake::Task.task_defined?(
        "parking_imports:validate"
      )
      @original_file = ENV["FILE"]
      @original_call = Command.method(:call)
      validate_task.reenable
      import_task.reenable
    end

    teardown do
      ENV["FILE"] = @original_file
      Command.define_singleton_method(:call, @original_call)
    end

    test "both tasks load the environment" do
      assert_includes validate_task.prerequisites, "environment"
      assert_includes import_task.prerequisites, "environment"
    end

    test "tasks delegate the required file and correct mode" do
      calls = []
      Command.define_singleton_method(:call) do |path:, mode:|
        calls << { path:, mode: }
        Command::Outcome.new(success: true, error: nil)
      end
      ENV["FILE"] = "verification/sample"

      validate_task.invoke
      import_task.invoke

      assert_equal [
        { path: "verification/sample", mode: :validate },
        { path: "verification/sample", mode: :import }
      ], calls
    end

    test "a failed command produces a non-success process outcome" do
      Command.define_singleton_method(:call) do |path:, mode:|
        Command::Outcome.new(success: false, error: nil)
      end

      _output, _errors = capture_io do
        assert_raises(SystemExit) { validate_task.invoke }
      end
    end

    test "missing FILE is rejected through the supported task" do
      ENV.delete("FILE")

      _output, errors = capture_io do
        assert_raises(SystemExit) { validate_task.invoke }
      end

      assert_includes errors, "FILE is required"
    end

    private

    def validate_task
      Rake::Task["parking_imports:validate"]
    end

    def import_task
      Rake::Task["parking_imports:import"]
    end
  end
end
