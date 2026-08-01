from copy import deepcopy

from jmpsa.jmpsa_transformer import (
    normalised_example,
    transform_batch,
    transform_data,
)


def test_transform_batch_wraps_records_in_self_contained_import_metadata():
    batch = transform_batch(
        [normalised_example],
        run_id="2026-07-31_100000_tokyo_shibuya_temporary",
        observed_at="2026-07-31T10:00:00+09:00",
        scope={
            "area_id": "area13",
            "section": "渋谷区",
            "parking_type": "temporary",
        },
        search_complete=True,
    )

    assert batch["import"] == {
        "schema_version": 1,
        "source_site": "JMPSA",
        "run_id": "2026-07-31_100000_tokyo_shibuya_temporary",
        "observed_at": "2026-07-31T10:00:00+09:00",
        "scope": {
            "area_id": "area13",
            "section": "渋谷区",
            "parking_type": "temporary",
        },
        "search_complete": True,
    }
    assert len(batch["records"]) == 1
    assert batch["records"][0]["source"]["detail_id"] == "p-72467"


def test_transform_data_maps_normalised_record_to_rails_import_shape():
    original = deepcopy(normalised_example)

    result = transform_data([normalised_example])

    assert len(result) == 1
    assert normalised_example == original

    transformed = result[0]
    assert transformed["source"] == {
        "site": "JMPSA",
        "area_id": "area13",
        "detail_id": "p-72467",
        "listing_url": (
            "https://www.jmpsa.or.jp/society/parking/area13/p-72467.html"
        ),
        "provider_url": (
            "https://www.akippa.com/parking/"
            "e92afd66815ffeffcc9e4e8ccb8ba1fb"
            "?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa"
        ),
        "source_last_updated_on": "2026-07-08",
        "fetched_at": "2026-07-29T15:42:47+09:00",
        "parsed_at": "2026-07-29T15:42:47+09:00",
        "normalised_at": "2026-07-29T15:43:17+09:00",
    }
    assert transformed["parking_spot"] == {
        "name": "【予約制：akippa】千田邸_阿佐谷南3丁目駐車場",
        "address": "東京都杉並区阿佐谷南3丁目39-6",
        "latitude": 35.70318706813024,
        "longitude": 139.6333987787977,
        "parking_type": "temporary",
        "capacity": 1,
        "phone_number": None,
        "opening_hours": "24H",
        "reservation_required": True,
        "operator_name": "akippa株式会社",
    }
    assert transformed["availability"] == {
        "ai": False,
        "has_regular_closures": False,
        "details_en": None,
        "details_jp": None,
    }
    assert transformed["vehicle_restrictions"] == {
        "ai": True,
        "supports_over_125cc": True,
        "max_length_cm": None,
        "max_width_cm": None,
        "max_height_cm": None,
        "max_displacement_cc": None,
        "supports_large_motorcycles": None,
        "covered": None,
    }
    assert transformed["prices"] == [
        {
            "rate_type": "base",
            "price_yen": 62,
            "duration_minutes": 15,
            "day_type": "all",
            "start_time": None,
            "end_time": None,
        },
        {
            "rate_type": "maximum",
            "price_yen": 620,
            "period_type": "calendar_day",
            "duration_minutes": None,
            "day_type": "all",
            "start_time": None,
            "end_time": None,
        },
    ]
    assert transformed["notes"] == {
        "ai": True,
        "en": [
            "Reservations are required via the 'akippa' parking service website."
        ],
        "jp": [
            "ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。"
        ],
    }
    assert transformed["source_evidence"] == {
        "closed_days": "なし（詳細は備考のURLのリンク先をご確認ください）",
        "opening_hours": "00:00～23:59",
        "prices": "15分62円 当日最大620円",
        "vehicle_restrictions": (
            "排気量による制限はありません。詳細はリンク先をご確認ください。"
        ),
        "notes": (
            "▼ご利用の際は駐車場予約サービス「akippa」のサイトより"
            "ご予約ください。https://www.akippa.com/parking/"
            "e45f294a279381251a11e5a6ae5068ec"
            "?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa"
        ),
        "operator": "akippa株式会社",
    }


def test_transform_data_preserves_long_term_rates_and_invalid_coordinates():
    record = deepcopy(normalised_example)
    record["normalised_data"]["location"] = {
        "latitude": "",
        "longitude": "not-a-number",
    }
    record["normalised_data"]["prices"]["long_term_rates"] = [
        {
            "price_yen": 5000,
            "duration_days": 7,
            "day_type": "all",
            "period_label": None,
            "start_time": None,
            "end_time": None,
        }
    ]

    transformed = transform_data([record])[0]

    assert transformed["parking_spot"]["latitude"] is None
    assert transformed["parking_spot"]["longitude"] is None
    assert transformed["prices"][-1] == {
        "rate_type": "long_term",
        "price_yen": 5000,
        "duration_days": 7,
        "day_type": "all",
        "start_time": None,
        "end_time": None,
    }


def test_transform_data_defaults_missing_ai_flags_to_false():
    record = deepcopy(normalised_example)
    del record["normalised_data"]["closed_days"]["ai"]
    del record["normalised_data"]["notes"]["ai"]

    transformed = transform_data([record])[0]

    assert transformed["availability"]["ai"] is False
    assert transformed["vehicle_restrictions"]["ai"] is False
    assert transformed["notes"]["ai"] is False
