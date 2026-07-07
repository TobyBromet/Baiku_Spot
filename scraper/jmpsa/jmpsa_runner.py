# Step 1 -> define required arguments
# Step 2 -> Pass through url to the jmpsa_ward_fetcher
# Step 3 -> Receive unstructured HTML
# Step 4 -> Pass the unstructured HTML to jmpsa_storage to save. 
from pathlib import Path

import jmpsa_storage
import jmpsa_ward_fetcher
import jmpsa_ward_parser

example_params = {
  "ward": "suginami",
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

# Function 6 -> Save the dict
# jmpsa_storage.save_parsed_json(run_folder, data)

# Test Function 6 -> Save the dict
jmpsa_storage.save_parsed_json(run_folder, example_parsed_data)