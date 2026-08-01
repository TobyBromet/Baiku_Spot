from urllib.parse import urljoin


JMPSA_BASE_URL = "https://www.jmpsa.or.jp"


def _to_float(value):
    """Convert scraper coordinate strings to JSON numbers."""
    if value in (None, ""):
        return None

    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _transform_prices(prices):
    """Flatten each normalised price category into one Rails-facing array."""
    transformed_prices = []

    for source_key, rate_type in (
        ("base_rates", "base"),
        ("maximum_rates", "maximum"),
        ("long_term_rates", "long_term"),
    ):
        for rate in prices.get(source_key, []):
            transformed_prices.append({
                "rate_type": rate_type,
                **{
                    key: value
                    for key, value in rate.items()
                    if key != "period_label"
                },
            })

    return transformed_prices


def transform_data(normalised_spot_array):
    """Convert normalised JMPSA records into the Rails import structure."""
    transformed_spots = []

    for spot in normalised_spot_array:
        normalised_data = spot["normalised_data"]
        source = normalised_data.get("source", {})
        location = normalised_data.get("location", {})
        parking_type = normalised_data.get("parking_type", {})
        capacity = normalised_data.get("capacity", {})
        closed_days = normalised_data.get("closed_days", {})
        opening_hours = normalised_data.get("opening_hours", {})
        prices = normalised_data.get("prices", {})
        restrictions = normalised_data.get("vehicle_restrictions", {})
        dimensions = restrictions.get("dimensions", {})
        max_displacement = restrictions.get("max_displacement", {})
        notes = normalised_data.get("notes", {})
        operator = normalised_data.get("operator", {})
        source_last_updated = source.get("last_updated", {})

        transformed_spots.append({
            "source": {
                "site": "JMPSA",
                "area_id": spot.get("area_id"),
                "detail_id": spot.get("detail_id"),
                "listing_url": urljoin(
                    JMPSA_BASE_URL,
                    spot.get("source_url") or "",
                ),
                "provider_url": source.get("provider_url"),
                "source_last_updated_on": source_last_updated.get("value"),
                "fetched_at": spot.get("fetched_at"),
                "parsed_at": spot.get("parsed_at"),
                "normalised_at": spot.get("normalised_at"),
            },
            "parking_spot": {
                "name": spot.get("name"),
                "address": normalised_data.get("address"),
                "latitude": _to_float(location.get("latitude")),
                "longitude": _to_float(location.get("longitude")),
                "parking_type": parking_type.get("value"),
                "capacity": capacity.get("value"),
                "phone_number": normalised_data.get("phone_number"),
                "opening_hours": opening_hours.get("hours"),
                "reservation_required": notes.get("reservation_required"),
                "operator_name": operator.get("name"),
            },
            "availability": {
                "ai": closed_days.get("ai", False),
                "has_regular_closures": closed_days.get("holidays"),
                "details_en": closed_days.get("en"),
                "details_jp": closed_days.get("jp"),
            },
            "vehicle_restrictions": {
                "ai": notes.get("ai", False),
                "supports_over_125cc": True,
                "max_length_cm": dimensions.get("max_length"),
                "max_width_cm": dimensions.get("max_width"),
                "max_height_cm": dimensions.get("max_height"),
                "max_displacement_cc": max_displacement.get(
                    "max_displacement_cc"
                ),
                "supports_large_motorcycles": notes.get("supports_large"),
                "covered": notes.get("has_covered_parking"),
            },
            "prices": _transform_prices(prices),
            "notes": {
                "ai": notes.get("ai", False),
                "en": notes.get("notes_en", []),
                "jp": notes.get("notes_jp", []),
            },
            "source_evidence": {
                "closed_days": closed_days.get("raw_text"),
                "opening_hours": opening_hours.get("raw_text"),
                "prices": prices.get("raw_price_text"),
                "vehicle_restrictions": restrictions.get("raw_text"),
                "notes": notes.get("raw_text"),
                "operator": operator.get("raw_text"),
            },
        })

    return transformed_spots


def transform_batch(
    normalised_spot_array,
    *,
    run_id,
    observed_at,
    scope,
    search_complete,
):
    """Wrap transformed records in the self-contained Rails import contract."""
    return {
        "import": {
            "schema_version": 1,
            "source_site": "JMPSA",
            "run_id": run_id,
            "observed_at": observed_at,
            "scope": {
                "area_id": scope["area_id"],
                "section": scope["section"],
                "parking_type": scope["parking_type"],
            },
            "search_complete": search_complete,
        },
        "records": transform_data(normalised_spot_array),
    }



normalised_example = {
  "name": "【予約制：akippa】千田邸_阿佐谷南3丁目駐車場",
  "area_id": "area13",
  "detail_id": "p-72467",
  "source_url": "/society/parking/area13/p-72467.html",
  "fetched_at": "2026-07-29T15:42:47+09:00",
  "parsed_at": "2026-07-29T15:42:47+09:00",
  "normalised_at": "2026-07-29T15:43:17+09:00",
  "normalised_data": {
    "address": "東京都杉並区阿佐谷南3丁目39-6",
    "parking_type": {
      "raw_text": "時間貸",
      "value": "temporary"
    },
    "capacity": {
      "raw_text": "1台",
      "value": 1
    },
    "phone_number": None,
    "closed_days": {
      "raw_text": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "check_url": True,
      "holidays": False,
      "ai": False,
      "en": None,
      "jp": None
    },
    "opening_hours": {
      "raw_text": "00:00～23:59",
      "hours": "24H",
      "ai": False,
      "en": None,
      "jp": None
    },
    "prices": {
      "base_rates": [
        {
          "price_yen": 62,
          "duration_minutes": 15,
          "day_type": "all",
          "period_label": None,
          "start_time": None,
          "end_time": None
        }
      ],
      "maximum_rates": [
        {
          "price_yen": 620,
          "period_type": "calendar_day",
          "duration_minutes": None,
          "day_type": "all",
          "period_label": None,
          "start_time": None,
          "end_time": None
        }
      ],
      "long_term_rates": [],
      "raw_price_text": "15分62円 当日最大620円"
    },
    "vehicle_restrictions": {
      "raw_text": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "dimensions": {
        "max_length": None,
        "max_width": None,
        "max_height": None
      },
      "max_displacement": {
        "max_displacement_cc": None
      }
    },
    "notes": {
      "raw_text": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/e45f294a279381251a11e5a6ae5068ec?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "ai": True,
      "reservation_required": True,
      "has_covered_parking": None,
      "has_engine_restrictions": None,
      "supports_large": None,
      "dimensions_length_cm": None,
      "dimensions_width_cm": None,
      "notes_en": [
        "Reservations are required via the 'akippa' parking service website."
      ],
      "notes_jp": [
        "ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。"
      ]
    },
    "operator": {
      "raw_text": "akippa株式会社",
      "name": "akippa株式会社"
    },
    "location": {
      "latitude": "35.70318706813024",
      "longitude": "139.6333987787977"
    },
    "source": {
      "provider_url": "https://www.akippa.com/parking/e92afd66815ffeffcc9e4e8ccb8ba1fb?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "last_updated": {
        "raw_text": "2026年7月8日",
        "value": "2026-07-08"
      }
    },
    "errors": {
      "source_last_updated": {
        "type": "NameError",
        "message": "name 'date' is not defined"
      }
    }
  }
}
