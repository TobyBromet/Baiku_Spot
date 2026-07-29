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

@pytest.fixture
def mock_opening_hours_summary(monkeypatch):
    calls = []

    def fake_summary(text):
        calls.append(text)
        return {"en": f"English summary for: {text}", "jp": f"日本語要約：{text}"}

    monkeypatch.setattr(jmpsa_normaliser, "get_jmpsa_times_summary", fake_summary)
    return calls


@pytest.mark.parametrize(
    ("raw_value", "expected_hours", "expected_ai", "expected_llm_input"),
    [
        ("24時間", "24H", False, None),
        ("00:00～23:59", "24H", False, None),
        ("0：00～24：00", "24H", False, None),
        ("9:00～18:00", "9:00～18:00", False, None),
        ("", "unknown", False, None),
        (None, "unknown", False, None),
        ("不明", "unknown", False, None),
        ("平日 9:00～18:00", "平日 9:00～18:00", True, "平日 9:00～18:00"),
        ("18:00～翌朝9:00", "18:00～翌朝9:00", True, "18:00～翌朝9:00"),
        ("9:00～12:00、13:00～18:00", "9:00～12:00、13:00～18:00", True, "9:00～12:00、13:00～18:00"),
    ],
)
def test_normalise_opening_hours(
    raw_value,
    expected_hours,
    expected_ai,
    expected_llm_input,
    mock_opening_hours_summary,
):
    result = jmpsa_normaliser.normalise_opening_hours(raw_value)

    assert result["raw_text"] == ("" if raw_value is None else raw_value)
    assert result["hours"] == expected_hours
    assert result["ai"] is expected_ai

    if expected_ai:
        assert result["en"] == f"English summary for: {expected_llm_input}"
        assert result["jp"] == f"日本語要約：{expected_llm_input}"
        assert mock_opening_hours_summary == [expected_llm_input]
    else:
        assert result["en"] is None
        assert result["jp"] is None
        assert mock_opening_hours_summary == []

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


@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        ("2024年1月10日", "2024-01-10"),
        ("２０２６年７月２８日", "2026-07-28"),
        ("最終更新日：2025年12月3日", "2025-12-03"),
        ("2024年2月30日", None),
        ("記載なし", None),
        ("", None),
        (None, None),
    ],
)
def test_normalise_japanese_date(raw_value, expected):
    assert jmpsa_normaliser.normalise_japanese_date(raw_value) == expected


@pytest.mark.parametrize(
    ("detail_data", "expected"),
    [
        (
            {
                "notes": (
                    "ご予約ください。"
                    "https://www.akippa.com/parking/example"
                    "?utm_source=jmpsa&utm_medium=referral"
                ),
            },
            (
                "https://www.akippa.com/parking/example"
                "?utm_source=jmpsa&utm_medium=referral"
            ),
        ),
        (
            {
                "vehicle_restrictions_text": (
                    "詳細：https://toku-p.earth-car.com/parking-detail/310012347。"
                ),
            },
            "https://toku-p.earth-car.com/parking-detail/310012347",
        ),
        (
            {
                "other_detail_section": {
                    "links": ["https://paraca.biz/parking/detail/2495"],
                },
            },
            "https://paraca.biz/parking/detail/2495",
        ),
        (
            {
                "notes": (
                    "JMPSA: https://www.jmpsa.or.jp/society/parking/area13/p-1.html "
                    "Provider: https://provider.example/parking/1"
                ),
            },
            "https://provider.example/parking/1",
        ),
        ({"notes": "URLの記載はありません"}, None),
        ({"notes": None}, None),
    ],
)
def test_extract_provider_url(detail_data, expected):
    assert jmpsa_normaliser.extract_provider_url(detail_data) == expected


def test_normalise_jmpsa_data_includes_normalised_source_date(monkeypatch):
    monkeypatch.setattr(
        jmpsa_normaliser,
        "get_note_summary",
        lambda text: {"notes_en": [], "notes_jp": []},
    )

    result = jmpsa_normaliser.normalise_jmpsa_data({
        "source_last_updated_text": "2024年1月10日",
    })

    assert result["source"]["last_updated"] == {
        "raw_text": "2024年1月10日",
        "value": "2024-01-10",
    }
    assert "source_last_updated" not in result["errors"]


def test_normalise_jmpsa_data_includes_provider_url(monkeypatch):
    monkeypatch.setattr(
        jmpsa_normaliser,
        "get_note_summary",
        lambda text: {"notes_en": [], "notes_jp": []},
    )

    result = jmpsa_normaliser.normalise_jmpsa_data({
        "notes": (
            "ご利用の際は下記サイトをご確認ください。"
            "https://paraca.biz/parking/detail/2495"
        ),
    })

    assert result["source"]["provider_url"] == (
        "https://paraca.biz/parking/detail/2495"
    )
    assert "provider_url" not in result["errors"]


