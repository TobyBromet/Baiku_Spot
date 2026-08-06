module ParkingImports
  ValidationResult = Data.define(:issues, :warnings) do
    def valid?
      issues.empty?
    end
  end
end
