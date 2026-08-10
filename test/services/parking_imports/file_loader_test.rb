require "test_helper"
require "fileutils"
require "tmpdir"

module ParkingImports
  class FileLoaderTest < ActiveSupport::TestCase
    SAMPLE_PATH = Rails.root.join(
      "verification/parking_imports/suginami_verification_batch.json"
    ).freeze

    test "loads a path relative to Rails root without changing the file" do
      source = SAMPLE_PATH.binread

      loaded = FileLoader.call(
        path: "verification/parking_imports/suginami_verification_batch.json"
      )

      assert_equal SAMPLE_PATH, loaded.path
      assert_equal 10, loaded.batch.fetch("records").length
      assert_equal source, SAMPLE_PATH.binread
    end

    test "loads an absolute external file without requiring a json extension" do
      with_external_file("batch-data", valid_json) do |path|
        loaded = FileLoader.call(path: path.to_s)

        assert_equal path, loaded.path
        assert_equal({ "records" => [] }, loaded.batch)
      end
    end

    test "rejects missing and blank paths" do
      [ nil, "", "   ", 123 ].each do |path|
        error = assert_raises(FileError) do
          FileLoader.call(path:)
        end

        assert_equal "FILE is required", error.message
        assert_nil error.path
      end
    end

    test "rejects a nonexistent path with its resolved absolute location" do
      path = "tmp/does-not-exist.json"

      error = assert_raises(FileError) do
        FileLoader.call(path:)
      end

      assert_equal "file does not exist", error.message
      assert_equal Rails.root.join(path).expand_path, error.path
    end

    test "rejects directories" do
      error = assert_raises(FileError) do
        FileLoader.call(path: Rails.root.to_s)
      end

      assert_equal "path is a directory", error.message
      assert_equal Rails.root, error.path
    end

    test "rejects unreadable files" do
      skip "permission checks are ineffective as root" if Process.uid.zero?

      with_external_file("unreadable", valid_json) do |path|
        path.chmod(0o000)

        error = assert_raises(FileError) do
          FileLoader.call(path: path.to_s)
        end

        assert_equal "file is not readable", error.message
        assert_equal path, error.path
      ensure
        path.chmod(0o600)
      end
    end

    test "rejects invalid JSON without echoing its contents" do
      with_external_file("invalid", '{"secret":"do-not-print"') do |path|
        error = assert_raises(FileError) do
          FileLoader.call(path: path.to_s)
        end

        assert_equal "invalid JSON", error.message
        assert_not_includes error.message, "do-not-print"
      end
    end

    private

    def valid_json
      JSON.generate("records" => [])
    end

    def with_external_file(filename, contents)
      directory = Pathname(Dir.mktmpdir("baiku-import-loader"))
      path = directory.join(filename)
      path.write(contents)
      yield path
    ensure
      FileUtils.remove_entry(directory) if directory&.exist?
    end
  end
end
