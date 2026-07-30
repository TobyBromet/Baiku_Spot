from pathlib import Path
import datetime as dt


class RequestLimitReached(RuntimeError):
  """Raised before an HTTP request would exceed the run budget."""


class RequestBudget:
  def __init__(self, limit):
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 0:
      raise ValueError("request limit must be a non-negative integer")

    self.limit = limit
    self.used = 0

  @property
  def remaining(self):
    return self.limit - self.used

  def consume(self):
    if self.remaining <= 0:
      raise RequestLimitReached(
        f"HTTP request limit of {self.limit} has been reached"
      )

    self.used += 1


def create_details_search_array(basic_records_parsed):

  details_check_array = []
  for parking_spot in basic_records_parsed:
    spot_ids = {
      "detail_id": parking_spot["detail_id"],
      "area_id": parking_spot["area_id"],
      "source_url": parking_spot["source_url"]
    }
    details_check_array.append(spot_ids)

  return details_check_array

def timestamp():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")

DETAIL_KEY_MAP = {
  "所在地": "address",
  "駐車場形態": "parking_type_raw",
  "定休日": "closed_days_text",
  "利用可能時間": "opening_hours_text",
  "料金（時間貸）": "hourly_price_text",
  "料金（月極）": "monthly_price_text",
  "収容台数": "capacity_text",
  "車両制限": "vehicle_restrictions_text",
  "備考": "notes",
  "管理会社": "operator_name",
  "最終更新日": "source_last_updated_text",
  "TEL": "phone_number",
  "latitude": "latitude",
  "longitude": "longitude",
  }

def convert_jp_key_to_en(key):
  return DETAIL_KEY_MAP.get(key, key)
