import re
import unicodedata
from llm.jmpsa_closed_days_summary import get_jmpsa_closed_days_summary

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

def normalise_opening_hours(text):
    if not text:
        return "unknown"
    
    value = unicodedata.normalize("NFKC", text).strip()
    match = FULL_DAY_PATTERN.search(value)

    if not match:
        if not any(char.isdigit() for char in text):
            return "unknown"
        else:
            return text
    else:
        return "24H"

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
}

example_dict = {
    "address": {
        "jp": "東京都杉並区成田東5丁目7",
        "en": "Tokyo, Shibuya City, .... "
    },

    "parking_type": "weekly",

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
        "en": "AI powered text summary",
        "jp": "AI powered summary"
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

