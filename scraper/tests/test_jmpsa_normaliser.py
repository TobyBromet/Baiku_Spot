import pytest

import jmpsa.jmpsa_normaliser as jmpsa_normaliser
from jmpsa.jmpsa_normaliser import normalise_parking_type
from jmpsa.jmpsa_normaliser import normalise_capacity
from jmpsa.jmpsa_normaliser import normalise_phone_number
from jmpsa.jmpsa_normaliser import normalise_closed_days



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

import pytest

from jmpsa.jmpsa_normaliser import normalise_opening_hours


@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        # Explicit 24-hour expressions
        ("24時間", "24H"),
        ("２４時間", "24H"),
        ("24時間営業", "24H"),
        ("24時間利用可能", "24H"),
        ("終日", "24H"),
        ("終日利用可能", "24H"),

        # Time ranges covering the entire day
        ("00:00～23:59", "24H"),
        ("0:00～23:59", "24H"),
        ("0:00〜24:00", "24H"),
        ("00:00-24:00", "24H"),
        ("0：00～24：00", "24H"),

        # Whitespace variations
        (" 24時間 ", "24H"),
        ("24時間\n", "24H"),
        ("00:00 ～ 23:59", "24H"),
        ("0:00 〜 24:00", "24H"),

        # Ordinary opening hours should remain unchanged
        ("9:00～18:00", "9:00～18:00"),
        ("09:00～18:00", "09:00～18:00"),
        ("9:30〜17:00", "9:30〜17:00"),
        ("10:00-20:00", "10:00-20:00"),

        # Opening hours with Japanese text
        ("平日 9:00～18:00", "平日 9:00～18:00"),
        ("月～金 9:00～17:00", "月～金 9:00～17:00"),
        ("土日祝 10:00～16:00", "土日祝 10:00～16:00"),

        # Overnight opening periods should not be treated as 24H
        ("18:00～翌朝9:00", "18:00～翌朝9:00"),
        ("22:00～翌8:00", "22:00～翌8:00"),
        ("23:00～翌6:00", "23:00～翌6:00"),

        # Multiple opening periods
        ("9:00～12:00、13:00～18:00", "9:00～12:00、13:00～18:00"),
        ("8:00～20:00（休憩時間を除く）", "8:00～20:00（休憩時間を除く）"),

        # Missing or unclear values
        ("", "unknown"),
        (None, "unknown"),
        ("不明", "unknown"),
        ("お問い合わせください", "unknown"),
        ("記載なし", "unknown"),
    ],
)
def test_normalise_opening_hours(raw_value, expected):
    assert normalise_opening_hours(raw_value) == expected

@pytest.fixture
def mock_closed_days_summary(monkeypatch):
    def fake_summary(text):
        return {
            "summary_en": f"English summary for: {text}",
            "summary_jp": f"日本語要約：{text}",
        }

    monkeypatch.setattr(
        jmpsa_normaliser,
        "get_jmpsa_closed_days_summary",
        fake_summary,
    )

@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        # No regular closing days
        ("年中無休", {"raw_text": "年中無休", "check_url": False, "holidays": False, "ai": False}),
        ("無休", {"raw_text": "無休", "check_url": False, "holidays": False, "ai": False}),
        ("定休日なし", {"raw_text": "定休日なし", "check_url": False, "holidays": False, "ai": False}),
        ("なし", {"raw_text": "なし", "check_url": False, "holidays": False, "ai": False}),
        ("なし（詳細は備考のURLのリンク先をご確認ください）",{"raw_text": "なし（詳細は備考のURLのリンク先をご確認ください）", "check_url": True, "holidays": False, "ai": False},),

        # Closing days stated — only three AI cases
        ("毎週水曜日", {"raw_text": "毎週水曜日", "check_url": False, "holidays": True, "ai": True}),
        ("毎月第2・第4火曜日（祝日の場合は翌平日）", {"raw_text": "毎月第2・第4火曜日（祝日の場合は翌平日）", "check_url": False, "holidays": True, "ai": True},),
        ("年末年始。詳細はホームページをご確認ください。",{"raw_text": "年末年始。詳細はホームページをご確認ください。", "check_url": True, "holidays": True, "ai": True},),

        # Missing or unclear information
        (None, {"raw_text": "", "check_url": None, "holidays": None, "ai": False}),
        ("", {"raw_text": "", "check_url": None, "holidays": None, "ai": False}),
        ("記載なし", {"raw_text": "記載なし", "check_url": False, "holidays": None, "ai": False}),
        ("詳細はお問い合わせください", {"raw_text": "詳細はお問い合わせください", "check_url": False, "holidays": None, "ai": False},),
    ],
)

def test_normalise_closed_days(
    raw_value,
    expected,
    mock_closed_days_summary,
):
    result = jmpsa_normaliser.normalise_closed_days(raw_value)

    assert result["raw_text"] == expected["raw_text"]
    assert result["check_url"] is expected["check_url"]
    assert result["holidays"] is expected["holidays"]
    assert result["ai"] is expected["ai"]

    if expected["holidays"] is True:
        assert isinstance(result["en"], str)
        assert result["en"]
        assert isinstance(result["jp"], str)
        assert result["jp"]
    else:
        assert result["en"] == None
        assert result["jp"] == None

