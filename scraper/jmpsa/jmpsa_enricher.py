# 1) using the run basic_records,json array, 
# run a loop that checks if a file_id match exists in parsed_details folder
# 2) If there is a match, then combine the two jsons into a new enriched_records.json
# 3) Then we pass (only the enriched?) entries to the transformer

from pathlib import Path
import json

from .jmpsa_storage import JMPSA_OUTPUT_DIRECTORY

def combine_record(record, normalised_detail_path):
    with open(normalised_detail_path, "r", encoding="utf-8") as file:
        normalised_record = json.load(file)

    basic_data = record.get("basic_data", {})

    return {
        **record,
        "name": basic_data.get("name", normalised_record.get("name")),
        "fetched_at": normalised_record.get("fetched_at"),
        "parsed_at": normalised_record.get("parsed_at"),
        "normalised_at": normalised_record.get("normalised_at"),
        "normalised_data": normalised_record["normalised_data"],
        "enriched": True,
    }

def enrich_run_records(run_folder):
    print(run_folder)

    basic_records_file = Path(f"{run_folder}/parsed/basic_records.json")

    with open(basic_records_file, "r", encoding="utf-8") as file:
        basic_records_array = json.load(file)

    combined_counter = 0
    uncombined_counter = 0

    complete_records_array = []
    incomplete_records_array = []

    for record in basic_records_array:
        normalised_detail_path = (
            JMPSA_OUTPUT_DIRECTORY
            / "normalised_details"
            / record["area_id"]
            / f"{record['detail_id']}.json"
        )
        if normalised_detail_path.is_file():
            combined_record = combine_record(record, normalised_detail_path)
            combined_counter += 1
            complete_records_array.append(combined_record)
            if combined_counter < 3:
                print(combined_record)
        else:
            uncombined_counter += 1
            incomplete_records_array.append(record)

    manifest_update = {
        "counts": { 
            "enriched": combined_counter,
            "not_enriched": uncombined_counter,
        }
    }
    
    print(f"Detail files found: {combined_counter} \n Detail files missing: {uncombined_counter}")

    return {"data": {"complete": complete_records_array, "incomplete": incomplete_records_array}, "manifest_update": manifest_update}
