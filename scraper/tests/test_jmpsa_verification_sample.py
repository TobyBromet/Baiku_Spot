from copy import deepcopy

from jmpsa.jmpsa_transformer import normalised_example
from jmpsa.jmpsa_verification_sample import select_records


def test_select_records_is_distinct_deterministic_and_records_source_gaps():
    records = []
    for number in range(10):
        record = deepcopy(normalised_example)
        record["detail_id"] = f"p-{number:02d}"
        record["name"] = f"Parking {number}"
        record["normalised_data"]["closed_days"]["ai"] = False
        records.append(record)

    records[0]["normalised_data"]["notes"]["ai"] = False
    records[0]["normalised_data"]["prices"]["base_rates"] *= 2
    records[1]["normalised_data"]["prices"] = {
        "base_rates": [],
        "maximum_rates": [],
        "long_term_rates": [],
    }
    for index in (3, 4):
        records[index]["normalised_data"]["vehicle_restrictions"][
            "dimensions"
        ]["max_length"] = 220
    for index in (5, 6):
        records[index]["normalised_data"]["prices"]["base_rates"][0].update(
            start_time="08:00",
            end_time="18:00",
        )

    selected, selections, gaps = select_records(list(reversed(records)))
    repeated, repeated_selections, repeated_gaps = select_records(records)

    assert len(selected) == 10
    assert len({record["detail_id"] for record in selected}) == 10
    assert [record["detail_id"] for record in selected] == [
        record["detail_id"] for record in repeated
    ]
    assert selections == repeated_selections
    assert gaps == repeated_gaps == ["ai_closure_info"]
