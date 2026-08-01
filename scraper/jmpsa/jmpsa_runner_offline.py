from pathlib import Path

from .jmpsa_runner import run_pipeline


example_params = {
  "ward": "suginami_test",
  "query_type": "temporary",
  "prefecture": "tokyo",
  "prefectural_id": 13,
  "section": "杉並区"
}

EXAMPLE_WARD_HTML_PATH = (
  Path(__file__).resolve().parents[1]
  / "output/jmpsa/runs/2026-07-07/185201_tokyo_suginami_weekly/"
  "raw_search_html/combined.html"
)


def scrape(params=example_params, ward_html_path=EXAMPLE_WARD_HTML_PATH):
  """Exercise the pipeline using local data without making HTTP requests."""
  ward_html = Path(ward_html_path).read_text(encoding="utf-8")
  return run_pipeline(
    params,
    ward_html=ward_html,
    request_limit=0,
    fetch_detail_pages=False,
  )


if __name__ == "__main__":
  scrape()
