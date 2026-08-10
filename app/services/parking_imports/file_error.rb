module ParkingImports
  class FileError < StandardError
    attr_reader :path

    def initialize(message, path: nil)
      @path = path
      super(message)
    end
  end
end
