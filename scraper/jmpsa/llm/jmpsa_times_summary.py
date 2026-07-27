from ollama import chat
import time
import json

EXAMPLE_TIMES = [
    "平日 8:30～17:30、土曜日 9:00～13:00",
    "月曜日～金曜日 10:00～19:00、土日祝 10:00～17:00",
    "7:00～10:00、16:00～22:00",
    "年中無休 0:00～24:00",
    "営業時間は曜日によって異なります。詳細は現地掲示をご確認ください。"
]

SUMMARY_SCHEMA = {
    "type": "object",
    "properties": {
        "en": {
            "type": "string"
        },
        "jp": {
            "type": "string"
        },
    },
    "required": [
        "en",
        "jp"
    ],
    "additionalProperties": False
}

def get_jmpsa_times_summary(note: str) -> dict:
    start_time = time.perf_counter()
    print(" --- Open Hours | Beginning AI summary ---")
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

    print(note)

    response = chat(
        model="jmpsa-times-summary", 
        messages=messages,
        format=SUMMARY_SCHEMA,
        think=False)
        
    print(response.message.content)

    end_time = time.perf_counter()
    execution_time = end_time - start_time
    print(f" ----- Duration: {execution_time}s -----")
    return json.loads(response.message.content)

"""
for note in EXAMPLE_TIMES:
    get_jmpsa_times_summary(note)
"""
