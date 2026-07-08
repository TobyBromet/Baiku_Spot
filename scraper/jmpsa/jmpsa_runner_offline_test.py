# Step 1 -> define required arguments
# Step 2 -> Pass through url to the jmpsa_ward_fetcher
# Step 3 -> Receive unstructured HTML
# Step 4 -> Pass the unstructured HTML to jmpsa_storage to save. 
from pathlib import Path

import jmpsa_storage
import jmpsa_ward_fetcher
import jmpsa_ward_parser

example_params = {
  "ward": "suginami_test",
  "query_type": "weekly",
  "prefecture": "tokyo",
  "prefectural_id": 13,
  "section": "杉並区"
}
shibuya_params = {
  "ward": "shibuya",
  "query_type": "monthly",
  "prefecture": "tokyo",
  "prefectural_id": 13,
  "section": "渋谷区"
}

example_ward_html = Path(
    "../output/jmpsa/runs/2026-07-07/185201_tokyo_suginami_weekly/raw_search_html/combined.html"
).read_text(encoding="utf-8")

# Function 1 -> Create run filepath using jmpsa_storage function. 
run_folder = jmpsa_storage.create_run_folder(example_params)

# Function 2 -> Create the manifes file based on the params. 
jmpsa_storage.create_manifest(run_folder, example_params)

# Function 3 -> Call jmpsa_ward_fetcher to gather raw html.
# ward_html = jmpsa_ward_fetcher.fetch_html(example_params)

# Function 4 -> Save the raw html text into the run folder. 
# ward_html_file_path = jmpsa_storage.save_ward_html(run_folder, ward_html)

# Function 5 -> Pass html to parser and get back basic listing Dict
# parsed_data = jmpsa_ward_parser.ward_parser(ward_html, example_params)

#Test function 5
example_parsed_data = jmpsa_ward_parser.ward_parser(example_ward_html, example_params)

# Test Function 6 -> Save the dict
jmpsa_storage.save_parsed_json(run_folder, example_parsed_data)

# Function 7 -> Check detail_cache for previously cached records
# Then return stale or unfetched records to runner.

# Function 8 -> Send returned records to detail_fetcher and receive raw html

# Function 9 -> Save/update raw html results in detail_cache/area13/p-62229.json

# Function 10 -> Parse the raw html with detail_parser

# Function 11 -> Save/update parsed record pages under parsed_details/details.jsonl


# Next steps 
# -> Define additional manifest.json final data, and create example. 
# -> Build json.save function into jmpsa_storage, that scans a dict, and updates the run json.
# -> Update the runner logic to include dict object handling. 
# -> Add the json return logic to the fetcher and parser files. 

example_manifest = {
  "run_id": "2026-07-07_192640_tokyo_suginami_test_weekly",
  "source": "jmpsa",
  "created_at": "2026-07-07_192640",
  "status": "started",
  "params": {
    "ward": "suginami_test",
    "query_type": "weekly",
    "prefecture": "tokyo",
    "prefectural_id": 13,
    "section": "杉並区"
  },
  "files": {
    "raw_search_html": "raw_search_html/combined.html",
    "basic_records": "parsed/basic_records.json",
    "enriched_records": "enriched/enriched_records.json",
    "transformed_records": "transformed/rails_import.json"
  },
  
  "detail_cache": {
      "ttl_days": 30,
      "existing_fresh": 99,
      "existing_stale": 13,
      "missing": 174,
      "fetched": 187,
      "fetches_from_stale": 13,
      "fetches_from_missing": 174,
      "reused_fresh": 99,
      "saved": 187
  },
  
  "detail_cache_files": [
        {
            "source_id": "p-62229",
            "source_url": "https://www.jmpsa.or.jp/society/parking/area13/p-62229.html",
            "cache_status": "missing",
            "fetched": True,
            "file_path": "detail_cache/p-62229.json"
        },
  ]
  
  "counts": {
    "search_pages_fetched": 26,

    "basic_records_found": 273,
    "basic_records_parsed": 273,
    "basic_records_saved": 273,

    "details_available_for_enrichment": 273,
    "details_parsed": 273,
    "details_failed": 0,

    "records_enriched": 273,
    "records_transformed": 273,
    "records_saved": 273
    
  },
  "errors": []
}