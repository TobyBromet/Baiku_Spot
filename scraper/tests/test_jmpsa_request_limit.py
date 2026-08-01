import pytest

from jmpsa import jmpsa_detail_fetcher, jmpsa_runner, jmpsa_runner_offline
from jmpsa.jmpsa_util import RequestBudget, RequestLimitReached


def test_request_budget_enforces_hard_limit():
    budget = RequestBudget(2)

    budget.consume()
    budget.consume()

    assert budget.used == 2
    assert budget.remaining == 0
    with pytest.raises(RequestLimitReached):
        budget.consume()


@pytest.mark.parametrize("invalid_limit", [-1, 1.5, True, None])
def test_request_budget_rejects_invalid_limits(invalid_limit):
    with pytest.raises(ValueError):
        RequestBudget(invalid_limit)


def test_detail_fetcher_stops_when_shared_budget_is_exhausted(monkeypatch):
    fetched_ids = []

    def fake_fetch_detail_html(spot):
        fetched_ids.append(spot["detail_id"])
        return "<html></html>"

    monkeypatch.setattr(
        jmpsa_detail_fetcher,
        "fetch_detail_html",
        fake_fetch_detail_html,
    )
    spots = [
        {
            "detail_id": f"p-{index}",
            "cache_status": "missing",
        }
        for index in range(3)
    ]

    result = jmpsa_detail_fetcher.fetch_details(
        spots,
        request_budget=RequestBudget(2),
    )

    assert fetched_ids == ["p-0", "p-1"]
    assert len(result["data"]) == 2
    assert result["manifest_update"]["detail_cache"] == {
        "fetched": 2,
        "fetches_from_stale": 0,
        "fetches_from_missing": 2,
        "skipped_by_request_limit": 1,
    }


def test_live_scrape_uses_default_request_limit(monkeypatch):
    calls = []

    def fake_run_pipeline(params, **kwargs):
        calls.append((params, kwargs))
        return {"request_budget": {"limit": kwargs["request_limit"]}}

    monkeypatch.setattr(jmpsa_runner, "run_pipeline", fake_run_pipeline)

    result = jmpsa_runner.scrape({"ward": "suginami"})

    assert calls == [
        (
            {"ward": "suginami"},
            {"request_limit": jmpsa_runner.DEFAULT_REQUEST_LIMIT},
        )
    ]
    assert result["request_budget"]["limit"] == (
        jmpsa_runner.DEFAULT_REQUEST_LIMIT
    )


def test_live_scrape_rejects_zero_request_limit():
    with pytest.raises(ValueError):
        jmpsa_runner.scrape({"ward": "suginami"}, request_limit=0)


def test_runner_parses_custom_request_limit(monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        ["jmpsa_runner", "--request-limit", "10"],
    )

    args = jmpsa_runner.parse_args()

    assert args.request_limit == 10


def test_offline_scrape_disables_all_network_requests(monkeypatch, tmp_path):
    fixture_path = tmp_path / "ward.html"
    fixture_path.write_text("<html>fixture</html>", encoding="utf-8")
    calls = []

    def fake_run_pipeline(params, **kwargs):
        calls.append((params, kwargs))
        return {"request_budget": {"used": 0}}

    monkeypatch.setattr(jmpsa_runner_offline, "run_pipeline", fake_run_pipeline)

    result = jmpsa_runner_offline.scrape(
        {"ward": "suginami"},
        ward_html_path=fixture_path,
    )

    assert calls == [
        (
            {"ward": "suginami"},
            {
                "ward_html": "<html>fixture</html>",
                "request_limit": 0,
                "fetch_detail_pages": False,
            },
        )
    ]
    assert result["request_budget"]["used"] == 0
