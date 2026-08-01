class ParkingRate < ApplicationRecord
  belongs_to :parking_spot,
             inverse_of: :parking_rates
end
