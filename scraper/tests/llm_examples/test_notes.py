"""

Worked for 24s
A few corrections are necessary before testing:

notes_en and notes_jp must be arrays if you want to test their lengths.

Treat null as “not stated or genuinely unclear,” not as false.

Structured facts should not be repeated in notes_en or notes_jp.

Here are 20 fixtures as a Python list:

"""

NOTE_SUMMARY_TEST_CASES = [
    {
        "name": "large-bike-uncovered-reservation-required",
        "input": """
大型バイク駐車可能
アスファルト舗装
屋根なし
事前予約が必要です
車室サイズ：長さ230cm、幅100cm
""".strip(),
        "expected": {
            "reservation_required": True,
            "has_covered_parking": False,
            "has_engine_restrictions": False,
            "supports_large": True,
            "dimensions_length_cm": 230,
            "dimensions_width_cm": 100,
            "notes_en": [
                "Asphalt-paved surface."
            ],
            "notes_jp": [
                "アスファルト舗装です。"
            ],
        },
    },
    {
        "name": "large-bike-covered-no-reservation",
        "input": """
予約不要でご利用いただけます。
屋根付き駐車場です。
大型自動二輪車も駐車できます。
車室の大きさは長さ250cm、幅110cmです。
""".strip(),
        "expected": {
            "reservation_required": False,
            "has_covered_parking": True,
            "has_engine_restrictions": False,
            "supports_large": True,
            "dimensions_length_cm": 250,
            "dimensions_width_cm": 110,
            "notes_en": [],
            "notes_jp": [],
        },
    },
    {
        "name": "mopeds-only-uncovered",
        "input": """
原付専用駐車場です。
125ccを超える車両は利用できません。
屋根はありません。
""".strip(),
        "expected": {
            "reservation_required": None,
            "has_covered_parking": False,
            "has_engine_restrictions": True,
            "supports_large": False,
            "dimensions_length_cm": None,
            "dimensions_width_cm": None,
            "notes_en": [],
            "notes_jp": [],
        },
    },
    {
        "name": "large-bike-no-engine-restrictions",
        "input": """
排気量による制限はありません。
大型バイク利用可能。
予約は必要ありません。
""".strip(),
        "expected": {
            "reservation_required": False,
            "has_covered_parking": None,
            "has_engine_restrictions": False,
            "supports_large": True,
            "dimensions_length_cm": None,
            "dimensions_width_cm": None,
            "notes_en": [],
            "notes_jp": [],
        },
    },
    {
        "name": "up-to-125cc-reservation-required",
        "input": """
125cc以下のバイクのみ利用可能です。
完全予約制です。
車室幅90cm。
""".strip(),
        "expected": {
            "reservation_required": True,
            "has_covered_parking": None,
            "has_engine_restrictions": True,
            "supports_large": False,
            "dimensions_length_cm": None,
            "dimensions_width_cm": 90,
            "notes_en": [],
            "notes_jp": [],
        },
    },
    {
        "name": "unknown-bike-details-with-amenities",
        "input": """
バイク駐車場
24時間利用可能
防犯カメラを設置しています。
夜間は照明があります。
""".strip(),
        "expected": {
            "reservation_required": None,
            "has_covered_parking": None,
            "has_engine_restrictions": None,
            "supports_large": None,
            "dimensions_length_cm": None,
            "dimensions_width_cm": None,
            "notes_en": [
                "Open 24 hours.",
                "Security cameras are installed.",
                "Lighting is available at night."
            ],
            "notes_jp": [
                "24時間利用可能です。",
                "防犯カメラが設置されています。",
                "夜間照明があります。"
            ],
        },
    },
    {
        "name": "large-bike-indoor-metre-dimensions",
        "input": """
中型・大型バイク駐車可。
屋内駐車場のため雨に濡れません。
全長2.4m、全幅1.05mまで。
""".strip(),
        "expected": {
            "reservation_required": None,
            "has_covered_parking": True,
            "has_engine_restrictions": False,
            "supports_large": True,
            "dimensions_length_cm": 240,
            "dimensions_width_cm": 105,
            "notes_en": [],
            "notes_jp": [],
        },
    },
    {
        "name": "up-to-50cc-gravel-surface",
        "input": """
50cc以下の原動機付自転車に限ります。
予約不要。
屋外スペースです。
砂利敷きのため、足元にご注意ください。
""".strip(),
        "expected": {
            "reservation_required": False,
            "has_covered_parking": False,
            "has_engine_restrictions": True,
            "supports_large": False,
            "dimensions_length_cm": None,
            "dimensions_width_cm": None,
            "notes_en": [
                "The parking surface is gravel; riders should watch their footing."
            ],
            "notes_jp": [
                "砂利敷きのため、足元に注意が必要です。"
            ],
        },
    },
    {
        "name": "akippa-reservation-vehicle-type-unknown",
        "input": """
事前にakippaから予約してください。
対応車種については予約サイトをご確認ください。
車室：長さ200cm × 幅85cm
""".strip(),
        "expected": {
            "reservation_required": True,
            "has_covered_parking": None,
            "has_engine_restrictions": None,
            "supports_large": None,
            "dimensions_length_cm": 200,
            "dimensions_width_cm": 85,
            "notes_en": [
                "Check the reservation website for supported vehicle types."
            ],
            "notes_jp": [
                "対応車種は予約サイトで確認が必要です。"
            ],
        },
    },
    {
        "name": "first-come-large-bike-steep-entrance",
        "input": """
予約できません。空いている車室をご利用ください。
排気量制限なし。
大型車も駐車可能です。
入口に急な坂があります。
""".strip(),
        "expected": {
            "reservation_required": False,
            "has_covered_parking": None,
            "has_engine_restrictions": False,
            "supports_large": True,
            "dimensions_length_cm": None,
            "dimensions_width_cm": None,
            "notes_en": [
                "Parking is available on a first-come, first-served basis.",
                "There is a steep slope at the entrance."
            ],
            "notes_jp": [
                "空いている車室を先着順で利用します。",
                "入口に急な坂があります。"
            ],
        },
    },
    {
        "name": "large-bike-prohibited-covered",
        "input": """
大型二輪は駐車できません。
125cc以下のみ。
屋根付き。
車室長180cm、車室幅80cm。
""".strip(),
        "expected": {
            "reservation_required": None,
            "has_covered_parking": True,
            "has_engine_restrictions": True,
            "supports_large": False,
            "dimensions_length_cm": 180,
            "dimensions_width_cm": 80,
            "notes_en": [],
            "notes_jp": [],
        },
    },
    {
        "name": "large-bike-size-dependent-uncovered",
        "input": """
大型バイク可。ただし車両サイズによっては利用できない場合があります。
最大長さ220cm、最大幅95cm。
屋外です。
""".strip(),
        "expected": {
            "reservation_required": None,
            "has_covered_parking": False,
            "has_engine_restrictions": False,
            "supports_large": True,
            "dimensions_length_cm": 220,
            "dimensions_width_cm": 95,
            "notes_en": [
                "Some motorcycles may not fit depending on their overall size."
            ],
            "notes_jp": [
                "車両サイズによっては利用できない場合があります。"
            ],
        },
    },
    {
        "name": "advance-contact-underground-key-collection",
        "input": """
利用には管理会社への事前連絡が必要です。
排気量の制限はありません。
地下駐車場です。
管理人から鍵を受け取ってください。
""".strip(),
        "expected": {
            "reservation_required": True,
            "has_covered_parking": True,
            "has_engine_restrictions": False,
            "supports_large": True,
            "dimensions_length_cm": None,
            "dimensions_width_cm": None,
            "notes_en": [
                "The parking area is underground.",
                "Collect a key from the parking attendant."
            ],
            "notes_jp": [
                "地下駐車場です。",
                "管理人から鍵を受け取る必要があります。"
            ],
        },
    },
    {
        "name": "onsite-signage-details-only",
        "input": """
バイク置き場あり。
詳細は現地の案内をご確認ください。
""".strip(),
        "expected": {
            "reservation_required": None,
            "has_covered_parking": None,
            "has_engine_restrictions": None,
            "supports_large": None,
            "dimensions_length_cm": None,
            "dimensions_width_cm": None,
            "notes_en": [
                "Check the on-site signage for further details."
            ],
            "notes_jp": [
                "詳細は現地の案内を確認してください。"
            ],
        },
    },
    {
        "name": "large-bike-covered-millimetre-dimensions",
        "input": """
大型自動二輪車対応。
排気量無制限。
屋根あり。
予約不要。
全長2500mm、全幅1000mm以内。
""".strip(),
        "expected": {
            "reservation_required": False,
            "has_covered_parking": True,
            "has_engine_restrictions": False,
            "supports_large": True,
            "dimensions_length_cm": 250,
            "dimensions_width_cm": 100,
            "notes_en": [],
            "notes_jp": [],
        },
    },
    {
        "name": "under-126cc-uncovered-metre-dimensions",
        "input": """
126cc以上のバイクは利用できません。
雨除けはありません。
駐車スペースは長さ2m、幅0.8mです。
""".strip(),
        "expected": {
            "reservation_required": None,
            "has_covered_parking": False,
            "has_engine_restrictions": True,
            "supports_large": False,
            "dimensions_length_cm": 200,
            "dimensions_width_cm": 80,
            "notes_en": [],
            "notes_jp": [],
        },
    },
    {
        "name": "large-bike-partially-covered-reservation-unknown",
        "input": """
大型バイクも利用できます。
一部の車室のみ屋根があります。
事前予約の有無は運営会社へお問い合わせください。
""".strip(),
        "expected": {
            "reservation_required": None,
            "has_covered_parking": True,
            "has_engine_restrictions": False,
            "supports_large": True,
            "dimensions_length_cm": None,
            "dimensions_width_cm": None,
            "notes_en": [
                "Only some parking spaces are covered.",
                "Contact the operator to confirm whether advance reservation is required."
            ],
            "notes_jp": [
                "一部の車室のみ屋根があります。",
                "予約の必要性は運営会社への確認が必要です。"
            ],
        },
    },
    {
        "name": "reserved-space-large-bike-consultation",
        "input": """
予約者専用スペースです。
屋根付き。
大型バイクについては要相談。
車室サイズ：長さ210cm。
""".strip(),
        "expected": {
            "reservation_required": True,
            "has_covered_parking": True,
            "has_engine_restrictions": None,
            "supports_large": None,
            "dimensions_length_cm": 210,
            "dimensions_width_cm": None,
            "notes_en": [
                "Contact the operator to confirm whether a large motorcycle can be accommodated."
            ],
            "notes_jp": [
                "大型バイクの利用については相談が必要です。"
            ],
        },
    },
    {
        "name": "large-bike-no-idling-noise-rules",
        "input": """
自動二輪駐車可能。
屋根なし。
エンジンをかけたまま待機しないでください。
早朝・深夜は静かにご利用ください。
""".strip(),
        "expected": {
            "reservation_required": None,
            "has_covered_parking": False,
            "has_engine_restrictions": False,
            "supports_large": True,
            "dimensions_length_cm": None,
            "dimensions_width_cm": None,
            "notes_en": [
                "Do not leave the engine running while waiting.",
                "Keep noise to a minimum during early-morning and late-night hours."
            ],
            "notes_jp": [
                "エンジンをかけたまま待機しないでください。",
                "早朝・深夜は静かに利用してください。"
            ],
        },
    },
    {
        "name": "monthly-parking-contract-requirements",
        "input": """
月極バイク駐車場。
利用可能な車種や車両サイズは契約前に現地で確認してください。
契約時に身分証明書が必要です。
""".strip(),
        "expected": {
            "reservation_required": None,
            "has_covered_parking": None,
            "has_engine_restrictions": None,
            "supports_large": None,
            "dimensions_length_cm": None,
            "dimensions_width_cm": None,
            "notes_en": [
                "This is a monthly motorcycle parking facility.",
                "Confirm vehicle compatibility and dimensions on site before signing a contract.",
                "Identification is required when signing the contract."
            ],
            "notes_jp": [
                "月極バイク駐車場です。",
                "契約前に現地で対応車種と車両サイズを確認する必要があります。",
                "契約時に身分証明書が必要です。"
            ],
        },
    },
]