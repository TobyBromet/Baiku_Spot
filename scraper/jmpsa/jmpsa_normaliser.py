import re
import unicodedata
from datetime import date
from urllib.parse import urlsplit

from .llm.jmpsa_closed_days_summary import get_jmpsa_closed_days_summary
from .llm.jmpsa_notes_summary import get_note_summary
from .llm.jmpsa_times_summary import get_jmpsa_times_summary
from .jmpsa_util import timestamp

def normalise_parking_type(text):

    if not text:
        return "unknown"
    elif "時間貸" in text and "月極" in text:
        return "mixed"
    elif "時間貸" in text:
        return "temporary"
    elif "月極" in text:
        return "monthly"
    else:
        return "unknown"

def normalise_capacity(text):
    
    if not text:
        return None

    match = re.search(r"(\d+)\s*台", text)
    if match:
        return int(match.group(1))
    else:
        return None

PHONE_PATTERN = re.compile(
    r"(?<!\d)"
    r"(?:"
        r"0\d{1,4}[-ー－]?\d{1,4}[-ー－]?\d{3,4}"
        r"|0120[-ー－]?\d{3}[-ー－]?\d{3}"
        r"|0570[-ー－]?\d{3}[-ー－]?\d{3}"
    r")"
    r"(?!\d)"
)

def normalise_phone_number(text): 
    if not text:
        return None

    value = unicodedata.normalize("NFKC", text)
    match = PHONE_PATTERN.search(value)

    if not match:
        return None

    phone = match.group()
    phone = re.sub(r"[ー－]", "-", phone)
    phone = phone.replace("-", "")

    if len(phone) < 10 or len(phone) > 11:
        return None

    # Store consistently without hyphens
    return phone

FULL_DAY_PATTERN = re.compile(
    r"(?:"
        r"24\s*時間"
        r"|２４\s*時間"
        r"|終日"
        r"|"
        r"0{1,2}\s*[：:]\s*00"
        r"\s*[～〜〜\-－]\s*"
        r"(?:23\s*[：:]\s*59|24\s*[：:]\s*00)"
        r"|0{1,2}:00\s*(?:～|〜|~|-)\s*(?:23:59|24:00)"
    r")"
)

TIME_RANGE_PATTERN = re.compile(
    r"\d{1,2}\s*:\s*\d{2}\s*[～〜~\-－]\s*(?:翌朝?\s*)?\d{1,2}\s*:\s*\d{2}"
)

COMPLEX_OPENING_HOURS_PATTERN = re.compile(
    r"(?:月|火|水|木|金|土|日)(?:曜日)?|平日|土日|祝日?|休日|翌|休憩|異な"
)

UNKNOWN_OPENING_HOURS_PATTERNS = (
    "記載なし",
    "情報なし",
    "お問い合わせ",
    "不明",
)


def opening_hours_result(raw_text, hours, ai=False, en=None, jp=None):
    return {
        "raw_text": raw_text,
        "hours": hours,
        "ai": ai,
        "en": en,
        "jp": jp,
    }


def normalise_opening_hours(text):
    raw_text = "" if text is None else str(text)
    display_value = raw_text.strip()
    value = unicodedata.normalize("NFKC", display_value)

    if not value or any(pattern in value for pattern in UNKNOWN_OPENING_HOURS_PATTERNS):
        return opening_hours_result(raw_text, "unknown")

    if FULL_DAY_PATTERN.search(value):
        return opening_hours_result(raw_text, "24H")

    time_ranges = TIME_RANGE_PATTERN.findall(value)
    if not time_ranges:
        return opening_hours_result(raw_text, "unknown")

    is_complex = (
        len(time_ranges) > 1
        or bool(COMPLEX_OPENING_HOURS_PATTERN.search(value))
    )
    if not is_complex:
        return opening_hours_result(raw_text, display_value)

    summary = get_jmpsa_times_summary(display_value)
    return opening_hours_result(
        raw_text,
        display_value,
        ai=True,
        en=summary["en"],
        jp=summary["jp"],
    )

