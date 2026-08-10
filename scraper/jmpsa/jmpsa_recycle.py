from copy import deepcopy
import unicodedata


def canonicalise_value(value):
    if isinstance(value, str):
        value = unicodedata.normalize("NFKC", value)
        return " ".join(value.split())

    if isinstance(value, dict):
        return {
            key: canonicalise_value(item)
            for key, item in sorted(value.items())
        }

    if isinstance(value, list):
        return [canonicalise_value(item) for item in value]

    return value


def comparable_parsed_detail(record):
    """Return only fields that represent meaningful listing content."""

    return canonicalise_value({
        "name": record.get("name"),
        "detail_data": record.get("detail_data", {}),
    })


def can_reuse_normalised_detail(
    previous_parsed,
    current_parsed,
    previous_normalised,
):
    if previous_parsed is None or previous_normalised is None:
        return False

    if previous_parsed.get("detail_id") != current_parsed.get("detail_id"):
        return False

    if previous_normalised.get("detail_id") != current_parsed.get("detail_id"):
        return False

    if "normalised_data" not in previous_normalised:
        return False

    return (
        comparable_parsed_detail(previous_parsed)
        == comparable_parsed_detail(current_parsed)
    )

def reuse_normalised_detail(previous_normalised, current_parsed):
    return {
        "name": current_parsed["name"],
        "area_id": current_parsed["area_id"],
        "detail_id": current_parsed["detail_id"],
        "source_url": current_parsed["source_url"],
        "fetched_at": current_parsed["fetched_at"],
        "parsed_at": current_parsed["parsed_at"],
        # Preserve this because the LLM was not called again.
        "normalised_at": previous_normalised["normalised_at"],
        "normalised_data": deepcopy(
            previous_normalised["normalised_data"]
        ),
    }