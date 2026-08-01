class ParkingSpot < ApplicationRecord
  PARKING_TYPES = %w[
    temporary
    monthly
    mixed
    unknown
  ].freeze

  LISTING_STATUSES = %w[
    active
    unverified
    removed
  ].freeze

  has_many :parking_rates,
           inverse_of: :parking_spot,
           dependent: :destroy

  validates :source_site,
            :source_area_id,
            :source_detail_id,
            :listing_url,
            :name,
            :address,
            :parking_type,
            presence: true

  validates :source_detail_id,
            uniqueness: {
              scope: [
                :source_site,
                :source_area_id
              ]
            }

  validates :latitude,
            presence: true,
            numericality: {
              greater_than_or_equal_to: -90,
              less_than_or_equal_to: 90
            }

  validates :longitude,
            presence: true,
            numericality: {
              greater_than_or_equal_to: -180,
              less_than_or_equal_to: 180
            }

  validates :parking_type,
            inclusion: { in: PARKING_TYPES }

  validates :listing_status,
            inclusion: { in: LISTING_STATUSES }

  validates :capacity,
            numericality: {
              only_integer: true,
              greater_than_or_equal_to: 0
            },
            allow_nil: true

  validates :max_length_cm,
            :max_width_cm,
            :max_height_cm,
            :max_displacement_cc,
            numericality: {
              only_integer: true,
              greater_than: 0
            },
            allow_nil: true

  validate :notes_must_be_arrays
  validate :source_evidence_must_be_an_object

  private

  def notes_must_be_arrays
    errors.add(:notes_en, "must be an array") unless notes_en.is_a?(Array)
    errors.add(:notes_jp, "must be an array") unless notes_jp.is_a?(Array)
  end

  def source_evidence_must_be_an_object
    return if source_evidence.is_a?(Hash)

    errors.add(:source_evidence, "must be an object")
  end
end