UNKNOWN_HOLIDAY_PATTERNS = (
    "記載なし",
    "情報なし",
    "お問い合わせ",
    "不明",
)

NO_HOLIDAY_PATTERNS = (
    "年中無休",
    "定休日なし",
    "休業日なし",
    "無休",
)

HAS_CLOSURE_PATTERNS = [
    # Specific weekdays
    "月曜日",
    "火曜日",
    "水曜日",
    "木曜日",
    "金曜日",
    "土曜日",
    "日曜日",

    # Weekly patterns
    "毎週月曜日",
    "毎週火曜日",
    "毎週水曜日",
    "毎週木曜日",
    "毎週金曜日",
    "毎週土曜日",
    "毎週日曜日",
    "毎週〇曜日",

    # Weekends and public holidays
    "土日",
    "土曜・日曜",
    "土曜日・日曜日",
    "土日祝",
    "土日祝日",
    "祝日",
    "祝祭日",

    # Irregular or seasonal closures
    "不定休",
    "臨時休業",
    "臨時休館",
    "年末年始",
    "年始",
    "年末",
    "夏季休業",
    "お盆休み",

    # Monthly patterns
    "毎月第",
    "第1月曜日",
    "第2月曜日",
    "第3月曜日",
    "第4月曜日",
    "第5月曜日",

    # Explicit closure wording
    "定休日あり",
    "休業日",
    "休館日",
    "休み",
    "休業",
]

URL_CHECK_PATTERN = re.compile(
    r"(?:URL|url|ホームページ|HP|サイト|リンク先|確認)"
)

def normalise_closed_days(text):
    raw_text = "" if text is None else str(text)
    stripped_text = raw_text.strip()

    ai = False
    summary_en = None
    summary_jp = None
    check_url = bool(URL_CHECK_PATTERN.search(stripped_text))

    if not stripped_text:
        holidays = None
        check_url = None
    elif any(pattern in stripped_text for pattern in NO_HOLIDAY_PATTERNS):
        holidays = False
    elif any(pattern in stripped_text for pattern in HAS_CLOSURE_PATTERNS):
        holidays = True
    elif any(pattern in stripped_text for pattern in UNKNOWN_HOLIDAY_PATTERNS):
        holidays = None
    elif "なし" in stripped_text:
        holidays = False
    else:
        holidays = None

    if holidays == True:
        response = get_jmpsa_closed_days_summary(stripped_text)
        summary_en = response["summary_en"]
        summary_jp = response["summary_jp"]
        ai = True

    return {
        "raw_text": raw_text,
        "check_url": check_url,
        "holidays": holidays,
        "ai": ai,
        "en": summary_en,
        "jp": summary_jp
    }

DIMENSION_LABELS = {
    "max_length": (
        r"車室(?:サイズ)?(?:の)?長さ",
        r"全長",
        r"長さ",
        r"奥行き",
        r"奥行",
    ),
    "max_width": (
        r"車室(?:サイズ)?(?:の)?幅",
        r"全幅",
        r"車幅",
        r"横幅",
        r"幅",
    ),
    "max_height": (
        r"高さ",
        r"全高",
        r"車高",
    ),
}

def extract_dimension(text, labels):
    label_pattern = "|".join(labels)

    pattern = rf"""
        (?:{label_pattern})
        \s*
        (?:制限|上限|最大)?
        \s*
        (?:[:：=＝は])?
        \s*
        (?:約)?
        \s*
        (?P<number>\d+(?:[.,]\d+)?)
        \s*
        (?P<unit>mm|cm|m|ミリ(?:メートル)?|センチ(?:メートル)?|メートル)
        \s*
        (?:以下|以内|まで)?
    """

    match = re.search(pattern, text, flags=re.IGNORECASE | re.VERBOSE)

    if not match:
        return None

    number = float(match.group("number").replace(",", ""))
    unit = match.group("unit").lower()

    if unit in {"mm", "ミリ", "ミリメートル"}:
        number /= 10
    elif unit in {"m", "メートル"}:
        number *= 100

    return int(number) if number.is_integer() else number

