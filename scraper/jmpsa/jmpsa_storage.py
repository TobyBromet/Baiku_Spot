from pathlib import Path
import datetime as dt
import json

example_params = {
  "ward": "suginami",
  "query_type": "weekly",
  "prefecture": "tokyo",
  "prefectural_id": 13,
  "section": "杉並区"
}

def create_run_folder(params): 

    print(f"Creating folder for {params['ward']} {params['query_type']} search")

    date = dt.date.today().strftime("%Y-%m-%d")
    time = dt.datetime.now().strftime("%H%M%S")

    folder_name = f"{time}_{params["prefecture"]}_{params["ward"]}_{params["query_type"]}"

    file_path = Path(f"../output/jmpsa/runs/{date}/{folder_name}")
    file_path.mkdir(parents=True, exist_ok=True)

    if Path(file_path):
        print(f"Created folder: {folder_name} IN: ../output/jmpsa/runs/{date}")

    return file_path

def create_manifest(run_folder, params):

    date = dt.date.today().strftime("%Y-%m-%d")
    time = dt.datetime.now().strftime("%H%M%S")
    timestamp = dt.datetime.now().strftime("%Y-%m-%d_%H%M%S%Z%z")

    manifest = {
        "run_id": f"{date}_{time}_{params['prefecture']}_{params['ward']}_{params['query_type']}",
        "source": "jmpsa",
        "created_at": f"{timestamp}",
        "status": "started",
        "params": params,
        "files": {},
        "counts": {},
        "errors": []
    }

    file_path = Path(f"{run_folder}/manifest.json")
    file_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    print("")
    print(f"Created {manifest["run_id"]} manifest in '{file_path}'")
    print("")
    print(f"Manifest details -> {manifest}")
    print("")

def save_ward_html(path, html):
    print("Saving HTML data...")
    folder_path = Path(f"{path}/raw_search_html")
    folder_path.mkdir(parents=True, exist_ok=True)

    file_path = Path(f"{folder_path}/combined.html")
    file_path.write_text(html, encoding="utf-8")

    print(f"HTML saved to {file_path}")
    return file_path

def save_parsed_json(path, data):
    print("Saving Parsed data...")
    folder_path = Path(f"{path}/parsed")
    folder_path.mkdir(parents=True, exist_ok=True)

    file_path = Path(f"{folder_path}/basic_records.json")
    file_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

