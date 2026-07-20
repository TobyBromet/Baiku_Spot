import pytest

from jmpsa.jmpsa_normaliser import normalise_parking_type
from jmpsa.jmpsa_normaliser import normalise_capacity


@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        ("時間貸", "temporary"),
        ("時間貸駐車場", "temporary"),
        ("時間貸バイク駐車場", "temporary"),
        ("月極", "monthly"),
        ("月極駐車場", "monthly"),
        ("月極バイク駐車場", "monthly"),
        ("時間貸・月極", "mixed"),
        ("時間貸 月極", "mixed"),
        ("時間貸／月極", "mixed"),
        ("時間貸/月極", "mixed"),
        ("その他", "unknown"),
        ("", "unknown"),
        (None, "unknown"),
    ],
)

def test_normalise_parking_type(raw_value, expected):
    assert normalise_parking_type(raw_value) == expected

@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        ("1台", 1),
        ("5台", 5),
        ("5 台", 5),
        ("収容台数：12台", 12),
        ("125cc以上 5台", 5),
        ("126cc以上 2台", 2),
        ("記載なし", None),
        ("不明", None),
        ("", None),
        (None, None),
    ],
)

def test_normalise_capacity(raw_value, expected):
    assert normalise_capacity(raw_value) == expected