def normalise_dimensions(text):
    result = {
        "max_length": None,
        "max_width": None,
        "max_height": None,
    }

    if not text:
        return result

    text = unicodedata.normalize("NFKC", text)

    for field, labels in DIMENSION_LABELS.items():
        result[field] = extract_dimension(text, labels)

    return result

DISPLACEMENT_PATTERNS = [
    r"排気量\s*[:：]?\s*(\d+)\s*cc\s*(?:以下|以内|まで)",
    r"(\d+)\s*cc\s*(?:以下|以内|まで)",
]

def normalise_max_cc(text):
    result = {"max_displacement_cc": None}

    if not text:
        return result

    text = unicodedata.normalize("NFKC", text)

    for pattern in DISPLACEMENT_PATTERNS:
        match = re.search(pattern, text, flags=re.IGNORECASE)

        if match:
            max_cc = int(match.group(1))
            result["max_displacement_cc"] = max_cc
            return result

    return result

normalise_max_displacement = normalise_max_cc

# Extract Price Information funtions below.

TIME_WINDOW_PATTERN = re.compile(
    r"(?P<start>\d{1,2}:\d{2})\s*[〜～~\-]\s*"
    r"(?P<end>\d{1,2}:\d{2})"
)

DAY_TYPE_PATTERN = re.compile(
    r"(?P<label>土日祝|平日|土日|祝日|休日|全日|終日)"
)

PERIOD_LABEL_PATTERN = re.compile(
    r"(?P<label>昼間|日中|夜間|深夜)"
)

BASE_RATE_PATTERN = re.compile(
    r"(?P<duration>\d+)\s*"
    r"(?P<unit>分|時間|h)\s*"
    r"(?P<price>[\d,]+)\s*円",
    flags=re.IGNORECASE,
)

PRICE_PER_DURATION_PATTERN = re.compile(
    r"(?P<price>[\d,]+)\s*円\s*/\s*"
    r"(?P<duration>\d+)\s*"
    r"(?P<unit>分|時間|h)",
    flags=re.IGNORECASE,
)

MAXIMUM_PATTERN = re.compile(
    r"(?P<period>当日|\d+\s*(?:分|時間|日間?))?\s*"
    r"最大(?:料金)?\s*"
    r"(?P<price>[\d,]+)\s*円"
)

LONG_TERM_PATTERN = re.compile(
    r"(?P<duration>\d+)\s*日間?\s*"
    r"(?P<price>[\d,]+)\s*円"
)

DAY_TYPES = {
    "平日": "weekday",
    "土日": "weekend",
    "土日祝": "weekend_holiday",
    "祝日": "holiday",
    "休日": "holiday",
    "全日": "all",
    "終日": "all",
}

PERIOD_LABELS = {
    "昼間": "daytime",
    "日中": "daytime",
    "夜間": "nighttime",
    "深夜": "nighttime",
}

def normalise_price_number(value):
    return int(value.replace(",", ""))


def duration_to_minutes(duration, unit):
    duration = int(duration)
    unit = unit.lower()

    if unit == "分":
        return duration

    if unit in {"時間", "h"}:
        return duration * 60

    return None


def normalise_time(value):
    hour, minute = value.split(":")
    return f"{int(hour):02d}:{minute}"


def find_latest_context(pattern, text, position):
    matches = [
        match
        for match in pattern.finditer(text)
        if match.end() <= position
    ]

    return matches[-1] if matches else None

def get_price_context(text, position):
    time_match = find_latest_context(TIME_WINDOW_PATTERN, text, position)
    day_match = find_latest_context(DAY_TYPE_PATTERN, text, position)
    period_match = find_latest_context(PERIOD_LABEL_PATTERN, text, position)

    return {
        "day_type": DAY_TYPES.get(day_match.group("label")) if day_match else "all",
        "period_label": PERIOD_LABELS.get(period_match.group("label")) if period_match else None,
        "start_time": normalise_time(time_match.group("start")) if time_match else None,
        "end_time": normalise_time(time_match.group("end")) if time_match else None,
    }

