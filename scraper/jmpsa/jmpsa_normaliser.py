import re
import unicodedata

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
        "holidays": False, 
        "ai": True,
        "confidence": 84,
        "dates": [],
        "eng": "AI powered summary",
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
        "confidence": 84,
        "ai": True, 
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

