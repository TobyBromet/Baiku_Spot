from pathlib import Path
import datetime as dt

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
    time = dt.datetime.now().strftime("%H:%M")

    folder_name = f"{time}_{params["prefecture"]}_{params["ward"]}_{params["query_type"]}"

    file_path = Path(f"../output/jmpsa/runs/{date}/{folder_name}")
    file_path.mkdir(parents=True, exist_ok=True)

    if Path(file_path):
        print(f"Created folder: {folder_name} IN: ../output/jmpsa/runs/{date}")