def normalise_price(value):
    result = {
        "base_rates": [],
        "maximum_rates": [],
        "long_term_rates": [],
        "raw_price_text": value,
    }

    if not value:
        return result

    text = unicodedata.normalize("NFKC", value)

    for match in BASE_RATE_PATTERN.finditer(text):
        context = get_price_context(text, match.start())

        result["base_rates"].append({
            "price_yen": normalise_price_number(match.group("price")),
            "duration_minutes": duration_to_minutes(
                match.group("duration"),
                match.group("unit"),
            ),
            **context,
        })

    for match in PRICE_PER_DURATION_PATTERN.finditer(text):
        context = get_price_context(text, match.start())

        result["base_rates"].append({
            "price_yen": normalise_price_number(match.group("price")),
            "duration_minutes": duration_to_minutes(
                match.group("duration"),
                match.group("unit"),
            ),
            **context,
        })

    for match in MAXIMUM_PATTERN.finditer(text):
        context = get_price_context(text, match.start())
        period = match.group("period")

        period_type = "unspecified"
        duration_minutes = None

        if period == "当日":
            period_type = "calendar_day"
        elif period:
            period_type = "rolling"

            duration_match = re.match(
                r"(?P<duration>\d+)\s*(?P<unit>分|時間|日間?)",
                period,
            )

            duration = int(duration_match.group("duration"))
            unit = duration_match.group("unit")

            if unit == "分":
                duration_minutes = duration
            elif unit == "時間":
                duration_minutes = duration * 60
            else:
                duration_minutes = duration * 1440

        result["maximum_rates"].append({
            "price_yen": normalise_price_number(match.group("price")),
            "period_type": period_type,
            "duration_minutes": duration_minutes,
            **context,
        })

    maximum_spans = [match.span() for match in MAXIMUM_PATTERN.finditer(text)]

    for match in LONG_TERM_PATTERN.finditer(text):
        is_maximum = any(
            match.start() >= start and match.end() <= end
            for start, end in maximum_spans
        )

        if is_maximum:
            continue

        context = get_price_context(text, match.start())

        result["long_term_rates"].append({
            "price_yen": normalise_price_number(match.group("price")),
            "duration_days": int(match.group("duration")),
            **context,
        })

    return result

JAPANESE_DATE_PATTERN = re.compile(
    r"(?P<year>\d{4})\s*年\s*"
    r"(?P<month>\d{1,2})\s*月\s*"
    r"(?P<day>\d{1,2})\s*日"
)

def normalise_japanese_date(value):
    if not value:
        return None

    text = unicodedata.normalize("NFKC", str(value)).strip()
    match = JAPANESE_DATE_PATTERN.search(text)

    if not match:
        return None

    try:
        parsed_date = date(
            year=int(match.group("year")),
            month=int(match.group("month")),
            day=int(match.group("day")),
        )
    except ValueError:
        return None

    return parsed_date.isoformat()


URL_PATTERN = re.compile(r"https?://[^\s\"'<>]+", flags=re.IGNORECASE)
URL_TRAILING_PUNCTUATION = ".,;:!?、。)]}）］｝」』】〉》"


def extract_provider_url(data):
    """Return the first external provider URL found in parsed detail data."""

    def text_values(value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, dict):
            for nested_value in value.values():
                yield from text_values(nested_value)
        elif isinstance(value, (list, tuple)):
            for nested_value in value:
                yield from text_values(nested_value)

    for text in text_values(data):
        normalised_text = unicodedata.normalize("NFKC", text)

        for match in URL_PATTERN.finditer(normalised_text):
            url = match.group().rstrip(URL_TRAILING_PUNCTUATION)
            hostname = (urlsplit(url).hostname or "").lower()

            if hostname and not (
                hostname == "jmpsa.or.jp"
                or hostname.endswith(".jmpsa.or.jp")
            ):
                return url

    return None


