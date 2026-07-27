from ollama import chat
import time
import json

example_note = """
■屋根なし
■路面アスファルト舗装
■大型バイク駐車可能
■車室サイズ：長さ230cm、幅100cm
■事前予約が必要です

【注意事項】
夜間は入口ゲートが閉まる場合があります。ご利用前に必ずリンク先をご確認ください。

【近隣施設】
■環七通り　から徒歩2分
■セブンイレブン 杉並和泉店　から徒歩3分
■永福町駅　から徒歩6分

詳細・ご予約は下記HPをご参照ください。
https://example-parking.jp/parking/detail/987654
"""

NOTE_SUMMARY_SCHEMA = {
    "type": "object",
    "properties": {
        "reservation_required": {
            "anyOf": [
                {"type": "boolean"},
                {"type": "null"}
            ]
        },
        "has_covered_parking": {
            "anyOf": [
                {"type": "boolean"},
                {"type": "null"}
            ]
        },
        "has_engine_restrictions": {
            "anyOf": [
                {"type": "boolean"},
                {"type": "null"}
            ]
        },
        "supports_large": {
            "anyOf": [
                {"type": "boolean"},
                {"type": "null"}
            ]
        },
        "dimensions_length_cm": {
            "anyOf": [
                {"type": "integer"},
                {"type": "null"}
            ]
        },
        "dimensions_width_cm": {
            "anyOf": [
                {"type": "integer"},
                {"type": "null"}
            ]
        },
        "notes_en": {
            "type": "array",
            "items": {"type": "string"}
        },
        "notes_jp": {
            "type": "array",
            "items": {"type": "string"}
        },
    },
    "required": [
        "reservation_required",
        "has_covered_parking",
        "has_engine_restrictions",
        "supports_large",
        "dimensions_length_cm",
        "dimensions_width_cm",
        "notes_en",
        "notes_jp",
    ],
    "additionalProperties": False
}

EXAMPLE_INPUT_1 = """
    ■路面コンクリート舗装
    ■大型バイク駐車可能

    【近隣施設】
    ■井の頭通り　から徒歩1分
    ■ファミリーマート 渋谷神山町店　から徒歩1分
    ■代々木公園　から徒歩3分

    HPもあわせてご参照ください。
    https://81989.jp/parking/detail/210263
    """

def get_note_summary(note: str) -> dict:
    start_time = time.perf_counter()
    print(" --- Beginning note summary ---")
    messages = [{
         "role": "user",
         "content": f"""
            Return JSON matching this schema:

            {NOTE_SUMMARY_SCHEMA}

            Now summarise this note:
            {note}
            """,
     }
    ]

    response = chat(
        model="jmpsa-notes-summary", 
        messages=messages,
        format=NOTE_SUMMARY_SCHEMA,
        think=False)

    print(response.message.content)

    end_time = time.perf_counter()
    execution_time = end_time - start_time
    print(f" ----- Duration: {execution_time}s -----")
    return json.loads(response.message.content)

"""
get_note_summary(example_note)
"""