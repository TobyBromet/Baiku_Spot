from ollama import chat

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

EXAMPLE_OUPUT_1 = {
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
        model="qwen3.5:9b", 
        messages=messages,
        format=NOTE_SUMMARY_SCHEMA,
        think=False)

    print(response)
    return json.loads(response.message.content)