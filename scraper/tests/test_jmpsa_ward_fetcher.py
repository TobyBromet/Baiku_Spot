import pytest

from jmpsa.jmpsa_ward_fetcher import build_search_url


@pytest.mark.parametrize(
    ("query_type", "suffix"),
    [
        ("temporary", "-1.html"),
        ("monthly", "-2.html"),
    ],
)
def test_build_search_url_preserves_jmpsa_scope_distinction(
    query_type,
    suffix,
):
    url = build_search_url({
        "query_type": query_type,
        "prefectural_id": 13,
        "section": "渋谷区",
    })

    assert url.endswith(f"/渋谷区{suffix}")
