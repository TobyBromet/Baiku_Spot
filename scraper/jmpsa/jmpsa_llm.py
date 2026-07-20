from ollama import chat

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
        "en": {
            "type": "array",
            "items": {"type": "string"},
        },
        "jp": {
            "type": "array",
            "items": {"type": "string"},
        }
    },
    "required": ["en", "jp"],
    "additionalProperties": False,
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

EXAMPLE_OUTPUT_1 = {
    "en": [
        "Concrete paved surface.",
        "Large motorcycles can park here.",
    ],
    "jp": [
        "路面はコンクリート舗装です。",
        "大型バイク駐車可能です。",
    ],
}

EXAMPLE_INPUT_2 = """
    ▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。
    https://www.akippa.com/parking/6dc6591c7575fbbabdebb118cd67bdc0?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa

    排気量による制限はありません。
    詳細はリンク先をご確認ください。
    """

EXAMPLE_OUTPUT_2 = {
    "en": [
        "Reservation required through akippa.",
        "No engine restrictions.",
    ],
    "jp": [
        "akippaでの予約が必要です。",
        "排気量による制限はありません。",
    ],
}

def get_note_summary(note: str) -> dict:
    messages = [{
         "role": "user",
         "content": f"""
            Return JSON matching this schema:

            {NOTE_SUMMARY_SCHEMA}

            Examples:
            {EXAMPLE_INPUT_1}
            {EXAMPLE_OUTPUT_1}
            ---
            {EXAMPLE_INPUT_2}
            {EXAMPLE_OUTPUT_2}
            ...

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
    # return json.loads(response.message.content)

get_note_summary(example_note)