import argparse

from . import jmpsa_storage, jmpsa_util, jmpsa_ward_fetcher, jmpsa_ward_parser
from .jmpsa_detail_fetcher import fetch_details
from .jmpsa_detail_parser import parse_details
from .jmpsa_enricher import enrich_run_records
from .jmpsa_normaliser import normalise_parsed_details
from .jmpsa_transformer import transform_batch
from .jmpsa_recycle import reuse_normalised_detail
from .jmpsa_recycle import can_reuse_normalised_detail


DEFAULT_REQUEST_LIMIT = 100000

example_params = {
  "ward": "suginami",
  "query_type": "temporary",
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


def save_raw_html_step(run_folder, html):
  save_result = jmpsa_storage.save_ward_html(run_folder, html)
  jmpsa_storage.update_manifest(run_folder, save_result["manifest_update"])
  return save_result


def save_basic_parsed_step(run_folder, basic_parsed_result):
  jmpsa_storage.update_manifest(
    run_folder,
    basic_parsed_result["manifest_update"],
  )
  save_result = jmpsa_storage.save_parsed_json(
    run_folder,
    basic_parsed_result["data"],
  )
  jmpsa_storage.update_manifest(run_folder, save_result["manifest_update"])
  return save_result


def save_raw_details_step(run_folder, prefectural_id, fetch_details_result):
  jmpsa_storage.update_manifest(
    run_folder,
    fetch_details_result["manifest_update"],
  )
  save_result = jmpsa_storage.save_details_html(
    prefectural_id,
    fetch_details_result["data"],
  )
  jmpsa_storage.update_manifest(run_folder, save_result["manifest_update"])
  return save_result


def save_parsed_details_step(
    run_folder,
    prefectural_id,
    parsed_details_result,
):
  jmpsa_storage.update_manifest(
    run_folder,
    parsed_details_result["manifest_update"],
  )
  save_result = jmpsa_storage.save_details_parsed_json(
    prefectural_id,
    parsed_details_result["data"],
  )
  jmpsa_storage.update_manifest(run_folder, save_result["manifest_update"])
  return save_result

def normalise_and_save_details_step(
    run_folder,
    prefectural_id,
    parsed_details,
    reused_records,
  ):
  """Normalise changed details and save them with reused cache records."""
  normalised_result = normalise_parsed_details(parsed_details)

  records_to_save = reused_records + normalised_result["data"]

  save_result = jmpsa_storage.save_normalised_details(
    prefectural_id,
    records_to_save,
  )

  manifest_update = {
    **save_result["manifest_update"],
    "counts": {
      **normalised_result["manifest_update"]["counts"],
      **save_result["manifest_update"]["counts"],
      "normalised_details_reused": len(reused_records),
    },
  }
  jmpsa_storage.update_manifest(run_folder, manifest_update)

  return {
    "data": records_to_save,
    "manifest_update": manifest_update,
  }


def save_check_detail_step(run_folder, check_result):
  jmpsa_storage.update_manifest(run_folder, check_result["manifest_update"])


def save_enriched_data_step(run_folder, enriched_data_result):
  jmpsa_storage.update_manifest(
    run_folder,
    enriched_data_result["manifest_update"],
  )
  save_result = jmpsa_storage.save_enriched(
    run_folder,
    enriched_data_result["data"],
  )
  jmpsa_storage.update_manifest(run_folder, save_result["manifest_update"])
  return save_result


def transform_and_save_data_step(
  run_folder,
  enriched_data_result,
  *,
  search_complete,
):
  """Transform only complete records detected in the current run."""
  complete_records = enriched_data_result["data"]["complete"]
  manifest = jmpsa_storage.read_manifest(run_folder)
  params = manifest["params"]
  transformed_batch = transform_batch(
    complete_records,
    run_id=manifest["run_id"],
    observed_at=manifest["created_at"],
    scope={
      "area_id": f"area{params['prefectural_id']}",
      "section": params["section"],
      "parking_type": params["query_type"],
    },
    search_complete=search_complete,
  )
  save_result = jmpsa_storage.save_transformed(
    run_folder,
    transformed_batch,
  )
  jmpsa_storage.update_manifest(run_folder, save_result["manifest_update"])

  return {
    "data": transformed_batch,
    **save_result,
  }


def empty_detail_fetch_result(skipped_count):
  """Represent a deliberately request-free detail-fetch stage."""
  return {
    "data": [],
    "manifest_update": {
      "detail_cache": {
        "fetched": 0,
        "fetches_from_stale": 0,
        "fetches_from_missing": 0,
        "skipped_by_request_limit": skipped_count,
      },
      "counts": {
        "details_found": 0,
      },
    },
  }


def run_pipeline(
    params,
    *,
    ward_html=None,
    request_limit=DEFAULT_REQUEST_LIMIT,
    fetch_detail_pages=True,
):
  """Run the JMPSA pipeline with one shared HTTP request budget.

  Passing ``ward_html`` skips the search-page request. Setting
  ``fetch_detail_pages`` to ``False`` makes the pipeline fully offline and
  enriches the current run using only existing normalised cache entries.
  """
  request_budget = jmpsa_util.RequestBudget(request_limit)
  run_folder = jmpsa_storage.create_run_folder(params)
  jmpsa_storage.create_manifest(run_folder, params)

  if ward_html is None:
    search_result = jmpsa_ward_fetcher.fetch_html(
      params,
      request_budget=request_budget,
    )
    ward_html = search_result["html"]
    search_complete = search_result["search_complete"]
  else:
    search_complete = False

  save_raw_html_step(run_folder, ward_html)

  basic_result = jmpsa_ward_parser.ward_parser(ward_html, params)
  save_basic_parsed_step(run_folder, basic_result)

  details_search_array = jmpsa_util.create_details_search_array(
    basic_result["data"]
  )
  cache_result = jmpsa_storage.check_cached_details(
    params["prefectural_id"],
    details_search_array,
  )
  save_check_detail_step(run_folder, cache_result)

  spots_to_fetch = (
    cache_result["data"]["stale"]
    + cache_result["data"]["missing"]
  )

  cached_details_to_normalise = []

  """Checking for fresh results with missing normalised files i.e. self-healing"""
  for spot in cache_result["data"]["fresh"]:
      detail_id = spot["detail_id"]

      previous_normalised = jmpsa_storage.load_normalised_detail(
          params["prefectural_id"],
          detail_id,
      )

      if previous_normalised is None:
          cached_parsed = jmpsa_storage.load_parsed_detail(
              params["prefectural_id"],
              detail_id,
          )

          if cached_parsed is not None:
              cached_details_to_normalise.append(cached_parsed)

  if fetch_detail_pages:
    detail_fetch_result = fetch_details(
      spots_to_fetch,
      request_budget=request_budget,
    )
  else:
    detail_fetch_result = empty_detail_fetch_result(len(spots_to_fetch))

  save_raw_details_step(
    run_folder,
    params["prefectural_id"],
    detail_fetch_result,
  )

  parsed_details_result = parse_details(detail_fetch_result["data"])

  """
  Adding a simple checker to see if newly parsed records differ from existing records.
  If there are no changes, we can skip the normalisation step and save on expensive LLM calls. 
  """
  details_to_reuse = []
  details_to_normalise = list(cached_details_to_normalise)

  for current_parsed_detail in parsed_details_result["data"]:
    detail_id = current_parsed_detail["detail_id"]

    previous_parsed_detail = jmpsa_storage.load_parsed_detail(
        params["prefectural_id"],
        detail_id,
    )

    previous_normalised_detail = jmpsa_storage.load_normalised_detail(
        params["prefectural_id"],
        detail_id,
    )

    """
    Checks if previous matches current record, and if there is a valid normalised detail.
    """
    if can_reuse_normalised_detail(
        previous_parsed_detail,
        current_parsed_detail,
        previous_normalised_detail,
    ):
        details_to_reuse.append(
            reuse_normalised_detail(
                previous_normalised_detail,
                current_parsed_detail,
            )
        )
    else:
        details_to_normalise.append(current_parsed_detail)

  save_parsed_details_step(
    run_folder,
    params["prefectural_id"],
    parsed_details_result,
  )

  normalise_and_save_details_step(
    run_folder,
    params["prefectural_id"],
    details_to_normalise,
    details_to_reuse,
  )

  enriched_result = enrich_run_records(run_folder)
  save_enriched_data_step(run_folder, enriched_result)
  transformed_result = transform_and_save_data_step(
    run_folder,
    enriched_result,
    search_complete=search_complete,
  )

  request_manifest_update = {
    "request_budget": {
      "limit": request_budget.limit,
      "used": request_budget.used,
      "remaining": request_budget.remaining,
      "exhausted": request_budget.remaining == 0,
    },
    "status": "completed",
  }
  jmpsa_storage.update_manifest(run_folder, request_manifest_update)

  return {
    "run_folder": run_folder,
    "basic": basic_result,
    "cache": cache_result,
    "details": detail_fetch_result,
    "enriched": enriched_result,
    "transformed": transformed_result,
    "request_budget": request_manifest_update["request_budget"],
  }


def scrape(params, request_limit=DEFAULT_REQUEST_LIMIT):
  """Run the live scraper with a hard cap on total HTTP requests."""
  if request_limit < 1:
    raise ValueError("live scraper request limit must be at least 1")

  return run_pipeline(params, request_limit=request_limit)


def parse_args():
  parser = argparse.ArgumentParser(description="Run the live JMPSA scraper")
  parser.add_argument(
    "--request-limit",
    type=int,
    default=DEFAULT_REQUEST_LIMIT,
    help=(
      "Maximum total HTTP requests for this run "
      f"(default: {DEFAULT_REQUEST_LIMIT})"
    ),
  )
  return parser.parse_args()


if __name__ == "__main__":
  args = parse_args()
  scrape(example_params, request_limit=args.request_limit)