def test_normalise_jmpsa_data_allows_missing_optional_fields(monkeypatch):
    monkeypatch.setattr(
        jmpsa_normaliser,
        "get_note_summary",
        lambda text: {"notes_en": [], "notes_jp": []},
    )

    result = jmpsa_normaliser.normalise_jmpsa_data({"address": "東京都杉並区"})

    assert result["address"] == "東京都杉並区"
    assert result["phone_number"] is None
    assert result["opening_hours"]["hours"] == "unknown"
    assert result["notes"] == {
        "raw_text": "",
        "ai": False,
        "notes_en": [],
        "notes_jp": [],
    }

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

from jmpsa.jmpsa_normaliser import normalise_price

def context(day_type="all", period_label=None, start_time=None, end_time=None):
    return {
        "day_type": day_type,
        "period_label": period_label,
        "start_time": start_time,
        "end_time": end_time,
    }


def base(price, minutes, **kwargs):
    return {
        "price_yen": price,
        "duration_minutes": minutes,
        **context(**kwargs),
    }


def maximum(price, period_type="unspecified", minutes=None, **kwargs):
    return {
        "price_yen": price,
        "period_type": period_type,
        "duration_minutes": minutes,
        **context(**kwargs),
    }


def long_term(price, days, **kwargs):
    return {
        "price_yen": price,
        "duration_days": days,
        **context(**kwargs),
    }


@pytest.mark.parametrize(
    ("source_text", "expected_base", "expected_maximums", "expected_long_term"),
    [
        (
            "9:30〜18:00：平日500円/9h",
            [base(500, 540, day_type="weekday", start_time="09:30", end_time="18:00")],
            [],
            [],
        ),
        (
            "15分40円 当日最大500円",
            [base(40, 15)],
            [maximum(500, "calendar_day")],
            [],
        ),
        (
            "0:00〜24:00：平日700円/24h",
            [base(700, 1440, day_type="weekday", start_time="00:00", end_time="24:00")],
            [],
            [],
        ),
        (
            "15分40円 当日最大400円",
            [base(40, 15)],
            [maximum(400, "calendar_day")],
            [],
        ),
        (
            "終日 60分110円 24時間最大330円 30日間 4,400円",
            [base(110, 60)],
            [maximum(330, "rolling", 1440)],
            [long_term(4400, 30)],
        ),
        (
            "15分90円 当日最大900円",
            [base(90, 15)],
            [maximum(900, "calendar_day")],
            [],
        ),
        (
            "8:00～20:00 昼間最大800円 20:00～8:00 夜間最大300円",
            [],
            [
                maximum(800, period_label="daytime", start_time="08:00", end_time="20:00"),
                maximum(300, period_label="nighttime", start_time="20:00", end_time="08:00"),
            ],
            [],
        ),
        (
            "8:00～20:00 昼間30分200円 最大1,000円",
            [base(200, 30, period_label="daytime", start_time="08:00", end_time="20:00")],
            [maximum(1000, period_label="daytime", start_time="08:00", end_time="20:00")],
            [],
        ),
        (
            "20:00～8:00 夜間60分100円 最大500円",
            [base(100, 60, period_label="nighttime", start_time="20:00", end_time="08:00")],
            [maximum(500, period_label="nighttime", start_time="20:00", end_time="08:00")],
            [],
        ),
        (
            "平日 30分200円 当日最大1,200円",
            [base(200, 30, day_type="weekday")],
            [maximum(1200, "calendar_day", day_type="weekday")],
            [],
        ),
        (
            "土日祝 30分300円 当日最大1,500円",
            [base(300, 30, day_type="weekend_holiday")],
            [maximum(1500, "calendar_day", day_type="weekend_holiday")],
            [],
        ),
        (
            "全日 1時間300円",
            [base(300, 60)],
            [],
            [],
        ),
        (
            "終日 300円/2h",
            [base(300, 120)],
            [],
            [],
        ),
        (
            "24時間最大1,000円",
            [],
            [maximum(1000, "rolling", 1440)],
            [],
        ),
        (
            "48時間最大1,800円",
            [],
            [maximum(1800, "rolling", 2880)],
            [],
        ),
        (
            "30日最大10,000円",
            [],
            [maximum(10000, "rolling", 43200)],
            [],
        ),
        (
            "30日間 4,400円",
            [],
            [],
            [long_term(4400, 30)],
        ),
        (
            "１５分４０円　当日最大５００円",
            [base(40, 15)],
            [maximum(500, "calendar_day")],
            [],
        ),
        (
            "",
            [],
            [],
            [],
        ),
        (
            None,
            [],
            [],
            [],
        ),
    ],
)
def test_normalise_price(
    source_text,
    expected_base,
    expected_maximums,
    expected_long_term,
):
    result = normalise_price(source_text)

    assert result["base_rates"] == expected_base
    assert result["maximum_rates"] == expected_maximums
    assert result["long_term_rates"] == expected_long_term
    assert result["raw_price_text"] == source_text
