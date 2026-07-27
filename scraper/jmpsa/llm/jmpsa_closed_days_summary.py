from ollama import chat
import time
import json

example_notes = [
    "定休日なし。ただし年末年始（12月31日～1月3日）は休業となります。",
    "毎月第2・第4火曜日（祝日の場合は翌平日）、臨時休業あり。詳細はホームページをご確認ください。",
    "施設休館日に準じます。イベント開催日・メンテナンス日は営業する場合があります。詳細は管理会社へお問い合わせください。"
]

SUMMARY_SCHEMA = {
    "type": "object",
    "properties": {
        "summary_en": {
            "type": "string"
        },
        "summary_jp": {
            "type": "string"
        },
    },
    "required": [
        "summary_en",
        "summary_jp"
    ],
    "additionalProperties": False
}

def get_jmpsa_closed_days_summary(note: str) -> dict:
    start_time = time.perf_counter()
    print(" --- Beginning AI summary ---")
    messages = [{
         "role": "user",
         "content": f"""
            Return JSON matching this schema:

            {SUMMARY_SCHEMA}

            Now summarise this note:
            {note}
            """,
     }
    ]

    response = chat(
        model="jmpsa-closed-days-summary", 
        messages=messages,
        format=SUMMARY_SCHEMA,
        think=False)

    print(response.message.content)

    end_time = time.perf_counter()
    execution_time = end_time - start_time
    print(f" ----- Duration: {execution_time}s -----")
    return json.loads(response.message.content)

"""
for note in example_notes:
    get_jmpsa_closed_days_summary(note)
"""