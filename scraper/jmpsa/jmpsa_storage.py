from pathlib import Path
import json
from .jmpsa_util import timestamp
import datetime as dt

SCRAPER_DIR = Path(__file__).resolve().parents[1]
JMPSA_OUTPUT_DIRECTORY = SCRAPER_DIR / "output" / "jmpsa"


example_params = {
  "ward": "suginami",
  "query_type": "temporary",
  "prefecture": "tokyo",
  "prefectural_id": 13,
  "section": "杉並区"
}

def create_run_folder(params): 

    print(f"Creating folder for {params['ward']} {params['query_type']} search")

    date = dt.date.today().strftime("%Y-%m-%d")
    time = dt.datetime.now().strftime("%H%M%S")

    folder_name = f"{time}_{params["prefecture"]}_{params["ward"]}_{params["query_type"]}"

    file_path = (JMPSA_OUTPUT_DIRECTORY / "runs" / date / folder_name)
    file_path.mkdir(parents=True, exist_ok=True)

    if Path(file_path):
        print(f"Created folder: {folder_name} IN: {JMPSA_OUTPUT_DIRECTORY}/runs/{date}")

    return file_path

def create_manifest(run_folder, params):

    date = dt.date.today().strftime("%Y-%m-%d")
    time = dt.datetime.now().strftime("%H%M%S")

    manifest = {
        "run_id": f"{date}_{time}_{params['prefecture']}_{params['ward']}_{params['query_type']}",
        "source": "jmpsa",
        "created_at": f"{timestamp()}",
        "updated_at": f"{timestamp()}",
        "status": "started",
        "params": params,
        "files": {},
        "detail_cache": {},
        "counts": {},
        "errors": [],
        "raw_detail_files": [],
        "parsed_detail_files": [],
        "normalised_detail_files": [],
    }

    file_path = (run_folder / "manifest.json")
    file_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    print("")
    print(f"Created {manifest["run_id"]} manifest in '{file_path}'")
    print("")
    print(f"Manifest details -> {manifest}")
    print("")

def save_ward_html(path, html):
    print("Saving HTML data...")
    folder_path = (path / "raw_search_html")
    folder_path.mkdir(parents=True, exist_ok=True)

    file_path = (folder_path / "combined.html")
    file_path.write_text(html, encoding="utf-8")

    print(f"HTML saved to {file_path}")
    return {"data": file_path, "manifest_update": { "files": {"raw_search_html": f"{file_path}"}}}

def save_parsed_json(path, data):
    print("Saving Parsed data...")
    folder_path = (path / "parsed")
    folder_path.mkdir(parents=True, exist_ok=True)

    file_path = (folder_path / "basic_records.json")
    file_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    return {"manifest_update": { "files": {"basic_records": f"{file_path}"}}}

def save_details_html(prefectural_id, spot_array):
    print("Saving details page html")
    folder_path = (JMPSA_OUTPUT_DIRECTORY / "detail_cache" / f"area{prefectural_id}")
    folder_path.mkdir(parents=True, exist_ok=True)

    raw_detail_files = []
    for spot in spot_array:
        file_path = (folder_path / f"{spot['detail_id']}.json")
        spot["html_saved_at"] = timestamp()

        raw_detail_manifest_data = {
            "area_id": spot["area_id"],
            "detail_id": spot["detail_id"],
            "path": str(file_path),
            "source_url": spot["source_url"]
        }
        raw_detail_files.append(raw_detail_manifest_data)

        file_path.write_text(json.dumps(spot, ensure_ascii=False, indent=2), encoding="utf-8")

    manifest_update = { 
        "updated_raw_detail_files": raw_detail_files,
        "counts": {"details_saved": len(raw_detail_files)},
        "detail_cache": {"saved": len(raw_detail_files)}
    }

    return {"manifest_update": manifest_update}

    
def save_details_parsed_json(prefectural_id, spot_array):
    folder_path = (JMPSA_OUTPUT_DIRECTORY / "parsed_details" / f"area{prefectural_id}")
    print(f"Saving {len(spot_array)} parsed detail file to {str(folder_path)}")
    folder_path.mkdir(parents=True, exist_ok=True)
    
    parsed_detail_files = []

    for spot in spot_array:
        file_path = (folder_path / f"{spot['detail_id']}.json")
        spot["parsed_details_saved_at"] = timestamp()

        file_path.write_text(json.dumps(spot, ensure_ascii=False, indent=2), encoding="utf-8")

        parsed_detail_manifest_data = {
            "area_id": spot["area_id"],
            "detail_id": spot["detail_id"],
            "path": str(file_path),
            "source_url": spot["source_url"],
        }

        parsed_detail_files.append(parsed_detail_manifest_data)

    manifest_update = { 
        "updated_parsed_detail_files": parsed_detail_files,
        "counts": {"parsed_details_saved": len(parsed_detail_files)},
        "detail_cache": {"parsed_saved": len(parsed_detail_files)}
    }

    return {"manifest_update": manifest_update}


