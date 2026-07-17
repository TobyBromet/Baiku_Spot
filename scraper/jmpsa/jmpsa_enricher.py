# 1) using the run basic_records,json array, 
# run a loop that checks if a file_id match exists in parsed_details folder
# 2) If there is a match, then combine the two jsons into a new enriched_records.json
# 3) Then we pass (only the enriched?) entries to the transformer

from pathlib import Path
import json

def combine_record(record, detail_path):

    with open(detail_path, "r", encoding="utf-8") as file:
        parsed_details = json.load(file)



def enrich_run_records(run_folder):
    print(run_folder)

    basic_records_file = Path(f"{run_folder}/parsed/basic_records.json")

    with open(basic_records_file, "r", encoding="utf-8") as file:
        basic_records_array = json.load(file)

    parsed_details_found = 0
    parsed_details_missing = 0

    for record in basic_records_array:
        parsed_detail_path = Path(f"../output/jmpsa/parsed_details/{record["area_id"]}/{record["detail_id"]}.json")
        if parsed_detail_path.is_file():
            parsed_details_found += 1
            combine_record(record, parsed_detail_path)

            record["enriched"] = True
        else:
            parsed_details_missing += 1
    
    print(f"Detail files found: {parsed_details_found} \n Detail files missing: {parsed_details_missing}")
