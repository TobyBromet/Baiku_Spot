namespace :parking_imports do
  desc "Validate a parking import file without writing data"
  task validate: :environment do
    outcome = ParkingImports::Command.call(
      path: ENV["FILE"],
      mode: :validate
    )
    abort unless outcome.success?
  end

  desc "Validate and import a parking import file"
  task import: :environment do
    outcome = ParkingImports::Command.call(
      path: ENV["FILE"],
      mode: :import
    )
    abort unless outcome.success?
  end
end
