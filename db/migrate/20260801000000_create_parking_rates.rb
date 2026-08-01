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
  end
end
