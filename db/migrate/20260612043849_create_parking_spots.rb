class CreateParkingSpots < ActiveRecord::Migration[8.1]
  def change
    create_table :parking_spots do |t|
      t.string :source_site, null: false
      t.string :source_area_id, null: false
      t.string :source_detail_id, null: false
      t.string :listing_url, null: false
      t.string :provider_url
      t.date :source_last_updated_on
      t.datetime :fetched_at
      t.datetime :parsed_at
      t.datetime :normalised_at
      t.string :listing_status, null: false, default: "active"
      t.datetime :last_seen_at
      t.datetime :missing_since_at

      t.string :name, null: false
      t.string :address, null: false
      t.decimal :latitude, precision: 10, scale: 7, null: false
      t.decimal :longitude, precision: 10, scale: 7, null: false
      t.string :parking_type, null: false
      t.integer :capacity
      t.string :phone_number
      t.string :opening_hours
      t.boolean :reservation_required
      t.string :operator_name

      t.boolean :has_regular_closures
      t.text :availability_details_en
      t.text :availability_details_jp
      t.boolean :availability_ai, null: false, default: false

      t.boolean :supports_over_125cc
      t.boolean :supports_large_motorcycles
      t.integer :max_length_cm
      t.integer :max_width_cm
      t.integer :max_height_cm
      t.integer :max_displacement_cc
      t.boolean :covered
      t.boolean :vehicle_restrictions_ai, null: false, default: false

      t.jsonb :notes_en, null: false, default: []
      t.jsonb :notes_jp, null: false, default: []
      t.boolean :notes_ai, null: false, default: false
      t.jsonb :source_evidence, null: false, default: {}

      t.timestamps
    end

    add_index :parking_spots,
              [ :source_site, :source_area_id, :source_detail_id ],
              unique: true,
              name: "index_parking_spots_on_source_identity"

    add_check_constraint :parking_spots,
                         "latitude BETWEEN -90 AND 90",
                         name: "parking_spots_latitude_in_range"
    add_check_constraint :parking_spots,
                         "longitude BETWEEN -180 AND 180",
                         name: "parking_spots_longitude_in_range"
    add_check_constraint :parking_spots,
                         "capacity IS NULL OR capacity >= 0",
                         name: "parking_spots_capacity_non_negative"
    add_check_constraint :parking_spots,
                         "parking_type IN ('temporary', 'monthly', 'mixed', 'unknown')",
                         name: "parking_spots_parking_type_allowed"
    add_check_constraint :parking_spots,
                         "listing_status IN ('active', 'unverified', 'removed')",
                         name: "parking_spots_listing_status_allowed"
    add_check_constraint :parking_spots,
                         "max_length_cm IS NULL OR max_length_cm > 0",
                         name: "parking_spots_max_length_cm_positive"
    add_check_constraint :parking_spots,
                         "max_width_cm IS NULL OR max_width_cm > 0",
                         name: "parking_spots_max_width_cm_positive"
    add_check_constraint :parking_spots,
                         "max_height_cm IS NULL OR max_height_cm > 0",
                         name: "parking_spots_max_height_cm_positive"
    add_check_constraint :parking_spots,
                         "max_displacement_cc IS NULL OR max_displacement_cc > 0",
                         name: "parking_spots_max_displacement_cc_positive"
  end
end