def save_normalised_details(prefectural_id, spot_array):
    """Save normalised detail records alongside the parsed detail cache."""

    folder_path = (
        JMPSA_OUTPUT_DIRECTORY
        / "normalised_details"
        / f"area{prefectural_id}"
    )
    print(f"Saving {len(spot_array)} normalised detail files to {folder_path}")
    folder_path.mkdir(parents=True, exist_ok=True)

    normalised_detail_files = []

    for spot in spot_array:
        file_path = folder_path / f"{spot['detail_id']}.json"
        file_path.write_text(
            json.dumps(spot, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        normalised_detail_files.append({
            "area_id": spot["area_id"],
            "detail_id": spot["detail_id"],
            "path": str(file_path),
            "source_url": spot["source_url"],
        })

    return {
        "manifest_update": {
            "normalised_detail_files": normalised_detail_files,
            "counts": {
                "normalised_details_saved": len(normalised_detail_files),
            },
        },
    }


def check_cached_details(prefectural_id, details_search_array):
    folder_path = (JMPSA_OUTPUT_DIRECTORY / "parsed_details" / f"area{prefectural_id}")
    print(folder_path)
    if not folder_path.is_dir():
        print("No details found")
        for spot in details_search_array:
            spot["cache_status"] = "missing"

        manifest_update = {
            "detail_cache": {
                "existing_fresh": 0,
                "existing_stale": 0,
                "missing": len(details_search_array)
            }}
        data = {
            "fresh": [],
            "stale": [], 
            "missing": details_search_array
        }
        return {"data": data, "manifest_update": manifest_update}

    else:
        fresh = []
        stale = []
        missing = []
        for spot in details_search_array:
            file_path = (JMPSA_OUTPUT_DIRECTORY / "parsed_details" / f"area{prefectural_id}" / f"{spot['detail_id']}.json")
            if file_path.is_file():
                with open(file_path, "r", encoding="utf-8") as file:
                    details = json.load(file)
                    fetched_at = dt.datetime.fromisoformat(details["fetched_at"])
                    time_since_fetch = dt.datetime.now().astimezone() - fetched_at
                    if time_since_fetch.days > 7:
                        stale.append(spot)
                        spot["cache_status"] = "stale"
                    else:
                        fresh.append(spot)
                        spot["cache_status"] = "fresh"
            else:
                spot["cache_status"] = "missing"
                missing.append(spot)

        manifest_update = {
            "detail_cache": {
                "existing_fresh": len(fresh),
                "existing_stale": len(stale),
                "missing": len(missing)
            }}
        data = {
            "fresh": fresh,
            "stale": stale, 
            "missing": missing
        }

        return {"data": data, "manifest_update": manifest_update}

def save_enriched(file_path, data):
    folder_path = (file_path / "enriched")
    folder_path.mkdir(parents=True, exist_ok=True)

    file_path = (folder_path / "enriched_records.json")
    file_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    return {"manifest_update": { "files": {"enriched_records": f"{file_path}"}}}


def save_transformed(run_folder, batch):
    """Save the current run's complete records in Rails-importable form."""
    folder_path = run_folder / "transformed"
    folder_path.mkdir(parents=True, exist_ok=True)

    file_path = folder_path / "rails_import.json"
    file_path.write_text(
        json.dumps(batch, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return {
        "manifest_update": {
            "files": {
                "transformed_records": str(file_path),
            },
            "counts": {
                "records_transformed": len(batch["records"]),
            },
        },
    }


def read_manifest(run_folder):
    manifest_path = run_folder / "manifest.json"
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def update_manifest(path, manifest_update):
    manifest_file = path / "manifest.json"
    print(manifest_file)
    with open(manifest_file, "r", encoding="utf-8") as file:
        manifest = json.load(file)

    manifest["updated_at"] = timestamp()

    for section, values in manifest_update.items():
        if section in ["files", "counts", "params", "detail_cache"] and isinstance(values, dict):
            manifest[section].update(values)
        elif section == "errors" and isinstance(values, list):
            manifest["errors"].extend(values)
        elif section in ["parsed_detail_files", "raw_detail_files"] and isinstance(values, dict):
            manifest[section].extend(values)
        else:
            manifest[section] = values

    with open(manifest_file, "w", encoding="utf-8") as file:
        json.dump(manifest, file, ensure_ascii=False, indent=2)

    print("Manifest updated!\n")

 def load_parsed_detail(prefectural_id, detail_id):
    file_path = (
        JMPSA_OUTPUT_DIRECTORY
        / "parsed_details"
        / f"area{prefectural_id}"
        / f"{detail_id}.json"
    )

    if not file_path.is_file():
        return None
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)

    def load_storage_enriched_detail(prefectural_id, detail_id):
        (prefectural_id, detail_id):
    file_path = (
        JMPSA_OUTPUT_DIRECTORY
        / "normalised_details"
        / f"area{prefectural_id}"
        / f"{detail_id}.json"
    )

    if not file_path.is_file():
        return None
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


example_manifest = {
  "run_id": "2026-07-07_192640_tokyo_suginami_test_temporary",
  "source": "jmpsa",
  "created_at": "2026-07-07_192640",
  "updated_at": "2026-07-07_192640",
  
  "status": "started",
  "params": {
    "ward": "suginami_test",
    "query_type": "temporary",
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
      "existing_fresh": 99,
      "existing_stale": 13,
      "missing": 174,
      "fetched": 187,
      "fetches_from_stale": 13,
      "fetches_from_missing": 174,
      "saved": 187,
      "parsed_saved": 187
  },
  
  "raw_detail_files": [
        {
            "source_id": "p-62229",
            "source_url": "https://www.jmpsa.or.jp/society/parking/area13/p-62229.html",
            "file_path": "cache/raw_details/area13/p-62229.json"
        },
  ],

  "parsed_detail_files": [
        {
            "source_id": "p-62229",
            "source_url": "https://www.jmpsa.or.jp/society/parking/area13/p-62229.html",
            "file_path": "cache/parsed_details/area13/p-62229.json"
        },
  ],
  
  "counts": {
    "search_pages_fetched": 26,

    "basic_records_found": 273,
    "basic_records_saved": 273,
    "basic_records_parsed": 273,
    "parsed_records_saved": 273,

    "details_found": 273,
    "details_saved": 273,
    "details_parsed": 273,
    "parsed_details_saved": 0,

    "records_enriched": 273,
    "records_transformed": 273,
    "records_saved": 273
    
  },
  "errors": []
}
