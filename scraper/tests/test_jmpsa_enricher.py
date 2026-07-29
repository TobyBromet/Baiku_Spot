import json

import jmpsa.jmpsa_enricher as jmpsa_enricher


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

    assert result["data"] == [{
        **basic_record,
        "enriched": True,
        "normalised_data": {
            "address": "東京都杉並区",
        },
    }]
    assert result["manifest_update"]["counts"] == {
        "enriched": 1,
        "not_enriched": 0,
    }
