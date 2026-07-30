# Step 1 -> define required arguments
# Step 2 -> Pass through url to the jmpsa_ward_fetcher
# Step 3 -> Receive unstructured HTML
# Step 4 -> Pass the unstructured HTML to jmpsa_storage to save. 
from pathlib import Path

from . import jmpsa_storage, jmpsa_util, jmpsa_ward_fetcher, jmpsa_ward_parser
from .jmpsa_detail_fetcher import fetch_details
from .jmpsa_detail_parser import parse_details
from .jmpsa_enricher import enrich_run_records
from .jmpsa_normaliser import normalise_parsed_details
from .jmpsa_transformer import transform_data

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

EXAMPLE_WARD_HTML_PATH = (
    Path(__file__).resolve().parents[1]
    / "output/jmpsa/runs/2026-07-07/185201_tokyo_suginami_weekly/raw_search_html/combined.html"
)

def save_raw_html_step(run_folder, html):
  save_result = jmpsa_storage.save_ward_html(run_folder, html)
  print(f"{save_result["manifest_update"]}")
  print("")
  jmpsa_storage.update_manifest(run_folder, save_result["manifest_update"])

def save_basic_parsed_step(run_folder, basic_parsed_result):
  # This basically saves the total number of spots parsed.
  print("Saving parsed count to manifest")
  jmpsa_storage.update_manifest(run_folder, basic_parsed_result["manifest_update"])

  # This actually saves the parsed spots to /parsed/basic_records.json
  print("Saving basic_records to file path")
  parse_save_result = jmpsa_storage.save_parsed_json(run_folder, basic_parsed_result["data"])

  # This saves the save result to the manifest json - updating the filepath
  print(f"{parse_save_result["manifest_update"]}")
  print("Saving basic_records file path count to manifest")
  jmpsa_storage.update_manifest(run_folder, parse_save_result["manifest_update"])

def save_raw_details_step(run_folder, prefectural_id, fetch_details_result):
  print("Saving fetch results to manifest")
  jmpsa_storage.update_manifest(run_folder, fetch_details_result["manifest_update"])

  print("Saving detail records to detail_cache")
  fetched_details_save_result = jmpsa_storage.save_details_html(prefectural_id, fetch_details_result["data"])

  print("Saving details_cache file paths to manifest")
  jmpsa_storage.update_manifest(run_folder, fetched_details_save_result["manifest_update"])

def save_parsed_details_step(run_folder, prefectural_id, parsed_details_result):
  print("Saving parsed details step to manifest")
  jmpsa_storage.update_manifest(run_folder, parsed_details_result["manifest_update"])

  print("Saving parsed detail records to parsed_details")
  parsed_details_saved_result = jmpsa_storage.save_details_parsed_json(prefectural_id, parsed_details_result["data"])
  print("Saving parsed_details file paths to manifest")
  jmpsa_storage.update_manifest(run_folder, parsed_details_saved_result["manifest_update"])

def normalise_and_save_details_step(run_folder, prefectural_id, parsed_details_result):
  """Normalise only the detail pages freshly parsed during this run."""

  print("Normalising freshly parsed detail records")
  normalised_result = normalise_parsed_details(parsed_details_result["data"])
  jmpsa_storage.update_manifest(run_folder, normalised_result["manifest_update"])

  print("Saving normalised detail records")
  save_result = jmpsa_storage.save_normalised_details(
    prefectural_id,
    normalised_result["data"],
  )
  jmpsa_storage.update_manifest(run_folder, save_result["manifest_update"])

  return normalised_result

def save_check_detail_step(run_folder, check_result):
  jmpsa_storage.update_manifest(run_folder, check_result["manifest_update"])

def save_enriched_data_step(run_folder, enriched_data_result):
  """Save the enricher output and record its counts and path in the manifest."""

  print("Saving enriched data result to manifest")
  jmpsa_storage.update_manifest(run_folder, enriched_data_result["manifest_update"])

  print("Saving enriched parking spot records to run folder")
  save_result = jmpsa_storage.save_enriched(run_folder, enriched_data_result["data"])

  print("Saving enriched parking file location to manifest")
  jmpsa_storage.update_manifest(run_folder, save_result["manifest_update"])

  return save_result

