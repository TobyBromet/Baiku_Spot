# Step 1 -> define required arguments
# Step 2 -> Pass through url to the jmpsa_ward_fetcher
# Step 3 -> Receive unstructured HTML
# Step 4 -> Pass the unstructured HTML to jmpsa_storage to save. 
from . import jmpsa_storage, jmpsa_ward_fetcher, jmpsa_ward_parser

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

def scrape(params):
    run_folder = jmpsa_storage.create_run_folder(params)
    jmpsa_storage.create_manifest(run_folder, params)

    ward_html = jmpsa_ward_fetcher.fetch_html(params)
    jmpsa_storage.save_ward_html(run_folder, ward_html)

    parsed_result = jmpsa_ward_parser.ward_parser(ward_html, params)
    jmpsa_storage.save_parsed_json(run_folder, parsed_result["data"])


if __name__ == "__main__":
    scrape(example_params)
