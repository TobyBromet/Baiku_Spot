import re
import unicodedata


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