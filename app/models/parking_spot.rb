class ParkingSpot < ApplicationRecord
  has_many :parking_rates,
           inverse_of: :parking_spot,
           dependent: :destroy
end
