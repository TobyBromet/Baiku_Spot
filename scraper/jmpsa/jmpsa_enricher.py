# 1) using the run basic_records,json array, 
# run a loop that checks if a file_id match exists in parsed_details folder
# 2) If there is a match, then combine the two jsons into a new enriched_records.json
# 3) Then we pass (only the enriched?) entries to the transformer

from pathlib import Path
import json

def enrich_run_records(run_folder):
    print(run_folder)

    basic_records_file = Path(f"{run_folder}/parsed/basic_records.json")

    with open(basic_records_file, "r", encoding="utf-8") as file:
        basic_records_array = json.load(file)
        print(basic_records_array)