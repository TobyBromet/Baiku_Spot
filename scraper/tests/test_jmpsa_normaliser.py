import pytest

from jmpsa.jmpsa_normaliser import normalise_parking_type
from jmpsa.jmpsa_normaliser import normalise_capacity
from jmpsa.jmpsa_normaliser import normalise_phone_number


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

@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        ("TEL：０３－５３１８－８７６５", "0353188765"),
        ("0570-027-109　受付時間9:30～18:00", "0570027109"),
        ("0120-100-608", "0120100608"),
        ("ＴＥＬ：０３－５３１８－８７６５", "0353188765"),
        ("TEL: ０３ー５３１８ー８７６５", "0353188765"),
        ("電話：03－5318－8765", "0353188765"),

        # No separators
        ("TEL：0353188765", "0353188765"),
        ("お問い合わせ 09012345678", "09012345678"),

        # Different Japanese landline area codes
        ("TEL：045-123-4567", "0451234567"),
        ("TEL：052-123-4567", "0521234567"),
        ("TEL：075-123-4567", "0751234567"),
        ("TEL：098-123-4567", "0981234567"),

        # Mobile numbers
        ("携帯：090-1234-5678", "09012345678"),
        ("TEL：080-9876-5432", "08098765432"),
        ("TEL：070-1111-2222", "07011112222"),

        # Toll-free and Navi Dial
        ("フリーダイヤル：0120-100-608", "0120100608"),
        ("TEL：0120－999－888", "0120999888"),
        ("ナビダイヤル：0570-027-109", "0570027109"),

        # Phone number embedded in additional information
        ("受付時間：9:30～18:00　TEL：0120-100-608", "0120100608",),
        ("管理会社：03-1234-5678（平日9:00～17:00）","0312345678",),

        # Whitespace around the number
        ("  TEL： 03-5318-8765  ", "0353188765"),
        ("TEL：03－5318－8765　受付時間9:30～18:00", "0353188765"),

        # Missing or invalid values
        ("", None),
        (None, None),
        ("電話番号はありません", None),
        ("TEL：03-1234", None),
        ("TEL：abcdefghijk", None),
    ],
)

def test_normalise_phone_number(raw_value, expected):
    assert normalise_phone_number(raw_value) == expected