def transform_and_save_data_step(run_folder, enriched_data_result):
  """Transform only complete records detected in the current run."""

  complete_records = enriched_data_result["data"]["complete"]
  transformed_records = transform_data(complete_records)

  print("Saving Rails import records")
  save_result = jmpsa_storage.save_transformed(
    run_folder,
    transformed_records,
  )
  jmpsa_storage.update_manifest(run_folder, save_result["manifest_update"])

  return {
    "data": transformed_records,
    **save_result,
  }

def scrape(example_params):
  example_ward_html = EXAMPLE_WARD_HTML_PATH.read_text(encoding="utf-8")

  # Function 1 -> Create run filepath using jmpsa_storage function. 
  run_folder = jmpsa_storage.create_run_folder(example_params)

  # Function 2 -> Create the manifest file based on the params. 
  jmpsa_storage.create_manifest(run_folder, example_params)

  # Function 3 -> Call jmpsa_ward_fetcher to gather raw html.
  # ward_html = jmpsa_ward_fetcher.fetch_html(example_params)

  # Function 4 -> Save the raw html text into the run folder. 
  # ward_html_file_path = jmpsa_storage.save_ward_html(run_folder, ward_html)

  # Test Function 4 -> Save the raw html text into the run folder. 
  save_raw_html_step(run_folder, example_ward_html)

  # Function 5 -> Pass html to parser and get back basic listing Dict
  # parsed_data = jmpsa_ward_parser.ward_parser(ward_html, example_params)

  #Test function 5 -> returns: {"data": parking_spots_array, "manifest_update": }
  example_parsed_objects_result = jmpsa_ward_parser.ward_parser(example_ward_html, example_params)

  # Test Function 6 -> Save the parsed dict
  save_basic_parsed_step(run_folder, example_parsed_objects_result)

  # Function 7 -> Check detail_cache for previously cached records
  # Then return stale or unfetched records to runner.
  basic_records_parsed = example_parsed_objects_result["data"]
  details_search_array = jmpsa_util.create_details_search_array(basic_records_parsed)
  print(details_search_array[:2])

  check_cached_result = jmpsa_storage.check_cached_details(example_params["prefectural_id"], details_search_array)
  print(f"{check_cached_result["manifest_update"]}")
  save_check_detail_step(run_folder, check_cached_result)

  # Function 8 -> Send returned records to detail_fetcher and receive raw html
  spots_to_fetch = (
    check_cached_result["data"]["stale"] +
    check_cached_result["data"]["missing"]
)
  fetch_details_result = fetch_details(spots_to_fetch)
  print(f"{fetch_details_result["manifest_update"]}")

  # Function 9 -> Save/update raw html results in detail_cache/area13/p-62229.json
  save_raw_details_step(run_folder, example_params["prefectural_id"], fetch_details_result)

  # Function 10 -> Parse the raw html with detail_parser
  parsed_details_result = parse_details(fetch_details_result["data"])

  # Function 11 -> Save/update parsed record pages under parsed_details/details.jsonl
  save_parsed_details_step(run_folder, example_params["prefectural_id"], parsed_details_result)

  # Function 12 -> Normalise and save only the detail pages parsed in this run
  normalised_result = normalise_and_save_details_step(
    run_folder,
    example_params["prefectural_id"],
    parsed_details_result,
  )

  # Function 13 -> start run enricher
  enrich_result = enrich_run_records(run_folder)

  save_enriched_data_step(run_folder, enrich_result)
  transform_and_save_data_step(run_folder, enrich_result)


if __name__ == "__main__":
  scrape(example_params)

# Next steps 
# -> Define additional manifest.json final data, and create example. 
# -> Build json.save function into jmpsa_storage, that scans a dict, and updates the run json.
# -> Update the runner logic to include dict object handling. 
# -> Add the json return logic to the fetcher and parser files.
