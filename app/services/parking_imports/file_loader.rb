require "json"
require "pathname"

module ParkingImports
  class FileLoader
    def self.call(path:)
      new(path:).call
    end

    def initialize(path:)
      @supplied_path = path
    end

    def call
      unless supplied_path.is_a?(String) && supplied_path.present?
        raise FileError, "FILE is required"
      end

      absolute_path = resolve_path
      unless absolute_path.exist?
        raise FileError.new("file does not exist", path: absolute_path)
      end
      if absolute_path.directory?
        raise FileError.new("path is a directory", path: absolute_path)
      end
      unless absolute_path.file? && absolute_path.readable?
        raise FileError.new("file is not readable", path: absolute_path)
      end

      LoadedFile.new(
        path: absolute_path,
        batch: JSON.parse(absolute_path.read)
      )
    rescue JSON::ParserError
      raise FileError.new("invalid JSON", path: absolute_path)
    rescue Errno::EACCES
      raise FileError.new("file is not readable", path: absolute_path)
    end

    private

    attr_reader :supplied_path

    def resolve_path
      pathname = Pathname(supplied_path)
      pathname = Rails.root.join(pathname) unless pathname.absolute?
      pathname.expand_path
    end
  end
end
