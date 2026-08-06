"""Build a deterministic real-data verification sample for the Rails importer."""

import argparse
import json
from pathlib import Path

from jmpsa.jmpsa_transformer import transform_batch, transform_data


SAMPLE_SIZE = 10


def _normalised(record):
    return record["normalised_data"]


def _prices(record):
    return _normalised(record).get("prices", {})


def _all_rates(record):
    prices = _prices(record)
    return [
        rate
        for key in ("base_rates", "maximum_rates", "long_term_rates")
        for rate in prices.get(key, [])
    ]


def _notes(record):
    return _normalised(record).get("notes", {})


def _has_dimensions_or_displacement(record):
    restrictions = _normalised(record).get("vehicle_restrictions", {})
    dimensions = restrictions.get("dimensions", {})
    displacement = restrictions.get("max_displacement", {})
    return any(
        dimensions.get(key) is not None
        for key in ("max_length", "max_width", "max_height")
    ) or displacement.get("max_displacement_cc") is not None


CHARACTERISTICS = (
    (
        "normal_temporary_listing_with_multiple_base_rates",
        lambda record: (
            _normalised(record).get("parking_type", {}).get("value")
            == "temporary"
            and len(_prices(record).get("base_rates", [])) > 1
            and _notes(record).get("ai") is False
        ),
    ),
    (
        "no_normalised_rates",
        lambda record: not _all_rates(record),
    ),
    (
        "ai_notes",
        lambda record: _notes(record).get("ai") is True,
    ),
    (
        "ai_closure_info",
        lambda record: (
            _normalised(record).get("closed_days", {}).get("ai") is True
        ),
    ),
    (
        "ai_vehicle_restrictions",
        lambda record: (
            transform_data([record])[0]["vehicle_restrictions"]["ai"]
            is True
        ),
    ),
    (
        "dimensions_or_displacement",
        _has_dimensions_or_displacement,
    ),
    (
        "reservation_required",
        lambda record: _notes(record).get("reservation_required") is True,
    ),
    (
        "overnight_or_bounded_window",
        lambda record: any(
            rate.get("start_time") is not None
            or rate.get("end_time") is not None
            for rate in _all_rates(record)
        ),
    ),
    (
        "maximum_or_long_term_rate",
        lambda record: bool(
            _prices(record).get("maximum_rates")
            or _prices(record).get("long_term_rates")
        ),
    ),
    (
        "nullable_unknown_booleans",
        lambda record: any(
            value is None
            for value in (
                _notes(record).get("reservation_required"),
                _notes(record).get("supports_large"),
                _notes(record).get("has_covered_parking"),
                _normalised(record)
                .get("closed_days", {})
                .get("holidays"),
            )
        ),
    ),
)


def select_records(records):
    """Select distinct records by characteristic, then sorted fallback."""
    ordered = sorted(records, key=lambda record: record["detail_id"])
    selected = []
    primary_reasons = {}
    gaps = []

    for characteristic, predicate in CHARACTERISTICS:
        match = next(
            (
                record
                for record in ordered
                if record["detail_id"] not in primary_reasons
                and predicate(record)
            ),
            None,
        )
        if match is None:
            gaps.append(characteristic)
            continue

        selected.append(match)
        primary_reasons[match["detail_id"]] = characteristic

    for record in ordered:
        if len(selected) == SAMPLE_SIZE:
            break
        if record["detail_id"] in primary_reasons:
            continue
        selected.append(record)
        primary_reasons[record["detail_id"]] = "deterministic_sorted_fallback"

    if len(selected) != SAMPLE_SIZE:
        raise ValueError(f"Expected {SAMPLE_SIZE} records, found {len(selected)}")

    selections = []
    for record in selected:
        covered = [
            name for name, predicate in CHARACTERISTICS if predicate(record)
        ]
        selections.append(
            {
                "detail_id": record["detail_id"],
                "name": record["name"],
                "selection_reason": primary_reasons[record["detail_id"]],
                "covered_characteristics": covered,
            }
        )

    return selected, selections, gaps


def build_artifacts(source_run):
    source_run = Path(source_run)
    source_manifest = json.loads((source_run / "manifest.json").read_text())
    enriched = json.loads(
        (source_run / "enriched" / "enriched_records.json").read_text()
    )
    records, selections, gaps = select_records(enriched["complete"])
    batch_run_id = f'{source_manifest["run_id"]}_verification_sample'
    batch = transform_batch(
        records,
        run_id=batch_run_id,
        observed_at=source_manifest["created_at"],
        scope={
            "area_id": "area13",
            "section": "杉並区",
            "parking_type": "temporary",
        },
        search_complete=False,
    )
    manifest = {
        "schema_version": 1,
        "source_run_id": source_manifest["run_id"],
        "batch_run_id": batch_run_id,
        "source_observed_at": source_manifest["created_at"],
        "selection_strategy": (
            "First unused match per characteristic in detail_id order; "
            "then unused records in detail_id order."
        ),
        "sample_size": SAMPLE_SIZE,
        "selections": selections,
        "source_data_gaps": [
            {
                "characteristic": gap,
                "resolution": "deterministic_sorted_fallback",
            }
            for gap in gaps
        ],
    }
    return manifest, batch


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source_run", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()

    manifest, batch = build_artifacts(args.source_run)
    args.output_directory.mkdir(parents=True, exist_ok=True)
    outputs = {
        "suginami_verification_manifest.json": manifest,
        "suginami_verification_batch.json": batch,
    }
    for filename, contents in outputs.items():
        path = args.output_directory / filename
        path.write_text(
            json.dumps(contents, ensure_ascii=False, indent=2) + "\n"
        )
        print(path)


if __name__ == "__main__":
    main()
