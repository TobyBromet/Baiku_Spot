from pathlib import Path
import datetime as dt


def create_details_search_array(basic_records_parsed):

  details_check_array = []
  for parking_spot in basic_records_parsed:
    spot_ids = {
      "detail_id": parking_spot["detail_id"],
      "area_id": parking_spot["area_id"],
      "source_url": parking_spot["parking_spot_url"]
    }
    details_check_array.append(spot_ids)

  return details_check_array

def timestamp():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")