def normalise_jmpsa_data(data):
    """
    Normalise one parsed JMPSA detail record.

    Each field is processed independently. If one normaliser fails, the
    original text is preserved, a safe fallback is returned, and the error
    is recorded under `errors`.
    """

    if not isinstance(data, dict):
        raise TypeError("JMPSA detail data must be a dictionary")

    errors = {}

    def raw_text(value):
        return "" if value is None else str(value)

    def safe_call(field_name, function, value, fallback):
        try:
            return function(value), True
        except Exception as error:
            errors[field_name] = {
                "type": type(error).__name__,
                "message": str(error),
            }
            return fallback, False

    parking_type_raw = data.get("parking_type_raw")
    capacity_raw = data.get("capacity_text")
    phone_raw = data.get("phone_number")
    closed_days_raw = data.get("closed_days_text")
    opening_hours_raw = data.get("opening_hours_text")
    price_raw = data.get("hourly_price_text")
    restrictions_raw = data.get("vehicle_restrictions_text")
    notes_raw = data.get("notes")
    source_updated_raw = data.get("source_last_updated_text")


    parking_type, _ = safe_call(
        "parking_type",
        normalise_parking_type,
        parking_type_raw,
        "unknown",
    )

    capacity, _ = safe_call(
        "capacity",
        normalise_capacity,
        capacity_raw,
        None,
    )

    phone_number, _ = safe_call(
        "phone_number",
        normalise_phone_number,
        phone_raw,
        None,
    )

    closed_days, _ = safe_call(
        "closed_days",
        normalise_closed_days,
        closed_days_raw,
        {
            "raw_text": raw_text(closed_days_raw),
            "check_url": None,
            "holidays": None,
            "ai": False,
            "en": None,
            "jp": None,
        },
    )

    opening_hours, _ = safe_call(
        "opening_hours",
        normalise_opening_hours,
        opening_hours_raw,
        {
            "raw_text": raw_text(opening_hours_raw),
            "hours": "unknown",
            "ai": False,
            "en": None,
            "jp": None,
        },
    )

    prices, _ = safe_call(
        "prices",
        normalise_price,
        price_raw,
        {
            "raw_price_text": price_raw,
            "base_rates": [],
            "maximum_rates": [],
            "long_term_rates": [],
        },
    )

    dimensions, _ = safe_call(
        "dimensions",
        normalise_dimensions,
        restrictions_raw,
        {
            "max_length": None,
            "max_width": None,
            "max_height": None,
        },
    )

    max_displacement, _ = safe_call(
        "max_displacement",
        normalise_max_cc,
        restrictions_raw,
        {
            "max_displacement_cc": None,
        },
    )

    source_updated, _ = safe_call(
        "source_last_updated",
        normalise_japanese_date,
        source_updated_raw,
        None,
    )

    provider_url, _ = safe_call(
        "provider_url",
        extract_provider_url,
        data,
        None,
    )

    notes_fallback = {
        "reservation_required": None,
        "has_covered_parking": None,
        "has_engine_restrictions": None,
        "supports_large": None,
        "dimensions_length_cm": None,
        "dimensions_width_cm": None,
        "notes_en": [],
        "notes_jp": [],
    }

    notes_summary, notes_succeeded = safe_call(
        "notes",
        get_note_summary,
        raw_text(notes_raw),
        notes_fallback,
    )

    return {
        "address": data.get("address"),
        "parking_type": {
            "raw_text": raw_text(parking_type_raw),
            "value": parking_type,
        },
        "capacity": {
            "raw_text": raw_text(capacity_raw),
            "value": capacity,
        },
        "phone_number": phone_number,
        "closed_days": closed_days,
        "opening_hours": opening_hours,
        "prices": prices,
        "vehicle_restrictions": {
            "raw_text": raw_text(restrictions_raw),
            "dimensions": dimensions,
            "max_displacement": max_displacement,
        },
        "notes": {
            "raw_text": raw_text(notes_raw),
            "ai": notes_succeeded and bool(raw_text(notes_raw).strip()),
            **notes_summary,
        },
        "operator": {
            "raw_text": raw_text(data.get("operator_name")),
            "name": data.get("operator_name"),
        },
        "location": {
            "latitude": data.get("latitude"),
            "longitude": data.get("longitude"),
        },
        "source": {
            "provider_url": provider_url,
            "last_updated": {
                "raw_text": raw_text(source_updated_raw),
                "value": source_updated,
            },
        },
        "errors": errors,
    }


