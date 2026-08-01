# This file is auto-generated from the current state of the database. Instead
# of editing this file, please use the migrations feature of Active Record to
# incrementally modify your database, and then regenerate this schema definition.
#
# This file is the source Rails uses to define your schema when running `bin/rails
# db:schema:load`. When creating a new database, `bin/rails db:schema:load` tends to
# be faster and is potentially less error prone than running all of your
# migrations from scratch. Old migrations may fail to apply correctly if those
# migrations use external dependencies or application code.
#
# It's strongly recommended that you check this file into your version control system.

ActiveRecord::Schema[8.1].define(version: 2026_08_01_000000) do
  # These are extensions that must be enabled in order to support this database
  enable_extension "pg_catalog.plpgsql"

  create_table "parking_rates", force: :cascade do |t|
    t.datetime "created_at", null: false
    t.string "day_type", null: false
    t.integer "duration_days"
    t.integer "duration_minutes"
    t.integer "duration_months"
    t.string "end_time"
    t.bigint "parking_spot_id", null: false
    t.string "period_type"
    t.integer "price_yen", null: false
    t.string "rate_type", null: false
    t.string "start_time"
    t.datetime "updated_at", null: false
    t.index ["parking_spot_id"], name: "index_parking_rates_on_parking_spot_id"
  end

  create_table "parking_spots", force: :cascade do |t|
    t.string "address", null: false
    t.boolean "availability_ai", default: false, null: false
    t.text "availability_details_en"
    t.text "availability_details_jp"
    t.integer "capacity"
    t.boolean "covered"
    t.datetime "created_at", null: false
    t.datetime "fetched_at"
    t.boolean "has_regular_closures"
    t.datetime "last_seen_at"
    t.decimal "latitude", precision: 10, scale: 7, null: false
    t.string "listing_status", default: "active", null: false
    t.string "listing_url", null: false
    t.decimal "longitude", precision: 10, scale: 7, null: false
    t.integer "max_displacement_cc"
    t.integer "max_height_cm"
    t.integer "max_length_cm"
    t.integer "max_width_cm"
    t.datetime "missing_since_at"
    t.string "name", null: false
    t.datetime "normalised_at"
    t.boolean "notes_ai", default: false, null: false
    t.jsonb "notes_en", default: [], null: false
    t.jsonb "notes_jp", default: [], null: false
    t.string "opening_hours"
    t.string "operator_name"
    t.string "parking_type", null: false
    t.datetime "parsed_at"
    t.string "phone_number"
    t.string "provider_url"
    t.boolean "reservation_required"
    t.string "source_area_id", null: false
    t.string "source_detail_id", null: false
    t.jsonb "source_evidence", default: {}, null: false
    t.date "source_last_updated_on"
    t.string "source_site", null: false
    t.boolean "supports_large_motorcycles"
    t.boolean "supports_over_125cc"
    t.datetime "updated_at", null: false
    t.boolean "vehicle_restrictions_ai", default: false, null: false
    t.index ["source_site", "source_area_id", "source_detail_id"], name: "index_parking_spots_on_source_identity", unique: true
  end

  add_foreign_key "parking_rates", "parking_spots"
end
