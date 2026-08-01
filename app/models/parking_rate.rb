class ParkingRate < ApplicationRecord
  RATE_TYPES = %w[
    base
    maximum
    long_term
    monthly
  ].freeze

  DAY_TYPES = %w[
    all
    weekday
    weekend
    saturday
    sunday
    holiday
    weekend_holiday
    unknown
  ].freeze

  PERIOD_TYPES = %w[
    calendar_day
    rolling
    unspecified
  ].freeze

  TIME_PATTERN = /\A(?:[01]\d|2[0-3]):[0-5]\d\z/
  END_TIME_PATTERN = /\A(?:(?:[01]\d|2[0-3]):[0-5]\d|24:00)\z/

  belongs_to :parking_spot,
             inverse_of: :parking_rates

  validates :rate_type,
            presence: true,
            inclusion: { in: RATE_TYPES }

  validates :price_yen,
            presence: true,
            numericality: {
              only_integer: true,
              greater_than_or_equal_to: 0
            }

  validates :day_type,
            presence: true,
            inclusion: { in: DAY_TYPES }

  validates :duration_minutes,
            :duration_days,
            :duration_months,
            numericality: {
              only_integer: true,
              greater_than: 0
            },
            allow_nil: true

  validates :period_type,
            inclusion: { in: PERIOD_TYPES },
            allow_nil: true

  validates :duration_minutes,
            presence: true,
            if: :base_rate?

  validates :period_type,
            presence: true,
            if: :maximum_rate?

  validates :duration_days,
            presence: true,
            if: :long_term_rate?

  validates :duration_months,
            presence: true,
            if: :monthly_rate?

  validate :time_boundaries_must_be_paired
  validate :time_boundaries_must_be_valid

  private

  def base_rate?
    rate_type == "base"
  end

  def maximum_rate?
    rate_type == "maximum"
  end

  def long_term_rate?
    rate_type == "long_term"
  end

  def monthly_rate?
    rate_type == "monthly"
  end

  def time_boundaries_must_be_paired
    return if start_time.present? == end_time.present?

    errors.add(:base, "start and end times must both be present or absent")
  end

  def time_boundaries_must_be_valid
    start_valid = start_time.blank? ||
      (start_time.is_a?(String) && TIME_PATTERN.match?(start_time))
    end_valid = end_time.blank? ||
      (end_time.is_a?(String) && END_TIME_PATTERN.match?(end_time))

    errors.add(:start_time, "must use HH:MM from 00:00 to 23:59") unless start_valid
    errors.add(:end_time, "must use HH:MM from 00:00 to 24:00") unless end_valid

    return unless start_valid && end_valid
    return if start_time.blank? || end_time.blank?
    return unless start_time == end_time

    errors.add(:base, "start and end times must not be equal")
  end
end
