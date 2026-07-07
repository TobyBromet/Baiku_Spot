# Step 1 -> define required arguments
# Step 2 -> Pass through url to the jmpsa_ward_fetcher
# Step 3 -> Receive unstructured HTML
# Step 4 -> Pass the unstructured HTML to jmpsa_storage to save. 

import jmpsa_storage
from pathlib import Path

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

# Function 1 -> Create run filepath using jmpsa_storage function. 
run_folder = jmpsa_storage.create_run_folder(example_params)

# Function 2 -> Create the manifes file based on the params. 
jmpsa_storage.create_manifest(run_folder, example_params)