"""
@pytest.mark.parametrize(
    ("raw_value", "expected"),
    []
)

"""

from jmpsa.jmpsa_normaliser import normalise_dimensions

EMPTY_DIMENSIONS = {
    "max_length": None,
    "max_width": None,
    "max_height": None,
}

@pytest.mark.parametrize(
    ("source_text", "expected"),
    [
        (
            "車室サイズ長さ: 500cm　幅: 273cm※詳細は備考のURLのリンク先をご確認ください。",
            {"max_length": 500, "max_width": 273, "max_height": None},
        ),
        (
            "車室サイズ長さ: 500cm　幅: 240cm　高さ: 247cm※詳細は備考のURLのリンク先をご確認ください。",
            {"max_length": 500, "max_width": 240, "max_height": 247},
        ),
        (
            "全長500cm、全幅200cm、全高250cm以下",
            {"max_length": 500, "max_width": 200, "max_height": 250},
        ),
        (
            "長さ 5m / 横幅 2.4m / 車高 2m",
            {"max_length": 500, "max_width": 240, "max_height": 200},
        ),
        (
            "奥行き5000mm 幅1800mm 高さ2000mm",
            {"max_length": 500, "max_width": 180, "max_height": 200},
        ),
        (
            "長さ：５００ｃｍ　幅：１８０ｃｍ　高さ：２００ｃｍ",
            {"max_length": 500, "max_width": 180, "max_height": 200},
        ),
        (
            "長さ500センチ、幅200センチ、高さ250センチ",
            {"max_length": 500, "max_width": 200, "max_height": 250},
        ),
        (
            "長さ5メートル、幅2メートル、高さ2.5メートル",
            {"max_length": 500, "max_width": 200, "max_height": 250},
        ),
        (
            "奥行5000ミリメートル、横幅1800ミリ、高さ2000ミリ",
            {"max_length": 500, "max_width": 180, "max_height": 200},
        ),
        (
            "全長約500cm、全幅約200cm、全高約220cm",
            {"max_length": 500, "max_width": 200, "max_height": 220},
        ),
        (
            "長さ最大500cm、幅最大190cm、高さ最大210cm",
            {"max_length": 500, "max_width": 190, "max_height": 210},
        ),
        (
            "全長制限500cm、全幅制限200cm、全高制限230cm",
            {"max_length": 500, "max_width": 200, "max_height": 230},
        ),
        (
            "長さ=500cm 幅＝200cm 高さ=250cm",
            {"max_length": 500, "max_width": 200, "max_height": 250},
        ),
        (
            "長さは500cm、幅は200cm、高さは250cm",
            {"max_length": 500, "max_width": 200, "max_height": 250},
        ),
        (
            "長さ500.5cm、幅180.5cm、高さ200.5cm",
            {"max_length": 500.5, "max_width": 180.5, "max_height": 200.5},
        ),
        (
            "高さ制限：2.1m",
            {"max_length": None, "max_width": None, "max_height": 210},
        ),
        (
            "排気量による制限はありません。詳細はリンク先をご確認ください。",
            EMPTY_DIMENSIONS,
        ),
        (
            "125cc以下のバイク専用。収容台数10台。",
            EMPTY_DIMENSIONS,
        ),
        ("", EMPTY_DIMENSIONS),
        (None, EMPTY_DIMENSIONS),
    ],
)
def test_normalise_dimensions(source_text, expected):
    assert normalise_dimensions(source_text) == expected

from jmpsa.jmpsa_normaliser import normalise_max_cc

NO_MAX_CC = {"max_displacement_cc": None}
@pytest.mark.parametrize(
    ("source_text", "expected"),
    [
        ("排気量125cc以下", {"max_displacement_cc": 125}),
        ("排気量250cc以内", {"max_displacement_cc": 250}),
        ("排気量400ccまで", {"max_displacement_cc": 400}),
        ("排気量 750 cc 以下", {"max_displacement_cc": 750}),
        ("排気量：1000cc以下", {"max_displacement_cc": 1000}),
        ("125cc以下のバイク", {"max_displacement_cc": 125}),
        ("250cc以内の二輪車のみ利用可能", {"max_displacement_cc": 250}),
        ("400ccまで駐車可能です。", {"max_displacement_cc": 400}),
        ("１２５ｃｃ以下", {"max_displacement_cc": 125}),
        ("排気量４００ｃｃまで", {"max_displacement_cc": 400}),
        ("排気量による制限はありません。", NO_MAX_CC),
        ("大型バイクも駐車可能です。", NO_MAX_CC),
        ("125cc以上のバイクのみ利用可能", NO_MAX_CC),
        ("排気量125cc超の車両", NO_MAX_CC),
        ("車室サイズ長さ500cm、幅200cm", NO_MAX_CC),
        ("収容台数125台", NO_MAX_CC),
        ("詳細はリンク先をご確認ください。", NO_MAX_CC),
        ("", NO_MAX_CC),
        (None, NO_MAX_CC),
    ],
)
def test_normalise_max_cc(source_text, expected):
    assert normalise_max_cc(source_text) == expected