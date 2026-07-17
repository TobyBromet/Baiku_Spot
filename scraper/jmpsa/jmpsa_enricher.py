# 1) using the run basic_records,json array, 
# run a loop that checks if a file_id match exists in parsed_details folder
# 2) If there is a match, then combine the two jsons into a new enriched_records.json
# 3) Then we pass (only the enriched?) entries to the transformer

from pathlib import Path
import json

def combine_record(record, detail_path):

    with open(detail_path, "r", encoding="utf-8") as file:
        parsed_details = json.load(file)
        
    record["detail_data"] = parsed_details["detail_data"]
    record["enriched"] = True
    return record

def enrich_run_records(run_folder):
    print(run_folder)

    basic_records_file = Path(f"{run_folder}/parsed/basic_records.json")

    with open(basic_records_file, "r", encoding="utf-8") as file:
        basic_records_array = json.load(file)

    combined_counter = 0
    uncombined_counter = 0

    records_array = []

    for record in basic_records_array:
        parsed_detail_path = Path(f"../output/jmpsa/parsed_details/{record["area_id"]}/{record["detail_id"]}.json")
        if parsed_detail_path.is_file():
            combined_counter += 1
            combined_record = combine_record(record, parsed_detail_path)
            records_array.append(combined_record)
            if combined_counter < 3:
                print(combined_record)
        else:
            uncombined_counter += 1
            records_array.append(record)

    manifest_update = {
        "counts": { 
            "enriched": combined_counter,
            "not_enriched": uncombined_counter,
        }
    }
    
    print(f"Detail files found: {combined_counter} \n Detail files missing: {uncombined_counter}")

    return {"data": records_array, "manifest_update": manifest_update}