def normalise_parsed_details(parsed_details):
    """Normalise freshly parsed JMPSA detail records for cache storage.

    The parser's identifying and provenance fields stay at the top level.
    Only ``detail_data`` is passed to the field-level normaliser.
    """

    normalised_records = []

    for record in parsed_details:
        normalised_records.append({
            "name": record["name"],
            "area_id": record["area_id"],
            "detail_id": record["detail_id"],
            "source_url": record["source_url"],
            "fetched_at": record["fetched_at"],
            "parsed_at": record["parsed_at"],
            "normalised_at": timestamp(),
            "normalised_data": normalise_jmpsa_data(record["detail_data"]),
        })

    return {
        "data": normalised_records,
        "manifest_update": {
            "counts": {
                "details_normalised": len(normalised_records),
            },
        },
    }

detail_data = {
      "address": "東京都杉並区成田東5丁目7-9",
      "phone_number": "0570-027-109　受付時間9:30～18:00",
      "parking_type_raw": "時間貸",
      "closed_days_text": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "opening_hours_text": "00:00～23:59",
      "hourly_price_text": "15分80円 当日最大800円",
      "capacity_text": "1台",
      "vehicle_restrictions_text": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "notes": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/6dc6591c7575fbbabdebb118cd67bdc0?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "operator_name": "akippa株式会社",
      "source_last_updated_text": "2025年1月8日"
}

"""
TEST Function below
"""

if __name__ == "__main__":
    print(normalise_jmpsa_data(detail_data))

example_dict = {
    "address": {
        "jp": "東京都杉並区成田東5丁目7",
        "en": "Tokyo, Shibuya City, .... "
    },

    "parking_type": "temporary",

    "closed_days": {
        "raw_text": "なし（詳細は備考のURLのリンク先をご確認ください）",
        "check_url": True,
        "holidays": False, 
        "ai": True,
        "en": "AI powered summary",
        "jp": "AI powered summary"
        
    },

    "opening_hours": {
        "raw_text": "00:00～23:59",
        "confidence": 84,
        "ai": True, 
        "eng": "Open 24H", #Basically we can hard lock it to either 24H, or some other fixed date format. 
        "jp": "24時間"
    },

    "price": {
        "raw_text": "15分80円 当日最大800円",
        "ai": True,
        "confidence": 84,
        "rules": [{
            "amount": 80,
            "unit": "JPY",
            "duration_minutes": 15,
            "time_window": "09:00 - 17:00",
            "label": "base_rate"
        },
        {
            "amount": 800,
            "unit": "JPY",
            "duration": "same_day",
            "label": "daily_max"
        }],
        "notes_en": "Offers free parking for first 30m",
        "notes_jp": "Same as above but in Japanese."
    },

    "capacity": 1,

    "restrictions": {
        "raw_text": "排気量による制限はありません。詳細はリンク先をご確認ください。",
        "max_length": "180",
        "max_width": "120",
        "max_height": "800",
        "max_cc": "400",
    },

    "notes": {
        "raw_text": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/6dc6591c7575fbbabdebb118cd67bdc0?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
        "ai": True,
        "confidence": 84,
        "en": "AI powered summary",
        "jp": "AI powered summary"
    },

    "operator_name": "akippa株式会社",

}
