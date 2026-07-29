import json

import jmpsa.jmpsa_enricher as jmpsa_enricher
from jmpsa import jmpsa_storage
from jmpsa.jmpsa_runner_offline import save_enriched_data_step


def test_enrich_run_records_uses_shared_output_directory(monkeypatch, tmp_path):
    run_folder = tmp_path / "run"
    parsed_folder = run_folder / "parsed"
    parsed_folder.mkdir(parents=True)

    basic_record = {
        "area_id": "area13",
        "detail_id": "p-123",
        "source_url": "/society/parking/area13/p-123.html",
        "enriched": False,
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
            "query_type": "weekly",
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
