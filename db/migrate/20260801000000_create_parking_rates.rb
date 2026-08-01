class CreateParkingRates < ActiveRecord::Migration[8.1]
  def change
    create_table :parking_rates do |t|
      t.references :parking_spot, null: false, foreign_key: true

      t.string :rate_type, null: false
      t.integer :price_yen, null: false
      t.integer :duration_minutes
      t.integer :duration_days
      t.integer :duration_months
      t.string :period_type
      t.string :day_type, null: false
      t.string :start_time
      t.string :end_time

      t.timestamps
    end

    add_check_constraint :parking_rates,
                         "price_yen >= 0",
                         name: "parking_rates_price_yen_non_negative"
    add_check_constraint :parking_rates,
                         "duration_minutes IS NULL OR duration_minutes > 0",
                         name: "parking_rates_duration_minutes_positive"
    add_check_constraint :parking_rates,
                         "duration_days IS NULL OR duration_days > 0",
                         name: "parking_rates_duration_days_positive"
    add_check_constraint :parking_rates,
                         "duration_months IS NULL OR duration_months > 0",
                         name: "parking_rates_duration_months_positive"
    add_check_constraint :parking_rates,
                         "rate_type IN ('base', 'maximum', 'long_term', 'monthly')",
                         name: "parking_rates_rate_type_allowed"
    add_check_constraint :parking_rates,
                         "day_type IN ('all', 'weekday', 'weekend', 'saturday', 'sunday', 'holiday', 'weekend_holiday', 'unknown')",
                         name: "parking_rates_day_type_allowed"
    add_check_constraint :parking_rates,
                         "period_type IS NULL OR period_type IN ('calendar_day', 'rolling', 'unspecified')",
                         name: "parking_rates_period_type_allowed"
    add_check_constraint :parking_rates,
                         "(start_time IS NULL AND end_time IS NULL) OR (start_time IS NOT NULL AND end_time IS NOT NULL)",
                         name: "parking_rates_time_boundaries_paired"
  end
end
