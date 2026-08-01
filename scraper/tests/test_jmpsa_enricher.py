import json

import jmpsa.jmpsa_enricher as jmpsa_enricher
from jmpsa import jmpsa_storage
from jmpsa.jmpsa_runner import (
    save_enriched_data_step,
    transform_and_save_data_step,
)


def test_enrich_run_records_uses_shared_output_directory(monkeypatch, tmp_path):
    run_folder = tmp_path / "run"
    parsed_folder = run_folder / "parsed"
    parsed_folder.mkdir(parents=True)

    basic_record = {
        "area_id": "area13",
        "detail_id": "p-123",
        "source_url": "/society/parking/area13/p-123.html",
        "enriched": False,
        "basic_data": {
            "name": "Current run name",
        },
    }
    (parsed_folder / "basic_records.json").write_text(
        json.dumps([basic_record]),
        encoding="utf-8",
    )

    output_directory = tmp_path / "jmpsa-output"
    normalised_folder = output_directory / "normalised_details" / "area13"
    normalised_folder.mkdir(parents=True)
    (normalised_folder / "p-123.json").write_text(
        json.dumps({
            "name": "Cached name",
            "fetched_at": "2026-07-28T10:00:00+09:00",
            "parsed_at": "2026-07-28T10:00:01+09:00",
            "normalised_at": "2026-07-28T10:00:02+09:00",
            "normalised_data": {
                "address": "東京都杉並区",
            },
        }),
        encoding="utf-8",
    )

    monkeypatch.setattr(
        jmpsa_enricher,
        "JMPSA_OUTPUT_DIRECTORY",
        output_directory,
    )

    result = jmpsa_enricher.enrich_run_records(run_folder)

    assert result["data"] == {
        "complete": [{
            **basic_record,
            "name": "Current run name",
            "fetched_at": "2026-07-28T10:00:00+09:00",
            "parsed_at": "2026-07-28T10:00:01+09:00",
            "normalised_at": "2026-07-28T10:00:02+09:00",
            "enriched": True,
            "normalised_data": {
                "address": "東京都杉並区",
            },
        }],
        "incomplete": [],
    }
    assert result["manifest_update"]["counts"] == {
        "enriched": 1,
        "not_enriched": 0,
    }


def test_save_enriched_data_step_writes_output_and_updates_manifest(tmp_path):
    run_folder = tmp_path / "run"
    run_folder.mkdir()
    jmpsa_storage.create_manifest(
        run_folder,
        {
            "ward": "suginami",
            "query_type": "temporary",
            "prefecture": "tokyo",
            "prefectural_id": 13,
            "section": "杉並区",
        },
    )
    enriched_result = {
        "data": {
            "complete": [{"detail_id": "p-123", "enriched": True}],
            "incomplete": [{"detail_id": "p-456", "enriched": False}],
        },
        "manifest_update": {
            "counts": {
                "enriched": 1,
                "not_enriched": 1,
            },
        },
    }

    save_enriched_data_step(run_folder, enriched_result)

    output_path = run_folder / "enriched" / "enriched_records.json"
    assert json.loads(output_path.read_text(encoding="utf-8")) == {
        "complete": [{"detail_id": "p-123", "enriched": True}],
        "incomplete": [{"detail_id": "p-456", "enriched": False}],
    }

    manifest = json.loads(
        (run_folder / "manifest.json").read_text(encoding="utf-8")
    )
    assert manifest["counts"]["enriched"] == 1
    assert manifest["counts"]["not_enriched"] == 1
    assert manifest["files"]["enriched_records"] == str(output_path)


def test_transform_and_save_data_step_uses_only_complete_run_records(
    monkeypatch,
    tmp_path,
):
    run_folder = tmp_path / "run"
    run_folder.mkdir()
    jmpsa_storage.create_manifest(
        run_folder,
        {
            "ward": "suginami",
            "query_type": "temporary",
            "prefecture": "tokyo",
            "prefectural_id": 13,
            "section": "杉並区",
        },
    )
    complete_record = {"detail_id": "p-123"}
    incomplete_record = {"detail_id": "p-456"}
    transform_calls = []

    def fake_transform(records, **metadata):
        transform_calls.append((records, metadata))
        return {
            "import": metadata,
            "records": [{
                "source": {"detail_id": records[0]["detail_id"]},
            }],
        }

    monkeypatch.setattr(
        "jmpsa.jmpsa_runner.transform_batch",
        fake_transform,
    )

    result = transform_and_save_data_step(
        run_folder,
        {
            "data": {
                "complete": [complete_record],
                "incomplete": [incomplete_record],
            },
        },
        search_complete=True,
    )

    manifest = json.loads(
        (run_folder / "manifest.json").read_text(encoding="utf-8")
    )
    assert transform_calls == [(
        [complete_record],
        {
            "run_id": manifest["run_id"],
            "observed_at": manifest["created_at"],
            "scope": {
                "area_id": "area13",
                "section": "杉並区",
                "parking_type": "temporary",
            },
            "search_complete": True,
        },
    )]
    assert result["data"]["records"] == [
        {"source": {"detail_id": "p-123"}}
    ]

    output_path = run_folder / "transformed" / "rails_import.json"
    saved_batch = json.loads(output_path.read_text(encoding="utf-8"))
    assert saved_batch == result["data"]

    updated_manifest = json.loads(
        (run_folder / "manifest.json").read_text(encoding="utf-8")
    )
    assert updated_manifest["counts"]["records_transformed"] == 1
    assert updated_manifest["files"]["transformed_records"] == str(
        output_path
    )
