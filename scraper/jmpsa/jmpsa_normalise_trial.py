"""Run the JMPSA normaliser against locally parsed detail records."""

import argparse
import json
from datetime import datetime
from pathlib import Path

from .jmpsa_normaliser import normalise_jmpsa_data


SCRAPER_DIR = Path(__file__).resolve().parents[1]
DEFAULT_INPUT_DIRECTORY = SCRAPER_DIR / "output" / "jmpsa" / "parsed_details" / "area13"
DEFAULT_OUTPUT_DIRECTORY = SCRAPER_DIR / "output" / "jmpsa" / "trials"


def write_trial_output(output_file: Path, input_directory: Path, results: list[dict]):
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(
        json.dumps(
            {
                "input_directory": str(input_directory),
                "record_count": len(results),
                "records": results,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def normalise_directory(
    input_directory: Path,
    output_file: Path,
    existing_results: list[dict] | None = None,
) -> list[dict]:
    results = existing_results or []
    completed_files = {result["source_file"] for result in results}

    for detail_path in sorted(input_directory.glob("*.json")):
        if detail_path.name in completed_files:
            continue

        record = json.loads(detail_path.read_text(encoding="utf-8"))
        result = {
            "source_file": detail_path.name,
            "area_id": record["area_id"],
            "detail_id": record["detail_id"],
            "name": record["name"],
        }
        try:
            result["normalised_data"] = normalise_jmpsa_data(record["detail_data"])
        except Exception as error:
            result["error"] = f"{type(error).__name__}: {error}"
            print(f"Failed to normalise {detail_path.name}: {result['error']}")

        results.append(result)
        write_trial_output(output_file, input_directory, results)

    return results


def main():
    parser = argparse.ArgumentParser(
        description="Normalise parsed JMPSA detail records without changing source files."
    )
    parser.add_argument(
        "--input-directory",
        type=Path,
        default=DEFAULT_INPUT_DIRECTORY,
        help=f"Directory containing parsed detail JSON files (default: {DEFAULT_INPUT_DIRECTORY})",
    )
    parser.add_argument(
        "--output-file",
        type=Path,
        help="Where to write the trial JSON report.",
    )
    args = parser.parse_args()

    if not args.input_directory.is_dir():
        parser.error(f"Input directory does not exist: {args.input_directory}")

    output_file = args.output_file
    if output_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = DEFAULT_OUTPUT_DIRECTORY / f"area13_normalised_trial_{timestamp}.json"

    existing_results = []
    if output_file.is_file():
        existing_results = json.loads(output_file.read_text(encoding="utf-8"))["records"]
        print(f"Resuming trial with {len(existing_results)} completed records.")

    results = normalise_directory(args.input_directory, output_file, existing_results)
    print(f"Normalised {len(results)} records.")
    print(f"Trial output: {output_file}")


if __name__ == "__main__":
    main()
