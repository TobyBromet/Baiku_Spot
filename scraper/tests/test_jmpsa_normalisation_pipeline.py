import json

import jmpsa.jmpsa_normaliser as jmpsa_normaliser
import jmpsa.jmpsa_storage as jmpsa_storage


def parsed_detail_record():
    return {
        "name": "Example parking",
        "area_id": "area13",
        "detail_id": "p-123",
        "source_url": "/society/parking/area13/p-123.html",
        "fetched_at": "2026-07-29T10:00:00+09:00",
        "parsed_at": "2026-07-29T10:00:01+09:00",
        "detail_data": {
            "address": "東京都杉並区",
            "capacity_text": "2台",
        },
    }


def test_normalise_parsed_details_preserves_identity_and_normalises_detail_data(
    monkeypatch,
):
    record = parsed_detail_record()
    calls = []

    def fake_normaliser(detail_data):
        calls.append(detail_data)
        return {"capacity": {"raw_text": "2台", "value": 2}}

    monkeypatch.setattr(
        jmpsa_normaliser,
        "normalise_jmpsa_data",
        fake_normaliser,
    )
    monkeypatch.setattr(
        jmpsa_normaliser,
        "timestamp",
        lambda: "2026-07-29T10:00:02+09:00",
    )

    result = jmpsa_normaliser.normalise_parsed_details([record])

    assert calls == [record["detail_data"]]
    assert result["manifest_update"]["counts"]["details_normalised"] == 1
    assert result["data"] == [{
        "name": "Example parking",
        "area_id": "area13",
        "detail_id": "p-123",
        "source_url": "/society/parking/area13/p-123.html",
        "fetched_at": "2026-07-29T10:00:00+09:00",
        "parsed_at": "2026-07-29T10:00:01+09:00",
        "normalised_at": "2026-07-29T10:00:02+09:00",
        "normalised_data": {
            "capacity": {
                "raw_text": "2台",
                "value": 2,
            },
        },
    }]


def test_normalise_parsed_details_accepts_empty_input():
    result = jmpsa_normaliser.normalise_parsed_details([])

    assert result["data"] == []
    assert result["manifest_update"]["counts"]["details_normalised"] == 0


def test_save_normalised_details_writes_one_file_per_record(
    monkeypatch,
    tmp_path,
):
    monkeypatch.setattr(jmpsa_storage, "JMPSA_OUTPUT_DIRECTORY", tmp_path)
    record = {
        "name": "Example parking",
        "area_id": "area13",
        "detail_id": "p-123",
        "source_url": "/society/parking/area13/p-123.html",
        "normalised_data": {"capacity": {"raw_text": "2台", "value": 2}},
    }

    result = jmpsa_storage.save_normalised_details(13, [record])
    output_path = tmp_path / "normalised_details" / "area13" / "p-123.json"

    assert json.loads(output_path.read_text(encoding="utf-8")) == record
    assert result["manifest_update"]["counts"] == {
        "normalised_details_saved": 1,
    }
    assert result["manifest_update"]["normalised_detail_files"] == [{
        "area_id": "area13",
        "detail_id": "p-123",
        "path": str(output_path),
        "source_url": "/society/parking/area13/p-123.html",
    }]


def test_save_normalised_details_accepts_empty_input(monkeypatch, tmp_path):
    monkeypatch.setattr(jmpsa_storage, "JMPSA_OUTPUT_DIRECTORY", tmp_path)

    result = jmpsa_storage.save_normalised_details(13, [])

    assert result["manifest_update"]["counts"] == {
        "normalised_details_saved": 0,
    }
    assert result["manifest_update"]["normalised_detail_files"] == []
