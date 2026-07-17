# 1) using the run basic_records,json array, 
# run a loop that checks if a file_id match exists in parsed_details folder
# 2) If there is a match, then combine the two jsons into a new enriched_records.json
# 3) Then we pass (only the enriched?) entries to the transformer

import re

example_enriched_array = [
  {
    "detail_id": "p-65423",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-65423.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】成田東5丁目駐車場【1】",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.69924254633879",
      "longitude": "139.62937151845506"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東5丁目7-9",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分80円 当日最大800円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/6dc6591c7575fbbabdebb118cd67bdc0?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月1日",
      "latitude": "35.69924254633879",
      "longitude": "139.62937151845506"
    }
  },
  {
    "detail_id": "p-75217",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-75217.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】成田東5丁目駐車場【2】",
      "price": "15分40円 当日最大400円",
      "reservation": "required",
      "latitude": "35.69924254633879",
      "longitude": "139.62937151845506"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東5丁目7-9",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "0:00～23:59",
      "料金（時間貸）": "15分40円 当日最大400円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/236c1901b9742f046fc4757a3b74e293?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2025年6月11日",
      "latitude": "35.69924254633879",
      "longitude": "139.62937151845506"
    }
  },
  {
    "detail_id": "p-23601",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-23601.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：パラカ】荻窪第3",
      "price": "終日 60分110円 24時間最大330円 30日間 4,400円",
      "reservation": "required",
      "latitude": "35.6966337007753",
      "longitude": "139.627688125131"
    },
    "detail_data": {
      "所在地": "東京都杉並区荻窪3-6",
      "TEL": "0120-100-608",
      "駐車場形態": "時間貸",
      "定休日": "年中無休",
      "利用可能時間": "24時間",
      "料金（時間貸）": "終日 60分110円 24時間最大330円 30日間 4,400円",
      "収容台数": "1台",
      "車両制限": "全長200cm・全幅90cm",
      "備考": "ご利用の際は下記サイトよりお手続きをお願いいたします。https://paraca.biz/parking/detail/2495",
      "管理会社": "パラカ株式会社",
      "最終更新日": "2022年12月22日",
      "latitude": "35.6966337007753",
      "longitude": "139.627688125131"
    }
  },
  {
    "detail_id": "p-73165",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-73165.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】樋口邸_成田東5丁目駐車場",
      "price": "15分110円 当日最大1,100円",
      "reservation": "required",
      "latitude": "35.700029305960456",
      "longitude": "139.63033512879926"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東5丁目23-12",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分110円 当日最大1,100円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/44954d85097c1b72f5361a4169db5eb3?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年6月1日",
      "latitude": "35.700029305960456",
      "longitude": "139.63033512879926"
    }
  },
  {
    "detail_id": "p-72299",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-72299.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】アキッパ成田東5丁目駐車場",
      "price": "15分90円 当日最大900円",
      "reservation": "required",
      "latitude": "35.699086060596954",
      "longitude": "139.63274184249178"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東5丁目31-21",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "06:00～22:00",
      "料金（時間貸）": "15分90円 当日最大900円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/8c3345fc5283db5d793c3310d12e39ba?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年3月15日",
      "latitude": "35.699086060596954",
      "longitude": "139.63274184249178"
    }
  },
  {
    "detail_id": "p-143834",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-143834.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】杉並区成田西4丁目駐車場",
      "price": "15分40円 当日最大500円",
      "reservation": "required",
      "latitude": "35.694042",
      "longitude": "139.62949"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田西4丁目8-26",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "09:30～18:00",
      "料金（時間貸）": "15分40円 当日最大500円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/a95f0821fb505b305c49f7bf14361323?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月1日",
      "latitude": "35.694042",
      "longitude": "139.62949"
    }
  },
  {
    "detail_id": "p-147321",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-147321.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】成田西4-8-26駐車場",
      "price": "9:30〜18:00：平日500円/9h",
      "reservation": "required",
      "latitude": "35.69403",
      "longitude": "139.629425"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田西4-8-26",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "9:30〜18:00",
      "料金（時間貸）": "9:30〜18:00：平日500円/9h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 500cm　幅: 240cm　高さ: 247cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310042802",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2026年3月10日",
      "latitude": "35.69403",
      "longitude": "139.629425"
    }
  },
  {
    "detail_id": "p-73983",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-73983.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】《軽専用》成田東5-36-15駐車場",
      "price": "0:00〜24:00：平日800円/24h",
      "reservation": "required",
      "latitude": "35.699783",
      "longitude": "139.632934"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東5-36-15",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "なし\n※詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜24:00",
      "料金（時間貸）": "0:00〜24:00：平日800円/24h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 450cm　幅: 180cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310012347",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2024年9月26日",
      "latitude": "35.699783",
      "longitude": "139.632934"
    }
  },
  {
    "detail_id": "p-112553",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-112553.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】荻窪3-19-5駐車場",
      "price": "0:00〜24:00：平日700円/24h",
      "reservation": "required",
      "latitude": "35.698795",
      "longitude": "139.626113"
    },
    "detail_data": {
      "所在地": "東京都杉並区荻窪3-19-5",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "なし\n※詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜24:00",
      "料金（時間貸）": "0:00〜24:00：平日700円/24h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 400cm　幅: 180cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310027813",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2024年9月26日",
      "latitude": "35.698795",
      "longitude": "139.626113"
    }
  },
  {
    "detail_id": "p-62678",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62678.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】浅賀邸:成田東5丁目駐車場【バイク専用】",
      "price": "15分60円 当日最大600円",
      "reservation": "required",
      "latitude": "35.701337",
      "longitude": "139.628209"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東5丁目15-7",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分60円 当日最大600円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/abdab1687367f8a98bf5918de12bb89e?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2024年1月10日",
      "latitude": "35.701337",
      "longitude": "139.628209"
    }
  },
  {
    "detail_id": "p-62678",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62678.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】浅賀邸:成田東5丁目駐車場【バイク専用】",
      "price": "15分60円 当日最大600円",
      "reservation": "required",
      "latitude": "35.701337",
      "longitude": "139.628209"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東5丁目15-7",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分60円 当日最大600円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/abdab1687367f8a98bf5918de12bb89e?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2024年1月10日",
      "latitude": "35.701337",
      "longitude": "139.628209"
    }
  },
  {
    "detail_id": "p-104292",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-104292.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】荻窪3-12-21駐車場",
      "price": "0:00〜24:00：平日800円/24h",
      "reservation": "required",
      "latitude": "35.696235",
      "longitude": "139.624557"
    },
    "detail_data": {
      "所在地": "東京都杉並区荻窪3-12-21",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "なし\n※詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜24:00",
      "料金（時間貸）": "0:00〜24:00：平日800円/24h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 500cm　幅: 273cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310023043",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2025年1月8日",
      "latitude": "35.696235",
      "longitude": "139.624557"
    }
  },
  {
    "detail_id": "p-82583",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-82583.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】成田東4丁目犬丸宅\"akippa駐車場",
      "price": "15分70円 当日最大700円",
      "reservation": "required",
      "latitude": "35.6968474455369",
      "longitude": "139.6363981718995"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東4丁目16-13",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "8:00～23:59",
      "料金（時間貸）": "15分70円 当日最大700円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/e8ab19118bedc1db09845054f1ae2172?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月1日",
      "latitude": "35.6968474455369",
      "longitude": "139.6363981718995"
    }
  },
  {
    "detail_id": "p-119735",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-119735.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】阿佐谷南3-15-4駐車場",
      "price": "0:00〜24:00：平日800円/24h　土曜1,200円/24h　日曜1,200円/24h　祝日1,200円/24h",
      "reservation": "required",
      "latitude": "35.703681",
      "longitude": "139.628707"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷南3-15-4",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜24:00",
      "料金（時間貸）": "0:00〜24:00：平日800円/24h　土曜1,200円/24h　日曜1,200円/24h　祝日1,200円/24h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 500cm　幅: 240cm　高さ: 280cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310028564",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2024年9月26日",
      "latitude": "35.703681",
      "longitude": "139.628707"
    }
  },
  {
    "detail_id": "p-72467",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-72467.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】千田邸_阿佐谷南3丁目駐車場",
      "price": "15分62円 当日最大620円",
      "reservation": "required",
      "latitude": "35.70318706813024",
      "longitude": "139.6333987787977"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷南3丁目39-6",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分62円 当日最大620円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/e45f294a279381251a11e5a6ae5068ec?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2024年1月10日",
      "latitude": "35.70318706813024",
      "longitude": "139.6333987787977"
    }
  },
  {
    "detail_id": "p-65592",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-65592.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】阿佐ヶ谷南3丁目駐車場",
      "price": "15分100円 当日最大1,100円",
      "reservation": "required",
      "latitude": "35.704108",
      "longitude": "139.631404"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷南3丁目47-37",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分100円 当日最大1,100円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/7d0a4f309dcc2236439faac30046326b?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年5月20日",
      "latitude": "35.704108",
      "longitude": "139.631404"
    }
  },
  {
    "detail_id": "p-129317",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-129317.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】浜田駐車場【2】",
      "price": "15分90円 当日最大900円",
      "reservation": "required",
      "latitude": "35.69664637727825",
      "longitude": "139.6389849930652"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東4丁目32-11",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "0:00～23:59",
      "料金（時間貸）": "15分90円 当日最大900円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/1b59b1b3b556733ab128cf88d2296796?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月1日",
      "latitude": "35.69664637727825",
      "longitude": "139.6389849930652"
    }
  },
  {
    "detail_id": "p-129333",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-129333.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】浜田駐車場【1】（月・土専用：14:00〜23:59）",
      "price": "15分90円 当日最大900円",
      "reservation": "required",
      "latitude": "35.696611401524",
      "longitude": "139.63899380344"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東4丁目32-11",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "14:00～23:59",
      "料金（時間貸）": "15分90円 当日最大900円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/cfd6b186bf895d7c02369a216b6a90d4?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月1日",
      "latitude": "35.696611401524",
      "longitude": "139.63899380344"
    }
  },
  {
    "detail_id": "p-107434",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-107434.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】浜田駐車場【1】（木・日祝専用）",
      "price": "15分90円 当日最大900円",
      "reservation": "required",
      "latitude": "35.69661740835304",
      "longitude": "139.6390027664403"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東4丁目32-11",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分90円 当日最大900円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/9eeb78f08bd29c0fd553642091fc99fb?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月1日",
      "latitude": "35.69661740835304",
      "longitude": "139.6390027664403"
    }
  },
  {
    "detail_id": "p-83660",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-83660.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】《軽・コンパクト》阿佐谷南1-13-24駐車場",
      "price": "0:00〜13:00：平日400円/13h\n13:00〜24:00：平日400円/11h",
      "reservation": "required",
      "latitude": "35.69981",
      "longitude": "139.638458"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷南1-13-24",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜13:00\n13:00〜24:00",
      "料金（時間貸）": "0:00〜13:00：平日400円/13h13:00〜24:00：平日400円/11h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 410cm　幅: 180cm　高さ: 190cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310015168",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2025年4月14日",
      "latitude": "35.69981",
      "longitude": "139.638458"
    }
  },
  {
    "detail_id": "p-114164",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-114164.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】鈴木邸akippa駐車場",
      "price": "15分90円 当日最大900円",
      "reservation": "required",
      "latitude": "35.7026314",
      "longitude": "139.6238635"
    },
    "detail_data": {
      "所在地": "東京都杉並区荻窪4丁目24-6",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "0:00～23:59",
      "料金（時間貸）": "15分90円 当日最大900円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/623d1ca99a2e98234b8654e64558b978?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月15日",
      "latitude": "35.7026314",
      "longitude": "139.6238635"
    }
  },
  {
    "detail_id": "p-51582",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-51582.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】石川邸akippa駐車場",
      "price": "15分57円 当日最大570円",
      "reservation": "required",
      "latitude": "35.7043173",
      "longitude": "139.6269681"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷南3丁目49-17",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分57円 当日最大570円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/5c54d287386c8f31b7edd64ce1449843?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年5月4日",
      "latitude": "35.7043173",
      "longitude": "139.6269681"
    }
  },
  {
    "detail_id": "p-169567",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-169567.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】厚見邸_阿佐谷南1丁目駐車場",
      "price": "15分100円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.701580690340144",
      "longitude": "139.63784710000755"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷南1丁目39-8",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "0:00～23:59",
      "料金（時間貸）": "15分100円 当日最大1,000円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/e92afd66815ffeffcc9e4e8ccb8ba1fb?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月8日",
      "latitude": "35.701580690340144",
      "longitude": "139.63784710000755"
    }
  },
  {
    "detail_id": "p-58907",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-58907.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】成田西2-24-38駐車場",
      "price": "0:00〜24:00：平日700円/24h　土曜1,000円/24h　日曜1,000円/24h　祝日1,000円/24h",
      "reservation": "required",
      "latitude": "35.689449",
      "longitude": "139.630355"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田西2-24-38",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "なし\n※詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜24:00",
      "料金（時間貸）": "0:00〜24:00：平日700円/24h　土曜1,000円/24h　日曜1,000円/24h　祝日1,000円/24h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 580cm　幅: 250cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310007660",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2024年9月26日",
      "latitude": "35.689449",
      "longitude": "139.630355"
    }
  },
  {
    "detail_id": "p-75575",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-75575.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】阿佐谷南1-8-9駐車場",
      "price": "0:00〜7:00：平日50円/7h\n7:00〜13:00：平日300円/6h\n13:00〜20:00：平日400円/7h\n20:00〜24:00：平日50円/4h",
      "reservation": "required",
      "latitude": "35.698677",
      "longitude": "139.639495"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷南1-8-9",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "なし\n※詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜7:00\n7:00〜13:00\n13:00〜20:00\n20:00〜24:00",
      "料金（時間貸）": "0:00〜7:00：平日50円/7h7:00〜13:00：平日300円/6h13:00〜20:00：平日400円/7h20:00〜24:00：平日50円/4h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 460cm　幅: 200cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310012677",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2026年1月30日",
      "latitude": "35.698677",
      "longitude": "139.639495"
    }
  },
  {
    "detail_id": "p-132053",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-132053.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】梅里2-40-7駐車場",
      "price": "0:00〜6:00：平日300円/6h\n6:00〜12:00：平日400円/6h\n12:00〜18:00：平日400円/6h\n18:00〜24:00：平日300円/6h",
      "reservation": "required",
      "latitude": "35.697185",
      "longitude": "139.639694"
    },
    "detail_data": {
      "所在地": "東京都杉並区梅里2-40-7",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "なし\n※詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜6:00\n6:00〜12:00\n12:00〜18:00\n18:00〜24:00",
      "料金（時間貸）": "0:00〜6:00：平日300円/6h6:00〜12:00：平日400円/6h12:00〜18:00：平日400円/6h18:00〜24:00：平日300円/6h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 460cm　幅: 180cm　高さ: 210cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310024482",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2025年4月10日",
      "latitude": "35.697185",
      "longitude": "139.639694"
    }
  },
  {
    "detail_id": "p-16271",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-16271.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "JKSサイクルパーク阿佐ヶ谷駅西駐輪場",
      "price": "125cc以下：最初の2時間無料その後8時間毎200円\n126cc以上：最初の2時間無料その後8時間毎300円",
      "reservation": "unknown",
      "latitude": "35.7047263",
      "longitude": "139.6335824"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷南3丁目55−1",
      "TEL": "03-6890-9517",
      "駐車場形態": "時間貸",
      "定休日": "年中無休",
      "利用可能時間": "24時間",
      "料金（時間貸）": "125cc以下：最初の2時間無料その後8時間毎200円126cc以上：最初の2時間無料その後8時間毎300円",
      "収容台数": "30台",
      "管理会社": "株式会社ジェイアール東日本高架サービス",
      "最終更新日": "2016年7月29日",
      "latitude": "35.7047263",
      "longitude": "139.6335824"
    }
  },
  {
    "detail_id": "p-73589",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-73589.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】【停め間違い注意】目黒邸_成田東akippa駐車場",
      "price": "15分88円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.689822342630116",
      "longitude": "139.63409752137923"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東2丁目15-7",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分88円 当日最大1,000円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/7f2b07fc771f98987f0623bdd2ad3582?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年6月20日",
      "latitude": "35.689822342630116",
      "longitude": "139.63409752137923"
    }
  },
  {
    "detail_id": "p-168907",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-168907.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】【鮫島邸】荻窪4丁目駐車場",
      "price": "15分100円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.699085",
      "longitude": "139.62025"
    },
    "detail_data": {
      "所在地": "東京都杉並区荻窪4丁目4-1",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分100円 当日最大900円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/1e898184d578c7f3293c0b071f112dd7?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月8日",
      "latitude": "35.699085",
      "longitude": "139.62025"
    }
  },
  {
    "detail_id": "p-150739",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-150739.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】荻窪1丁目アキッパ駐車場",
      "price": "当日最大1,100円",
      "reservation": "required",
      "latitude": "35.691751636371",
      "longitude": "139.62220965212"
    },
    "detail_data": {
      "所在地": "東京都杉並区荻窪1丁目13-9",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "当日最大1,100円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/b348786b9f702981978ab03dee72b968?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2025年10月7日",
      "latitude": "35.691751636371",
      "longitude": "139.62220965212"
    }
  },
  {
    "detail_id": "p-18802",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-18802.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】第二駐車場",
      "price": "15分50円 当日最大1,100円",
      "reservation": "required",
      "latitude": "35.698389",
      "longitude": "139.640217"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷南1丁目8-21",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "0:00～23:59",
      "料金（時間貸）": "15分50円 当日最大1,100円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/d29d8d31b39da8ca1fe852413e87faed?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月1日",
      "latitude": "35.698389",
      "longitude": "139.640217"
    }
  },
  {
    "detail_id": "p-84101",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-84101.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】阿佐谷南1丁目三坂宅\"akippa駐車場",
      "price": "15分95円 当日最大950円",
      "reservation": "required",
      "latitude": "35.698934278877",
      "longitude": "139.64034833014"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷南1丁目20-5",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分95円 当日最大950円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/441e4d466475d630ffdfeb197ff70b61?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年4月29日",
      "latitude": "35.698934278877",
      "longitude": "139.64034833014"
    }
  },
  {
    "detail_id": "p-51583",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-51583.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】大村邸akippa駐車場",
      "price": "15分100円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.698289",
      "longitude": "139.640869"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷南1丁目7-21",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分100円 当日最大1,000円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/6d63b58cfa8fc0d575815c191d213673?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月1日",
      "latitude": "35.698289",
      "longitude": "139.640869"
    }
  },
  {
    "detail_id": "p-74093",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-74093.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】山崎邸_荻窪2丁目駐車場",
      "price": "15分70円 当日最大700円",
      "reservation": "required",
      "latitude": "35.695945739746094",
      "longitude": "139.61907958984375"
    },
    "detail_data": {
      "所在地": "東京都杉並区荻窪2丁目24-2",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "08:30～23:59",
      "料金（時間貸）": "15分70円 当日最大700円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/38502f04408cac7cc392ddaa18970151?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年5月20日",
      "latitude": "35.695945739746094",
      "longitude": "139.61907958984375"
    }
  },
  {
    "detail_id": "p-51497",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-51497.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】山口邸akippa駐車場",
      "price": "15分50円 当日最大800円",
      "reservation": "required",
      "latitude": "35.706204",
      "longitude": "139.63211"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷北2丁目21-7",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分50円 当日最大800円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/a976487da2451cc6bbf6d960af6db57e?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年6月30日",
      "latitude": "35.706204",
      "longitude": "139.63211"
    }
  },
  {
    "detail_id": "p-98072",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-98072.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】成田西駐車場",
      "price": "0:00〜5:00：平日1,000円/5h　土曜1,000円/5h　日曜1,000円/5h　祝日1,000円/5h\n5:00〜24:00：平日900円/19h　土曜950円/19h　日曜950円/19h　祝日950円/19h",
      "reservation": "required",
      "latitude": "35.689777",
      "longitude": "139.623382"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田西2-12-9",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "なし\n※詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜5:00\n5:00〜24:00",
      "料金（時間貸）": "0:00〜5:00：平日1,000円/5h　土曜1,000円/5h　日曜1,000円/5h　祝日1,000円/5h5:00〜24:00：平日900円/19h　土曜950円/19h　日曜950円/19h　祝日950円/19h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 480cm　幅: 180cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310020461",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2025年1月6日",
      "latitude": "35.689777",
      "longitude": "139.623382"
    }
  },
  {
    "detail_id": "p-115382",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-115382.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】梅里2-35-19駐車場",
      "price": "0:00〜24:00：平日800円/24h",
      "reservation": "required",
      "latitude": "35.697174",
      "longitude": "139.641998"
    },
    "detail_data": {
      "所在地": "東京都杉並区梅里2-35-19",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "なし\n※詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜24:00",
      "料金（時間貸）": "0:00〜24:00：平日800円/24h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 500cm　幅: 210cm　高さ: 195cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310029335",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2024年9月26日",
      "latitude": "35.697174",
      "longitude": "139.641998"
    }
  },
  {
    "detail_id": "p-72763",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-72763.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】大島邸_成田東1丁目駐車場",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.69173367790494",
      "longitude": "139.6399639024432"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東1丁目19-10",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分80円 当日最大800円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/ff0182cb4bbf1564e6e794613028bffa?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年2月1日",
      "latitude": "35.69173367790494",
      "longitude": "139.6399639024432"
    }
  },
  {
    "detail_id": "p-72699",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-72699.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】西山邸_成田東1丁目駐車場",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.6937543",
      "longitude": "139.6413053"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東1丁目48-16",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分80円 当日最大800円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/5690d68917a85eed6429fa018a91340d?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月15日",
      "latitude": "35.6937543",
      "longitude": "139.6413053"
    }
  },
  {
    "detail_id": "p-62453",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62453.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】大久保邸:梅里2丁目駐車場",
      "price": "15分60円 当日最大560円",
      "reservation": "required",
      "latitude": "35.695459",
      "longitude": "139.641979"
    },
    "detail_data": {
      "所在地": "東京都杉並区梅里2丁目30-7",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分60円 当日最大560円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/7bb1f9d967bdfb340a68ece4ab7ff794?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年1月1日",
      "latitude": "35.695459",
      "longitude": "139.641979"
    }
  },
  {
    "detail_id": "p-86224",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-86224.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：パラカ】荻窪第5",
      "price": "終日60分100円 24時間最大500円 30日間5,000円",
      "reservation": "required",
      "latitude": "35.6973141",
      "longitude": "139.6178429"
    },
    "detail_data": {
      "所在地": "東京都杉並区荻窪2丁目30-3",
      "TEL": "0120-100-608",
      "駐車場形態": "時間貸",
      "定休日": "年中無休",
      "利用可能時間": "24時間",
      "料金（時間貸）": "終日60分100円 24時間最大500円 30日間5,000円",
      "料金（月極）": "なし",
      "収容台数": "1台",
      "車両制限": "全長200cm・全幅100cm",
      "備考": "ご利用の際は下記サイトよりお手続きをお願いいたします。https://paraca.biz/parking/detail/4080",
      "管理会社": "パラカ株式会社",
      "最終更新日": "2022年2月4日",
      "latitude": "35.6973141",
      "longitude": "139.6178429"
    }
  },
  {
    "detail_id": "p-171584",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-171584.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】成田東一丁目駐車場",
      "price": "当日最大600円",
      "reservation": "required",
      "latitude": "35.68908",
      "longitude": "139.6375"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東1-11-16",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "10:30～19:30",
      "料金（時間貸）": "当日最大600円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/107fbbd7bcac3d6af8b90ff6626b2e57?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年3月31日",
      "latitude": "35.68908",
      "longitude": "139.6375"
    }
  },
  {
    "detail_id": "p-19472",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-19472.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】杉並区天沼2丁目12 akippa駐車場【高さ注意】【利用時間：8:00～18:00",
      "price": "15分49円 当日最大699円",
      "reservation": "required",
      "latitude": "35.706817626953125",
      "longitude": "139.6258087158203"
    },
    "detail_data": {
      "所在地": "東京都杉並区天沼2丁目12-17",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "08:00～18:00",
      "料金（時間貸）": "15分49円 当日最大699円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/6651492f11ec3d5a60304384618c4193?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月1日",
      "latitude": "35.706817626953125",
      "longitude": "139.6258087158203"
    }
  },
  {
    "detail_id": "p-73593",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-73593.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】長谷川邸_成田東akippa駐車場",
      "price": "15分88円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.6884248",
      "longitude": "139.6365376"
    },
    "detail_data": {
      "所在地": "東京都杉並区成田東2丁目26-3",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分88円 当日最大1,000円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/bfc9d0714cb6a17edede88e86e4a3116?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月16日",
      "latitude": "35.6884248",
      "longitude": "139.6365376"
    }
  },
  {
    "detail_id": "p-807",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-807.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "エコステーション21 JRTK阿佐ヶ谷東駐輪場",
      "price": "300円/8時間(中型以上)、200円/8時間(50cc以上)　※最初の2時間未満出庫は無料",
      "reservation": "unknown",
      "latitude": "35.7051043556447",
      "longitude": "139.638120085001"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷南2-41",
      "TEL": "0120-3566-21",
      "駐車場形態": "時間貸",
      "利用可能時間": "24H",
      "料金（時間貸）": "300円/8時間(中型以上)、200円/8時間(50cc以上)　※最初の2時間未満出庫は無料",
      "収容台数": "13台",
      "管理会社": "日本コンピュータ・ダイナミクス（株）",
      "最終更新日": "2012年10月25日",
      "latitude": "35.7051043556447",
      "longitude": "139.638120085001"
    }
  },
  {
    "detail_id": "p-72559",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-72559.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】荒井邸_荻窪1丁目駐車場",
      "price": "15分88円 当日最大880円",
      "reservation": "required",
      "latitude": "35.69191381711147",
      "longitude": "139.61899665320465"
    },
    "detail_data": {
      "所在地": "東京都杉並区荻窪1丁目3-9",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分88円 当日最大880円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/55db713509dc91ee204cfd79d0d1abf3?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月16日",
      "latitude": "35.69191381711147",
      "longitude": "139.61899665320465"
    }
  },
  {
    "detail_id": "p-108629",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-108629.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】南荻窪1-41-12駐車場A",
      "price": "0:00〜24:00：平日800円/24h",
      "reservation": "required",
      "latitude": "35.697982",
      "longitude": "139.616683"
    },
    "detail_data": {
      "所在地": "東京都杉並区南荻窪1-41-12",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "なし\n※詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜24:00",
      "料金（時間貸）": "0:00〜24:00：平日800円/24h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 510cm　幅: 260cm　高さ: 200cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310025597",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2024年9月26日",
      "latitude": "35.697982",
      "longitude": "139.616683"
    }
  },
  {
    "detail_id": "p-56424",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-56424.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】高井戸東4-12-37付近駐車場",
      "price": "0:00〜24:00：平日800円/24h",
      "reservation": "required",
      "latitude": "35.690582",
      "longitude": "139.619323"
    },
    "detail_data": {
      "所在地": "東京都杉並区高井戸東4-12-37付近",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜24:00",
      "料金（時間貸）": "0:00〜24:00：平日800円/24h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 520cm　幅: 230cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310005044",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2024年9月26日",
      "latitude": "35.690582",
      "longitude": "139.619323"
    }
  },
  {
    "detail_id": "p-109251",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-109251.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】南荻窪1-41-12駐車場B",
      "price": "0:00〜24:00：平日800円/24h",
      "reservation": "required",
      "latitude": "35.697998",
      "longitude": "139.616622"
    },
    "detail_data": {
      "所在地": "東京都杉並区南荻窪1-41-12",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "なし\n※詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜24:00",
      "料金（時間貸）": "0:00〜24:00：平日800円/24h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 500cm　幅: 190cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310025739",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2024年9月26日",
      "latitude": "35.697998",
      "longitude": "139.616622"
    }
  },
  {
    "detail_id": "p-129709",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-129709.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】【軽専用】南荻窪1-41-12駐車場",
      "price": "0:00〜24:00：平日800円/24h",
      "reservation": "required",
      "latitude": "35.69802",
      "longitude": "139.616546"
    },
    "detail_data": {
      "所在地": "東京都杉並区南荻窪1-41-12",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "なし\n※詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜24:00",
      "料金（時間貸）": "0:00〜24:00：平日800円/24h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 400cm　幅: 210cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310035700",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2024年9月26日",
      "latitude": "35.69802",
      "longitude": "139.616546"
    }
  },
  {
    "detail_id": "p-71376",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-71376.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】宮本邸_松ノ木3丁目駐車場",
      "price": "15分80円 当日最大700円",
      "reservation": "required",
      "latitude": "35.69264237785847",
      "longitude": "139.6426958429429"
    },
    "detail_data": {
      "所在地": "東京都杉並区松ノ木3丁目5-6",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分80円 当日最大700円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/42c4fe3ec83cc186d8d6ecd91fdecb46?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年6月1日",
      "latitude": "35.69264237785847",
      "longitude": "139.6426958429429"
    }
  },
  {
    "detail_id": "p-71706",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-71706.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】小松原邸_akippa駐車場",
      "price": "15分100円 当日最大2,000円",
      "reservation": "required",
      "latitude": "35.69191",
      "longitude": "139.642295"
    },
    "detail_data": {
      "所在地": "東京都杉並区松ノ木2丁目41-21",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分100円 当日最大2,000円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/350066a7bae943d85ae500b3425b5bdd?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2022年4月22日",
      "latitude": "35.69191",
      "longitude": "139.642295"
    }
  },
  {
    "detail_id": "p-43227",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-43227.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】O駐車場",
      "price": "9:00〜17:00：平日800円/8h",
      "reservation": "required",
      "latitude": "35.691913",
      "longitude": "139.61734"
    },
    "detail_data": {
      "所在地": "東京都杉並区高井戸東4-11-29",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "9:00〜17:00",
      "料金（時間貸）": "9:00〜17:00：平日800円/8h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 485cm　幅: 220cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310004441",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2024年9月26日",
      "latitude": "35.691913",
      "longitude": "139.61734"
    }
  },
  {
    "detail_id": "p-51512",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-51512.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】【駐車場間違い注意】土川邸akippa駐車場",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.708861",
      "longitude": "139.631273"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷北3丁目5-2",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分80円 当日最大800円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/3140a7423a9b938cd1c0652b763ed061?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月1日",
      "latitude": "35.708861",
      "longitude": "139.631273"
    }
  },
  {
    "detail_id": "p-110836",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-110836.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】《軽自動車》阿佐谷南2-25-3駐車場",
      "price": "0:00〜24:00：平日850円/24h　土曜1,000円/24h　日曜1,000円/24h　祝日1,000円/24h",
      "reservation": "required",
      "latitude": "35.704734",
      "longitude": "139.640991"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷南2-25-3",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "なし\n※詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜24:00",
      "料金（時間貸）": "0:00〜24:00：平日850円/24h　土曜1,000円/24h　日曜1,000円/24h　祝日1,000円/24h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 390cm　幅: 207cm　高さ: 190cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310026842",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2026年6月21日",
      "latitude": "35.704734",
      "longitude": "139.640991"
    }
  },
  {
    "detail_id": "p-71410",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-71410.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】野村邸_akippa駐車場",
      "price": "15分88円 当日最大800円",
      "reservation": "required",
      "latitude": "35.69284410828506",
      "longitude": "139.64340745736234"
    },
    "detail_data": {
      "所在地": "東京都杉並区松ノ木3丁目5-13",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分88円 当日最大800円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/eaf73e1127686da1eeff53f7d84bb086?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年4月27日",
      "latitude": "35.69284410828506",
      "longitude": "139.64340745736234"
    }
  },
  {
    "detail_id": "p-79506",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-79506.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】《バイク専用》松ノ木2-23-7駐車場",
      "price": "0:00〜12:00：平日500円/12h\n12:00〜24:00：平日500円/12h",
      "reservation": "required",
      "latitude": "35.691429",
      "longitude": "139.642715"
    },
    "detail_data": {
      "所在地": "東京都杉並区松ノ木2-23-7",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "なし\n※詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜12:00\n12:00〜24:00",
      "料金（時間貸）": "0:00〜12:00：平日500円/12h12:00〜24:00：平日500円/12h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 480cm　幅: 210cm　高さ: 180cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310011681",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2024年9月26日",
      "latitude": "35.691429",
      "longitude": "139.642715"
    }
  },
  {
    "detail_id": "p-83183",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-83183.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】阿佐谷北1丁目春元宅\"akippa駐車場",
      "price": "15分110円 当日最大1,100円",
      "reservation": "required",
      "latitude": "35.7057517",
      "longitude": "139.6401979"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷北1丁目9-22",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分110円 当日最大1,100円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/937c3c50cc53912a132156eeaf661087?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月1日",
      "latitude": "35.7057517",
      "longitude": "139.6401979"
    }
  },
  {
    "detail_id": "p-51234",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-51234.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】大島邸akippa駐車場",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.707406",
      "longitude": "139.637892"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷北1丁目22-8",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分80円 当日最大800円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/6625a84aaec2a53a23f20fc822179498?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2021年7月18日",
      "latitude": "35.707406",
      "longitude": "139.637892"
    }
  },
  {
    "detail_id": "p-51486",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-51486.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】田坂邸akippa駐車場",
      "price": "15分90円 当日最大900円",
      "reservation": "required",
      "latitude": "35.70887756347656",
      "longitude": "139.6339569091797"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷北3丁目9-12",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分90円 当日最大900円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/2ab6b148fab3925cdb8ee2061af92674?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年6月30日",
      "latitude": "35.70887756347656",
      "longitude": "139.6339569091797"
    }
  },
  {
    "detail_id": "p-51257",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-51257.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】青柳邸akippa駐車場",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.7083801",
      "longitude": "139.624352"
    },
    "detail_data": {
      "所在地": "東京都杉並区天沼2丁目20-9",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分80円 当日最大800円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/38ddda1d4b0ab5bee4fdb4d6fa267caf?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月10日",
      "latitude": "35.7083801",
      "longitude": "139.624352"
    }
  },
  {
    "detail_id": "p-61591",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-61591.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】岡野邸_南荻窪4丁目駐車場",
      "price": "15分70円 当日最大720円",
      "reservation": "required",
      "latitude": "35.700794",
      "longitude": "139.615837"
    },
    "detail_data": {
      "所在地": "東京都杉並区南荻窪4丁目24-15",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分70円 当日最大720円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/0c7989eb20f0e180d62fa938859197d3?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年3月18日",
      "latitude": "35.700794",
      "longitude": "139.615837"
    }
  },
  {
    "detail_id": "p-174988",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-174988.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】《軽自動車》阿佐谷北1-13-2駐車場",
      "price": "0:00〜24:00：平日1,000円/24h",
      "reservation": "required",
      "latitude": "35.706653",
      "longitude": "139.639739"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷北1-13-2",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "なし\n※詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "0:00〜24:00",
      "料金（時間貸）": "0:00〜24:00：平日1,000円/24h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 350cm　幅: 160cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310055262",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2026年5月21日",
      "latitude": "35.706653",
      "longitude": "139.639739"
    }
  },
  {
    "detail_id": "p-84123",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-84123.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】阿佐谷1丁目那須宅\"akippa駐車場",
      "price": "15分150円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.7066645",
      "longitude": "139.6397297"
    },
    "detail_data": {
      "所在地": "東京都杉並区阿佐谷北1丁目13-2",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分150円 当日最大1,000円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/d15036d4ff156532f4a307cea6776e00?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月1日",
      "latitude": "35.7066645",
      "longitude": "139.6397297"
    }
  },
  {
    "detail_id": "p-88438",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-88438.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：特P】松ノ木1-12-23駐車場",
      "price": "9:00〜13:00：平日500円/4h\n13:00〜18:00：平日500円/5h",
      "reservation": "required",
      "latitude": "35.689239",
      "longitude": "139.641632"
    },
    "detail_data": {
      "所在地": "東京都杉並区松ノ木1-12-23",
      "TEL": "0570-027-109　受付時間9:30～18:00",
      "駐車場形態": "時間貸",
      "定休日": "詳細は備考のURLのリンク先をご確認ください。",
      "利用可能時間": "9:00〜13:00\n13:00〜18:00",
      "料金（時間貸）": "9:00〜13:00：平日500円/4h13:00〜18:00：平日500円/5h",
      "収容台数": "1台",
      "車両制限": "車室サイズ長さ: 480cm　幅: 210cm※詳細は備考のURLのリンク先をご確認ください。",
      "備考": "駐車場予約サービス「特P」のサイトよりご予約ください。https://toku-p.earth-car.com/parking-detail/310012651",
      "管理会社": "株式会社アース・カー",
      "最終更新日": "2024年9月26日",
      "latitude": "35.689239",
      "longitude": "139.641632"
    }
  },
  {
    "detail_id": "p-72332",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-72332.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】佐多邸_高井戸東4丁目駐車場",
      "price": "15分75円 当日最大750円",
      "reservation": "required",
      "latitude": "35.690853387998445",
      "longitude": "139.61701324347683"
    },
    "detail_data": {
      "所在地": "東京都杉並区高井戸東4丁目11-13",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分75円 当日最大750円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/b8188ce2c11672e7f412d244b676c58c?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2025年2月25日",
      "latitude": "35.690853387998445",
      "longitude": "139.61701324347683"
    }
  },
  {
    "detail_id": "p-71398",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-71398.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】塚越邸_高円寺南3丁目駐車場",
      "price": "15分90円 当日最大900円",
      "reservation": "required",
      "latitude": "35.698267",
      "longitude": "139.645305"
    },
    "detail_data": {
      "所在地": "東京都杉並区高円寺南3丁目4-9",
      "駐車場形態": "時間貸",
      "定休日": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "利用可能時間": "00:00～23:59",
      "料金（時間貸）": "15分90円 当日最大900円",
      "収容台数": "1台",
      "車両制限": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "備考": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/b158dd667721b9be1fe18f4e831b2aa3?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "管理会社": "akippa株式会社",
      "最終更新日": "2026年7月12日",
      "latitude": "35.698267",
      "longitude": "139.645305"
    }
  },
  {
    "detail_id": "p-51509",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-51509.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】藤井邸akippa駐車場",
      "price": "15分100円 当日最大990円",
      "reservation": "required",
      "latitude": "35.706489",
      "longitude": "139.619536"
    }
  },
  {
    "detail_id": "p-71703",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-71703.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】【駐車場間違い注意】高円寺南3丁目_akippa駐車場",
      "price": "当日最大1,400円",
      "reservation": "required",
      "latitude": "35.700137",
      "longitude": "139.645099"
    }
  },
  {
    "detail_id": "p-130842",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-130842.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】阿佐谷北1-1-16駐車場",
      "price": "0:00〜24:00：平日1,000円/24h　土曜1,000円/24h　日曜1,000円/24h　祝日1,000円/24h",
      "reservation": "required",
      "latitude": "35.705398",
      "longitude": "139.641921"
    }
  },
  {
    "detail_id": "p-127632",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-127632.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】代慶邸_南荻窪4丁目駐車場",
      "price": "15分70円 当日最大720円",
      "reservation": "required",
      "latitude": "35.701794",
      "longitude": "139.615284"
    }
  },
  {
    "detail_id": "p-82840",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-82840.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】阿佐谷1丁目山神宅\"akippa駐車場",
      "price": "15分90円 当日最大900円",
      "reservation": "required",
      "latitude": "35.70788339495692",
      "longitude": "139.63909008616173"
    }
  },
  {
    "detail_id": "p-37981",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-37981.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "高井戸北駐車場",
      "price": "全日　60分毎100円　24時間最大500円",
      "reservation": "unknown",
      "latitude": "35.690382793535",
      "longitude": "139.616416790213"
    }
  },
  {
    "detail_id": "p-17502",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-17502.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】アルス･イトウ駐車場",
      "price": "15分90円 24時間最大900円",
      "reservation": "required",
      "latitude": "35.710533",
      "longitude": "139.63023"
    }
  },
  {
    "detail_id": "p-115711",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-115711.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】阿佐谷北3-32 F家akippa駐車場",
      "price": "15分90円 当日最大900円",
      "reservation": "required",
      "latitude": "35.710742442375",
      "longitude": "139.63057977952"
    }
  },
  {
    "detail_id": "p-89656",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-89656.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】阿佐谷北5-2-12駐車場",
      "price": "0:00〜24:00：平日1,500円/24h　土曜1,500円/24h　日曜1,500円/24h　祝日1,500円/24h",
      "reservation": "required",
      "latitude": "35.707267",
      "longitude": "139.641113"
    }
  },
  {
    "detail_id": "p-72443",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-72443.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】ポン・メゾン黒川_akippa駐車場",
      "price": "15分88円 当日最大800円",
      "reservation": "required",
      "latitude": "35.684276",
      "longitude": "139.634966"
    }
  },
  {
    "detail_id": "p-62623",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62623.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】高井戸北駐車場Aブロック(1)",
      "price": "当日最大1,100円",
      "reservation": "required",
      "latitude": "35.6895475",
      "longitude": "139.6162852"
    }
  },
  {
    "detail_id": "p-62625",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62625.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】高井戸北駐車場Aブロック(3)",
      "price": "当日最大1,100円",
      "reservation": "required",
      "latitude": "35.6895475",
      "longitude": "139.6162852"
    }
  },
  {
    "detail_id": "p-62624",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62624.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】高井戸北駐車場Aブロック(2)",
      "price": "当日最大1,100円",
      "reservation": "required",
      "latitude": "35.6895475",
      "longitude": "139.6162852"
    }
  },
  {
    "detail_id": "p-71738",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-71738.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】篠崎邸_松ノ木2丁目アキッパ駐車場",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.69073132318184",
      "longitude": "139.6446842880326"
    }
  },
  {
    "detail_id": "p-69589",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-69589.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《軽自動車》ロジュマンN荻窪駐車場",
      "price": "0:00〜24:00：平日1,400円/24h",
      "reservation": "required",
      "latitude": "35.705204",
      "longitude": "139.616516"
    }
  },
  {
    "detail_id": "p-87609",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-87609.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】梅里2丁目駐車場",
      "price": "15分69円 当日最大690円",
      "reservation": "required",
      "latitude": "35.69702924289",
      "longitude": "139.64673183238"
    }
  },
  {
    "detail_id": "p-178195",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-178195.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】a goodtime｜高円寺 KJ minami",
      "price": "15分100円 当日最大1,100円",
      "reservation": "required",
      "latitude": "35.70296",
      "longitude": "139.64528"
    }
  },
  {
    "detail_id": "p-86580",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-86580.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】高円寺南3-39-14駐車場",
      "price": "0:00〜12:00：平日500円/12h\n12:00〜24:00：平日500円/12h",
      "reservation": "required",
      "latitude": "35.702983",
      "longitude": "139.645324"
    }
  },
  {
    "detail_id": "p-109503",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-109503.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】m's space",
      "price": "15分100円 当日最大999円",
      "reservation": "required",
      "latitude": "35.69874",
      "longitude": "139.646847"
    }
  },
  {
    "detail_id": "p-83497",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-83497.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】ステラフィールドakippa駐車場",
      "price": "15分150円 当日最大1,200円",
      "reservation": "required",
      "latitude": "35.70122695292663",
      "longitude": "139.64642007428972"
    }
  },
  {
    "detail_id": "p-116250",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-116250.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】相馬邸_浜田山4丁目駐車場",
      "price": "15分100円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.68296809705076",
      "longitude": "139.63137815566373"
    }
  },
  {
    "detail_id": "p-82793",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-82793.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】阿佐谷5丁目FUKATSU宅\"akippa駐車場",
      "price": "15分100円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.70806",
      "longitude": "139.64207"
    }
  },
  {
    "detail_id": "p-83008",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-83008.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】阿佐谷北4丁目古屋宅\"akippa駐車場",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.71073395550719",
      "longitude": "139.63732390716476"
    }
  },
  {
    "detail_id": "p-84417",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-84417.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】【バイク専用】フェニックス新高円寺弐番館駐車場",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.698981791549",
      "longitude": "139.64852006786"
    }
  },
  {
    "detail_id": "p-61689",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-61689.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】レオパレス藤の木月極駐車場",
      "price": "15分70円 当日最大730円",
      "reservation": "required",
      "latitude": "35.691244",
      "longitude": "139.612865"
    }
  },
  {
    "detail_id": "p-82806",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-82806.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】阿佐谷北5丁目akippa駐車場",
      "price": "15分70円 当日最大700円",
      "reservation": "required",
      "latitude": "35.71009826660156",
      "longitude": "139.64022827148438"
    }
  },
  {
    "detail_id": "p-1165",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-1165.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "JRTK高円寺西駐輪場",
      "price": "中型・大型：300円/14時間※最初の2時間無料、小型：200円/14時間※最初の2時間無料",
      "reservation": "unknown",
      "latitude": "35.7051664297123",
      "longitude": "139.646463096142"
    }
  },
  {
    "detail_id": "p-73979",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-73979.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】ヴィスタガーデン阿佐ヶ谷駐車場",
      "price": "0:00〜24:00：平日700円/24h",
      "reservation": "required",
      "latitude": "35.712032",
      "longitude": "139.636306"
    }
  },
  {
    "detail_id": "p-177579",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-177579.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】宮前3丁目24-16駐車場",
      "price": "15分70円 当日最大700円",
      "reservation": "required",
      "latitude": "35.695827",
      "longitude": "139.61096"
    }
  },
  {
    "detail_id": "p-42794",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-42794.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】【屋根なし】大宮2-15-17駐車場",
      "price": "0:00〜13:00：平日400円/13h\n13:00〜24:00：平日400円/11h",
      "reservation": "required",
      "latitude": "35.682189",
      "longitude": "139.63594"
    }
  },
  {
    "detail_id": "p-105711",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-105711.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】新井農園駐車場",
      "price": "0:00〜7:00：平日100円/7h\n7:00〜13:00：平日400円/6h\n13:00〜19:00：平日400円/6h\n19:00〜24:00：平日100円/5h",
      "reservation": "required",
      "latitude": "35.712074",
      "longitude": "139.637634"
    }
  },
  {
    "detail_id": "p-54726",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-54726.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】高崎邸駐車場",
      "price": "15分100円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.709995",
      "longitude": "139.642092"
    }
  },
  {
    "detail_id": "p-61679",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-61679.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】古川邸_高井戸西3丁目駐車場",
      "price": "当日最大700円",
      "reservation": "required",
      "latitude": "35.687978",
      "longitude": "139.613748"
    }
  },
  {
    "detail_id": "p-71415",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-71415.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】齋藤邸_堀ノ内2丁目駐車場",
      "price": "15分80円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.690766820864376",
      "longitude": "139.64825921325672"
    }
  },
  {
    "detail_id": "p-62675",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62675.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】浜田山駅から160m 佐藤邸駐車場",
      "price": "15分60円 当日最大560円",
      "reservation": "required",
      "latitude": "35.681266",
      "longitude": "139.625828"
    }
  },
  {
    "detail_id": "p-48064",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-48064.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《軽自動車》本天沼1-27-2駐車場",
      "price": "8:00〜12:30：平日400円/4h\n12:30〜17:30：平日400円/5h",
      "reservation": "required",
      "latitude": "35.713661",
      "longitude": "139.633544"
    }
  },
  {
    "detail_id": "p-50022",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-50022.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】阿佐谷北5-41-2駐車場",
      "price": "0:00〜24:00：平日3,900円/24h",
      "reservation": "required",
      "latitude": "35.712203",
      "longitude": "139.639221"
    }
  },
  {
    "detail_id": "p-63619",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-63619.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】U杉並区上荻2-28akippa駐車場",
      "price": "15分90円 当日最大900円",
      "reservation": "required",
      "latitude": "35.706787",
      "longitude": "139.613212"
    }
  },
  {
    "detail_id": "p-62166",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62166.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】酒井邸_高井戸西3丁目駐車場",
      "price": "当日最大1,500円",
      "reservation": "required",
      "latitude": "35.687807",
      "longitude": "139.612859"
    }
  },
  {
    "detail_id": "p-103730",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-103730.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】SPACE8駐車場",
      "price": "0:00〜12:00：平日490円/12h　土曜490円/12h　日曜490円/12h　祝日490円/12h\n12:00〜24:00：平日490円/12h　土曜490円/12h　日曜490円/12h　祝日490円/12h",
      "reservation": "required",
      "latitude": "35.694084",
      "longitude": "139.609527"
    }
  },
  {
    "detail_id": "p-108324",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-108324.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《軽・コンパクト》高円寺南2-40-23-13駐車場",
      "price": "7:00〜13:00：平日900円/6h　土曜1,100円/6h　日曜1,100円/6h　祝日1,100円/6h\n13:00〜17:30：平日1,000円/4h　土曜1,200円/4h　日曜1,200円/4h　祝日1,200円/4h\n17:30〜22:00：平日900円/5h　土曜1,100円/5h　日曜1,100円/5h　祝日1,100円/5h",
      "reservation": "required",
      "latitude": "35.700874",
      "longitude": "139.650604"
    }
  },
  {
    "detail_id": "p-17726",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-17726.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】杉並区上荻2-33 akippa駐車場",
      "price": "当日最大900円",
      "reservation": "required",
      "latitude": "35.707598",
      "longitude": "139.6131"
    }
  },
  {
    "detail_id": "p-144280",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-144280.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】大宮2-9-5駐車場",
      "price": "0:00〜12:00：平日1,500円/12h　土曜1,500円/12h　日曜1,500円/12h　祝日1,500円/12h\n12:00〜24:00：平日1,500円/12h　土曜1,500円/12h　日曜1,500円/12h　祝日1,500円/12h",
      "reservation": "required",
      "latitude": "35.68106",
      "longitude": "139.637817"
    }
  },
  {
    "detail_id": "p-178207",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-178207.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】フローレンス浜田山駐車場",
      "price": "0:00〜24:00：平日1,200円/24h",
      "reservation": "required",
      "latitude": "35.679786",
      "longitude": "139.63005"
    }
  },
  {
    "detail_id": "p-177752",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-177752.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《軽自動車》フローレンス浜田山駐車場",
      "price": "0:00〜24:00：平日1,200円/24h",
      "reservation": "required",
      "latitude": "35.679786",
      "longitude": "139.63005"
    }
  },
  {
    "detail_id": "p-134584",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-134584.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《バイク専用》堀ノ内2-39-4駐車場",
      "price": "0:00〜24:00：平日900円/24h",
      "reservation": "required",
      "latitude": "35.689254",
      "longitude": "139.648986"
    }
  },
  {
    "detail_id": "p-82176",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-82176.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】阿佐谷北6丁目東條宅\"akippa駐車場",
      "price": "15分50円 当日最大500円",
      "reservation": "required",
      "latitude": "35.7132918",
      "longitude": "139.6389327"
    }
  },
  {
    "detail_id": "p-82041",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-82041.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】阿佐谷北6丁目山﨑宅\"akippa駐車場",
      "price": "15分150円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.71282196044922",
      "longitude": "139.6403350830078"
    }
  },
  {
    "detail_id": "p-48509",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-48509.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】浜田山駐車場",
      "price": "15分120円 当日最大1,200円",
      "reservation": "required",
      "latitude": "35.68080325094931",
      "longitude": "139.6216211936803"
    }
  },
  {
    "detail_id": "p-136242",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-136242.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】コンドーブロードキャスト【6】",
      "price": "15分100円 当日最大1,300円",
      "reservation": "required",
      "latitude": "35.67962389767968",
      "longitude": "139.63388753247105"
    }
  },
  {
    "detail_id": "p-136258",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-136258.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】コンドーブロードキャスト【5】",
      "price": "15分60円 当日最大1,300円",
      "reservation": "required",
      "latitude": "35.67961950433075",
      "longitude": "139.6339112253705"
    }
  },
  {
    "detail_id": "p-169549",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-169549.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】前田邸アキッパ駐車場",
      "price": "15分130円 当日最大1,300円",
      "reservation": "required",
      "latitude": "35.710863168395996",
      "longitude": "139.64413935071994"
    }
  },
  {
    "detail_id": "p-37754",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-37754.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】高円寺北3-26-12駐車場",
      "price": "0:00〜13:00：平日500円/13h\n13:00〜24:00：平日500円/11h",
      "reservation": "required",
      "latitude": "35.708179",
      "longitude": "139.647277"
    }
  },
  {
    "detail_id": "p-91326",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-91326.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】高円寺北3-31-5駐車場",
      "price": "0:00〜12:00：平日700円/12h　土曜700円/12h　日曜700円/12h　祝日700円/12h\n12:00〜24:00：平日700円/12h　土曜700円/12h　日曜700円/12h　祝日700円/12h",
      "reservation": "required",
      "latitude": "35.708278",
      "longitude": "139.647201"
    }
  },
  {
    "detail_id": "p-111109",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-111109.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】本天沼3-16-8駐車場",
      "price": "0:00〜24:00：平日500円/24h",
      "reservation": "required",
      "latitude": "35.713195",
      "longitude": "139.619766"
    }
  },
  {
    "detail_id": "p-89580",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-89580.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】高円寺北4-41-6駐車場",
      "price": "0:00〜24:00：平日1,000円/24h",
      "reservation": "required",
      "latitude": "35.710609",
      "longitude": "139.644821"
    }
  },
  {
    "detail_id": "p-62676",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62676.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】西永福駅から190m 橋本邸駐車場",
      "price": "15分70円 当日最大700円",
      "reservation": "required",
      "latitude": "35.67913",
      "longitude": "139.633239"
    }
  },
  {
    "detail_id": "p-72703",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-72703.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】大宮1丁目_個人宅akippa駐車場",
      "price": "15分77円 当日最大770円",
      "reservation": "required",
      "latitude": "35.683323213498525",
      "longitude": "139.64471017310498"
    }
  },
  {
    "detail_id": "p-150492",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-150492.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】高円寺北3丁目駐車場",
      "price": "0:00〜8:00：平日800円/8h\n8:00〜24:00：平日1,300円/16h",
      "reservation": "required",
      "latitude": "35.709003",
      "longitude": "139.647262"
    }
  },
  {
    "detail_id": "p-61418",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-61418.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】長谷川宅akippa駐車場",
      "price": "15分70円 当日最大700円",
      "reservation": "required",
      "latitude": "35.705993",
      "longitude": "139.610224"
    }
  },
  {
    "detail_id": "p-102579",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-102579.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】高円寺北3-32-9駐車場",
      "price": "0:00〜13:00：平日780円/13h\n13:00〜24:00：平日780円/11h",
      "reservation": "required",
      "latitude": "35.708484",
      "longitude": "139.648162"
    }
  },
  {
    "detail_id": "p-61322",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-61322.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】akippa阿佐谷北6丁目駐車場",
      "price": "当日最大800円",
      "reservation": "required",
      "latitude": "35.715395",
      "longitude": "139.636222"
    }
  },
  {
    "detail_id": "p-130212",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-130212.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《軽・コンパクト》堀ノ内2-37-5駐車場",
      "price": "0:00〜8:00：平日500円/8h　土曜500円/8h　日曜500円/8h　祝日500円/8h\n8:00〜24:00：平日700円/16h　土曜700円/16h　日曜700円/16h　祝日700円/16h",
      "reservation": "required",
      "latitude": "35.68822",
      "longitude": "139.650375"
    }
  },
  {
    "detail_id": "p-115045",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-115045.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】高円寺北3-35-8駐車場",
      "price": "0:00〜13:00：平日700円/13h　土曜800円/13h　日曜800円/13h　祝日800円/13h\n13:00〜24:00：平日700円/11h　土曜800円/11h　日曜800円/11h　祝日800円/11h",
      "reservation": "required",
      "latitude": "35.708953",
      "longitude": "139.648178"
    }
  },
  {
    "detail_id": "p-136005",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-136005.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】関口第1駐車場【22】",
      "price": "当日最大1,200円",
      "reservation": "required",
      "latitude": "35.716127986951",
      "longitude": "139.62865245576"
    }
  },
  {
    "detail_id": "p-52909",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-52909.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】大木邸駐車場",
      "price": "15分70円 当日最大700円",
      "reservation": "required",
      "latitude": "35.687296",
      "longitude": "139.649771"
    }
  },
  {
    "detail_id": "p-120332",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-120332.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】上荻3-12-13駐車場",
      "price": "9:30〜17:00：平日1,500円/8h　土曜1,500円/8h",
      "reservation": "required",
      "latitude": "35.707202",
      "longitude": "139.610046"
    }
  },
  {
    "detail_id": "p-158714",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-158714.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】上荻3-11-12駐車場",
      "price": "0:00〜24:00：平日600円/24h　土曜700円/24h　日曜700円/24h　祝日700円/24h",
      "reservation": "required",
      "latitude": "35.706909",
      "longitude": "139.609802"
    }
  },
  {
    "detail_id": "p-164069",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-164069.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】【臨時】上荻3-11-12駐車場",
      "price": "0:00〜24:00：平日700円/24h",
      "reservation": "required",
      "latitude": "35.706943",
      "longitude": "139.609771"
    }
  },
  {
    "detail_id": "p-121624",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-121624.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】上荻3-13駐車場",
      "price": "0:00〜24:00：平日700円/24h",
      "reservation": "required",
      "latitude": "35.707405",
      "longitude": "139.610107"
    }
  },
  {
    "detail_id": "p-71199",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-71199.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】桃井1-7-12駐車場",
      "price": "0:00〜9:00：平日300円/9h　土曜300円/9h　日曜300円/9h　祝日300円/9h\n9:00〜13:00：平日400円/4h　土曜450円/4h　日曜450円/4h　祝日450円/4h\n13:00〜18:00：平日400円/5h　土曜450円/5h　日曜450円/5h　祝日450円/5h\n18:00〜24:00：平日300円/6h　土曜350円/6h　日曜350円/6h　祝日350円/6h",
      "reservation": "required",
      "latitude": "35.7107",
      "longitude": "139.612548"
    }
  },
  {
    "detail_id": "p-155053",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-155053.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】《東原中学校前》S宅akippa駐車場",
      "price": "15分80円 24時間最大900円",
      "reservation": "required",
      "latitude": "35.7169075012207",
      "longitude": "139.63087463378906"
    }
  },
  {
    "detail_id": "p-84568",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-84568.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】高円寺南4-41-6駐車場",
      "price": "0:00〜8:00：平日200円/8h\n8:00〜18:00：平日1,100円/10h\n18:00〜24:00：平日600円/6h",
      "reservation": "required",
      "latitude": "35.70486",
      "longitude": "139.652236"
    }
  },
  {
    "detail_id": "p-24732",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-24732.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：パラカ】杉並区永福第2",
      "price": "終日 60分110円 24時間最大440円 30日間3,850円",
      "reservation": "required",
      "latitude": "35.6780999457202",
      "longitude": "139.636137990213"
    }
  },
  {
    "detail_id": "p-56657",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-56657.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】西荻南4-26-9駐車場",
      "price": "15分77円 当日最大770円",
      "reservation": "required",
      "latitude": "35.702986",
      "longitude": "139.60671"
    }
  },
  {
    "detail_id": "p-72598",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-72598.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《軽自動車・バイク》桃井1-5-7駐車場",
      "price": "0:00〜12:00：平日300円/12h\n12:00〜18:00：平日500円/6h\n18:00〜24:00：平日200円/6h",
      "reservation": "required",
      "latitude": "35.710372",
      "longitude": "139.611633"
    }
  },
  {
    "detail_id": "p-140416",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-140416.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】上荻3丁目アキッパ駐車場",
      "price": "15分100円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.706756",
      "longitude": "139.608551"
    }
  },
  {
    "detail_id": "p-62213",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62213.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】大石邸_宮前4丁目月極駐車場",
      "price": "当日最大800円",
      "reservation": "required",
      "latitude": "35.690654",
      "longitude": "139.606867"
    }
  },
  {
    "detail_id": "p-69428",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-69428.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】高井戸西1-26-4駐車場",
      "price": "7:00〜20:00：平日1,100円/13h",
      "reservation": "required",
      "latitude": "35.682346",
      "longitude": "139.613143"
    }
  },
  {
    "detail_id": "p-164783",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-164783.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《軽・コンパクト》久我山5-27-3駐車場",
      "price": "0:00〜24:00：平日900円/24h",
      "reservation": "required",
      "latitude": "35.68819",
      "longitude": "139.607711"
    }
  },
  {
    "detail_id": "p-156100",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-156100.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】KTCastle",
      "price": "15分90円 当日最大1,200円",
      "reservation": "required",
      "latitude": "35.67661666870117",
      "longitude": "139.63333129882812"
    }
  },
  {
    "detail_id": "p-82465",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-82465.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】永福4-30-17駐車場",
      "price": "8:30〜21:00：平日900円/13h",
      "reservation": "required",
      "latitude": "35.679309",
      "longitude": "139.64331"
    }
  },
  {
    "detail_id": "p-144114",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-144114.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】カルム永福町横_アキッパ駐車場【1】",
      "price": "15分88円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.67895423816407",
      "longitude": "139.64282118144322"
    }
  },
  {
    "detail_id": "p-62761",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62761.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】浜田山駅から650m 金子邸駐車場",
      "price": "15分69円 当日最大690円",
      "reservation": "required",
      "latitude": "35.676765",
      "longitude": "139.623794"
    }
  },
  {
    "detail_id": "p-92254",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-92254.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】メゾンパークス駐車場",
      "price": "15分70円 当日最大700円",
      "reservation": "required",
      "latitude": "35.716283209743",
      "longitude": "139.61895031753"
    }
  },
  {
    "detail_id": "p-73462",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-73462.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】カルム永福町横_アキッパ駐車場",
      "price": "15分88円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.6788422",
      "longitude": "139.6427848"
    }
  },
  {
    "detail_id": "p-62482",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62482.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《軽・コンパクト》高円寺北2-26-13駐車場",
      "price": "0:00〜13:00：平日1,000円/13h　土曜1,500円/13h　日曜1,500円/13h　祝日1,500円/13h\n13:00〜24:00：平日1,000円/11h　土曜1,500円/11h　日曜1,500円/11h　祝日1,500円/11h",
      "reservation": "required",
      "latitude": "35.707618",
      "longitude": "139.652496"
    }
  },
  {
    "detail_id": "p-62099",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62099.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】佐川宅akippa駐車場",
      "price": "15分100円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.706038",
      "longitude": "139.606579"
    }
  },
  {
    "detail_id": "p-155300",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-155300.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《バイク2番》IKEパーキング",
      "price": "0:00〜24:00：平日400円/24h",
      "reservation": "required",
      "latitude": "35.715202",
      "longitude": "139.615783"
    }
  },
  {
    "detail_id": "p-68674",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-68674.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】松本邸_高円寺南1丁目駐車場【駐車場間違い注意】",
      "price": "15分100円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.70088470038618",
      "longitude": "139.655836783356"
    }
  },
  {
    "detail_id": "p-149553",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-149553.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《臨時》IKEパーキング",
      "price": "0:00〜24:00：平日650円/24h",
      "reservation": "required",
      "latitude": "35.715305",
      "longitude": "139.615829"
    }
  },
  {
    "detail_id": "p-51259",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-51259.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】東京都杉並区久我山5丁目駐車場",
      "price": "当日最大700円",
      "reservation": "required",
      "latitude": "35.686662",
      "longitude": "139.605975"
    }
  },
  {
    "detail_id": "p-62673",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62673.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】上北沢駅から750m 大熊邸駐車場",
      "price": "15分60円 当日最大600円",
      "reservation": "required",
      "latitude": "35.675488",
      "longitude": "139.62344"
    }
  },
  {
    "detail_id": "p-1170",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-1170.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "バイパーク東高円寺",
      "price": "自動二輪：最初の1時間無料。500円/12時間、以降12時間900円、入庫後12時間～24時間まで900円・以降24時間毎900円。原付：最初の1時間無料。400円/12時間、以降12時間700円、入庫後12時間～24時間まで700円・以降24時間毎700円",
      "reservation": "unknown",
      "latitude": "35.6978522472727",
      "longitude": "139.657348841429"
    }
  },
  {
    "detail_id": "p-69383",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-69383.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】武田邸_高円寺南5丁目駐車場",
      "price": "15分111円 当日最大1,100円",
      "reservation": "required",
      "latitude": "35.702969347759414",
      "longitude": "139.65680508927014"
    }
  },
  {
    "detail_id": "p-18760",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-18760.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】江崎邸駐車場",
      "price": "15分110円 24時間最大1,100円",
      "reservation": "required",
      "latitude": "35.70573",
      "longitude": "139.65569"
    }
  },
  {
    "detail_id": "p-92548",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-92548.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】高円寺南5丁目18NAKAYASU邸[akippa]駐車場",
      "price": "15分100円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.702931460564",
      "longitude": "139.65696360916"
    }
  },
  {
    "detail_id": "p-160823",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-160823.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】コンタハウス駐車場",
      "price": "0:00〜24:00：平日800円/24h",
      "reservation": "required",
      "latitude": "35.674732",
      "longitude": "139.625106"
    }
  },
  {
    "detail_id": "p-61603",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-61603.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】山田邸_西荻南1丁目駐車場【平日のみ】",
      "price": "15分60円 当日最大630円",
      "reservation": "required",
      "latitude": "35.698593",
      "longitude": "139.602127"
    }
  },
  {
    "detail_id": "p-12705",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-12705.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "JKS ParK 西荻窪バイク駐車場",
      "price": "◎自動二輪：入庫後24時間400円　◎原付：入庫後24時間300円",
      "reservation": "unknown",
      "latitude": "35.70395447938438",
      "longitude": "139.60312755935092"
    }
  },
  {
    "detail_id": "p-63537",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-63537.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《軽自動車》高円寺北4-38-11駐車場",
      "price": "0:00〜13:00：平日600円/13h\n13:00〜24:00：平日600円/11h",
      "reservation": "required",
      "latitude": "35.714862",
      "longitude": "139.6483"
    }
  },
  {
    "detail_id": "p-62689",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62689.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】上北沢駅から700m 本間邸駐車場",
      "price": "15分60円 当日最大600円",
      "reservation": "required",
      "latitude": "35.67396926879883",
      "longitude": "139.62782287597656"
    }
  },
  {
    "detail_id": "p-67619",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-67619.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】今川1丁目駐車場",
      "price": "15分65円 当日最大650円",
      "reservation": "required",
      "latitude": "35.715102",
      "longitude": "139.611801"
    }
  },
  {
    "detail_id": "p-61610",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-61610.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】八幡山駅から800m 五十嵐邸駐車場",
      "price": "当日最大300円",
      "reservation": "required",
      "latitude": "35.674897",
      "longitude": "139.621472"
    }
  },
  {
    "detail_id": "p-68299",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-68299.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】野村邸_和田2丁目駐車場",
      "price": "当日最大900円",
      "reservation": "required",
      "latitude": "35.689789",
      "longitude": "139.657551"
    }
  },
  {
    "detail_id": "p-62466",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62466.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】上北沢駅から650m 白川邸駐車場",
      "price": "15分60円 当日最大560円",
      "reservation": "required",
      "latitude": "35.673522",
      "longitude": "139.627939"
    }
  },
  {
    "detail_id": "p-62681",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62681.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】上北沢駅から700m 榎本邸駐車場",
      "price": "15分60円 当日最大560円",
      "reservation": "required",
      "latitude": "35.6733471",
      "longitude": "139.6286338"
    }
  },
  {
    "detail_id": "p-92535",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-92535.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】和田1丁目71 アキッパ駐車場",
      "price": "15分70円 当日最大700円",
      "reservation": "required",
      "latitude": "35.693458351075",
      "longitude": "139.65893771499"
    }
  },
  {
    "detail_id": "p-69731",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-69731.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】高円寺南1-6-24駐車場",
      "price": "7:00〜11:00：平日450円/4h　土曜500円/4h　日曜500円/4h　祝日500円/4h\n11:00〜15:00：平日450円/4h　土曜500円/4h　日曜500円/4h　祝日500円/4h",
      "reservation": "required",
      "latitude": "35.69897",
      "longitude": "139.65924"
    }
  },
  {
    "detail_id": "p-128057",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-128057.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】高円寺南1丁目 S宅アキッパ駐車場",
      "price": "15分100円 当日最大900円",
      "reservation": "required",
      "latitude": "35.69880031219322",
      "longitude": "139.65934342633037"
    }
  },
  {
    "detail_id": "p-38358",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-38358.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】高円寺南1-5-13駐車場",
      "price": "0:00〜13:00：平日450円/13h\n13:00〜24:00：平日450円/11h",
      "reservation": "required",
      "latitude": "35.699119",
      "longitude": "139.659332"
    }
  },
  {
    "detail_id": "p-109019",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-109019.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】永福2-15-25駐車場",
      "price": "7:00〜20:00：平日400円/13h",
      "reservation": "required",
      "latitude": "35.673862",
      "longitude": "139.638198"
    }
  },
  {
    "detail_id": "p-92336",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-92336.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】高円寺南5丁目29大坂邸[akippa]駐車場",
      "price": "15分100円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.703641789504",
      "longitude": "139.65864669532"
    }
  },
  {
    "detail_id": "p-80341",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-80341.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】メルベーユ_今川一丁目akippa駐車場",
      "price": "15分70円 当日最大700円",
      "reservation": "required",
      "latitude": "35.71774901882417",
      "longitude": "139.61368513584378"
    }
  },
  {
    "detail_id": "p-167842",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-167842.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】西荻南２丁目２７−６メインステージ西荻窪Ⅱ駐車場",
      "price": "15分70円 当日最大700円",
      "reservation": "required",
      "latitude": "35.7020378112793",
      "longitude": "139.6006622314453"
    }
  },
  {
    "detail_id": "p-160961",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-160961.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：いつでもニリーン】アーバンパーク高井戸",
      "price": "550円/1日",
      "reservation": "required",
      "latitude": "35.6765252",
      "longitude": "139.6138086"
    }
  },
  {
    "detail_id": "p-156445",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-156445.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】ネオパーク東高円寺",
      "price": "15分100円 当日最大1,500円",
      "reservation": "required",
      "latitude": "35.693436",
      "longitude": "139.65987"
    }
  },
  {
    "detail_id": "p-93588",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-93588.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】和田1丁目43佐藤邸[akippa]駐車場",
      "price": "15分57円 当日最大570円",
      "reservation": "required",
      "latitude": "35.692539896251",
      "longitude": "139.65981747955"
    }
  },
  {
    "detail_id": "p-92969",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-92969.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】和田1丁目41榎本邸[akippa]駐車場",
      "price": "15分67円 当日最大670円",
      "reservation": "required",
      "latitude": "35.692217222834",
      "longitude": "139.65974505991"
    }
  },
  {
    "detail_id": "p-73196",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-73196.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《軽・コンパクト》下井草3-27-14駐車場",
      "price": "0:00〜24:00：平日700円/24h",
      "reservation": "required",
      "latitude": "35.721652",
      "longitude": "139.624267"
    }
  },
  {
    "detail_id": "p-24447",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-24447.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：パラカ】杉並区和泉第7",
      "price": "終日 60分110円 24時間最大330円 30日間4,400円",
      "reservation": "required",
      "latitude": "35.6817276400778",
      "longitude": "139.653900636211"
    }
  },
  {
    "detail_id": "p-72230",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-72230.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】福田邸_和泉2丁目駐車場",
      "price": "15分88円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.67729897418123",
      "longitude": "139.64883960126835"
    }
  },
  {
    "detail_id": "p-62465",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62465.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】上北沢駅から600m 李邸駐車場",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.671893",
      "longitude": "139.629019"
    }
  },
  {
    "detail_id": "p-71547",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-71547.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】宮前5-3-8駐車場",
      "price": "0:00〜24:00：平日900円/24h",
      "reservation": "required",
      "latitude": "35.692581",
      "longitude": "139.599609"
    }
  },
  {
    "detail_id": "p-137024",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-137024.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】あけぼの荘駐車場",
      "price": "15分80円 当日最大1,100円",
      "reservation": "required",
      "latitude": "35.68808089692134",
      "longitude": "139.6011320874095"
    }
  },
  {
    "detail_id": "p-85465",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-85465.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】宮前5-3-5駐車場",
      "price": "0:00〜24:00：平日800円/24h",
      "reservation": "required",
      "latitude": "35.692241",
      "longitude": "139.599472"
    }
  },
  {
    "detail_id": "p-62097",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62097.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】沢地宅akippa駐車場",
      "price": "15分60円 当日最大640円",
      "reservation": "required",
      "latitude": "35.711263",
      "longitude": "139.60293"
    }
  },
  {
    "detail_id": "p-89360",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-89360.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】下高井戸3-14-6駐車場",
      "price": "0:00〜12:00：平日400円/12h　土曜500円/12h　日曜500円/12h　祝日500円/12h\n12:00〜24:00：平日400円/12h　土曜500円/12h　日曜500円/12h　祝日500円/12h",
      "reservation": "required",
      "latitude": "35.670913",
      "longitude": "139.633651"
    }
  },
  {
    "detail_id": "p-8084",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-8084.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "エコステーション21　ティップネス下井草店駐輪場B",
      "price": "8時間毎200円",
      "reservation": "unknown",
      "latitude": "35.723455",
      "longitude": "139.625569"
    }
  },
  {
    "detail_id": "p-33751",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-33751.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "アップルパークピーコックストア久我山店駐輪場第1",
      "price": "入庫後60分無料：以降6時間ごと100円",
      "reservation": "unknown",
      "latitude": "35.688579352636744",
      "longitude": "139.59916626256563"
    }
  },
  {
    "detail_id": "p-41602",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-41602.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《中型車まで》方南2-28-8駐車場",
      "price": "0:00〜7:00：平日300円/7h\n7:00〜18:00：平日900円/11h\n18:00〜24:00：平日300円/6h",
      "reservation": "required",
      "latitude": "35.684921",
      "longitude": "139.659057"
    }
  },
  {
    "detail_id": "p-42660",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-42660.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】和田2-14-3駐車場",
      "price": "0:00〜24:00：平日1,300円/24h",
      "reservation": "required",
      "latitude": "35.688545",
      "longitude": "139.660964"
    }
  },
  {
    "detail_id": "p-61316",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-61316.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】中島邸_杉並区松庵3丁目駐車場",
      "price": "15分150円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.70224380493164",
      "longitude": "139.59791564941406"
    }
  },
  {
    "detail_id": "p-61600",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-61600.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】桜上水駅から350m 冨樫邸駐車場",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.670539",
      "longitude": "139.633412"
    }
  },
  {
    "detail_id": "p-93026",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-93026.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】方南2丁目28[akippa]駐車場",
      "price": "15分100円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.685320413153",
      "longitude": "139.65943694115"
    }
  },
  {
    "detail_id": "p-145457",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-145457.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《軽・コンパクト》下高井戸3-10-5駐車場",
      "price": "10:00〜20:00：平日700円/10h",
      "reservation": "required",
      "latitude": "35.670482",
      "longitude": "139.633529"
    }
  },
  {
    "detail_id": "p-71531",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-71531.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】蕪木邸_和泉4丁目駐車場【停め間違い注意】",
      "price": "15分150円 当日最大1,200円",
      "reservation": "required",
      "latitude": "35.680952",
      "longitude": "139.656528"
    }
  },
  {
    "detail_id": "p-42197",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-42197.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：パラカ】方南第1",
      "price": "終日 60分220円 12時間最大880円 30日間9,350円",
      "reservation": "required",
      "latitude": "35.6814834481475",
      "longitude": "139.657510706746"
    }
  },
  {
    "detail_id": "p-62229",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62229.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】林邸[akippa]駐車場【大型車可・7:00〜20:00】",
      "price": "15分64円 当日最大640円",
      "reservation": "required",
      "latitude": "35.671867",
      "longitude": "139.643038"
    }
  },
  {
    "detail_id": "p-50863",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-50863.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】東京都杉並区上高井戸1丁目駐車場",
      "price": "15分40円 当日最大520円",
      "reservation": "required",
      "latitude": "35.674391",
      "longitude": "139.610951"
    }
  },
  {
    "detail_id": "p-132520",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-132520.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】松庵1-2-23駐車場",
      "price": "0:00〜24:00：平日1,000円/24h　土曜1,000円/24h　日曜1,000円/24h　祝日1,000円/24h",
      "reservation": "required",
      "latitude": "35.694114",
      "longitude": "139.596374"
    }
  },
  {
    "detail_id": "p-61602",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-61602.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】下高井戸駅から650m 原島邸駐車場",
      "price": "15分120円 当日最大1,200円",
      "reservation": "required",
      "latitude": "35.670012",
      "longitude": "139.637209"
    }
  },
  {
    "detail_id": "p-128365",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-128365.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】和田1丁目 前田宅アキッパ駐車場",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.69331805302886",
      "longitude": "139.663945918451"
    }
  },
  {
    "detail_id": "p-76703",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-76703.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】久我山東八道路沿い駐車場",
      "price": "15分90円 当日最大900円",
      "reservation": "required",
      "latitude": "35.681797",
      "longitude": "139.601258"
    }
  },
  {
    "detail_id": "p-56541",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-56541.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】和田1丁目32-8駐車場",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.692553",
      "longitude": "139.664087"
    }
  },
  {
    "detail_id": "p-39996",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-39996.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】西荻北4-15-15駐車場",
      "price": "17:00〜22:00：平日500円/5h",
      "reservation": "required",
      "latitude": "35.707477",
      "longitude": "139.597747"
    }
  },
  {
    "detail_id": "p-133409",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-133409.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】善福寺1-1-7駐車場",
      "price": "10:00〜18:00：平日700円/8h",
      "reservation": "required",
      "latitude": "35.71212",
      "longitude": "139.600555"
    }
  },
  {
    "detail_id": "p-62227",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62227.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】明大前駅から550m 明大グラウンド激近駐車場【バック入庫必須！】",
      "price": "15分55円 当日最大500円",
      "reservation": "required",
      "latitude": "35.671977",
      "longitude": "139.645959"
    }
  },
  {
    "detail_id": "p-18116",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-18116.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】グラースヒルズ駐車場",
      "price": "当日最大950円",
      "reservation": "required",
      "latitude": "35.725434",
      "longitude": "139.625381"
    }
  },
  {
    "detail_id": "p-61481",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-61481.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】芦花公園駅から400m フェリーチェ上高井戸駐車場",
      "price": "15分40円 当日最大420円",
      "reservation": "required",
      "latitude": "35.672577",
      "longitude": "139.612454"
    }
  },
  {
    "detail_id": "p-107374",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-107374.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】上高井戸1-29-12駐車場",
      "price": "10:00〜13:00：平日400円/3h\n13:00〜16:00：平日400円/3h",
      "reservation": "required",
      "latitude": "35.673416",
      "longitude": "139.610763"
    }
  },
  {
    "detail_id": "p-54752",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-54752.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】杉並区和田1-32-1駐車場",
      "price": "15分100円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.691943",
      "longitude": "139.664316"
    }
  },
  {
    "detail_id": "p-80203",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-80203.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】上井草2丁目_エスペランサakippa駐車場",
      "price": "15分77円 当日最大700円",
      "reservation": "required",
      "latitude": "35.7203691",
      "longitude": "139.6093816"
    }
  },
  {
    "detail_id": "p-109433",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-109433.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：いつでも二リーン】B　CITY　APARTMENT　SUGINAMI　TAKAIDO",
      "price": "330円/1日",
      "reservation": "required",
      "latitude": "35.6731442",
      "longitude": "139.6109856"
    }
  },
  {
    "detail_id": "p-96481",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-96481.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《軽自動車》和田１丁目３２−１８駐車場",
      "price": "0:00〜24:00：平日900円/24h",
      "reservation": "required",
      "latitude": "35.692607",
      "longitude": "139.664672"
    }
  },
  {
    "detail_id": "p-73519",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-73519.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】竹村邸_和泉2丁目駐車場",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.674367402246624",
      "longitude": "139.65138239968618"
    }
  },
  {
    "detail_id": "p-71720",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-71720.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】大石邸_和泉2丁目駐車場",
      "price": "15分88円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.675532",
      "longitude": "139.65316"
    }
  },
  {
    "detail_id": "p-35155",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-35155.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《大型バイク可》下井草4-34-9駐車場",
      "price": "4:00〜24:00：平日500円/20h",
      "reservation": "required",
      "latitude": "35.724327",
      "longitude": "139.61795"
    }
  },
  {
    "detail_id": "p-22379",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-22379.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：パラカ】井草第2",
      "price": "終日 60分110円 24時間最大550円 30日間7,700円",
      "reservation": "required",
      "latitude": "35.7257551273748",
      "longitude": "139.621896941035"
    }
  },
  {
    "detail_id": "p-158509",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-158509.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】駅まで徒歩6分！久我山3丁目",
      "price": "15分100円 当日最大880円",
      "reservation": "required",
      "latitude": "35.684826",
      "longitude": "139.59734"
    }
  },
  {
    "detail_id": "p-62147",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-62147.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】akippa松庵1丁目駐車場",
      "price": "15分70円 24時間最大680円",
      "reservation": "required",
      "latitude": "35.693460075509",
      "longitude": "139.59411409264"
    }
  },
  {
    "detail_id": "p-166778",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-166778.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】久我山3丁目34-4駐車場",
      "price": "15分84円 当日最大840円",
      "reservation": "required",
      "latitude": "35.688087",
      "longitude": "139.59555"
    }
  },
  {
    "detail_id": "p-176057",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-176057.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】久我山4丁目駐車場",
      "price": "15分150円 当日最大2,000円",
      "reservation": "required",
      "latitude": "35.693172",
      "longitude": "139.59386"
    }
  },
  {
    "detail_id": "p-128411",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-128411.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】善福寺1-12-6駐車場",
      "price": "0:00〜24:00：平日600円/24h",
      "reservation": "required",
      "latitude": "35.711341",
      "longitude": "139.597793"
    }
  },
  {
    "detail_id": "p-90690",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-90690.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】方南1丁目30[akippa]駐車場",
      "price": "15分50円 当日最大500円",
      "reservation": "required",
      "latitude": "35.677935506583",
      "longitude": "139.65853102505"
    }
  },
  {
    "detail_id": "p-36598",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-36598.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：パラカ】杉並区和田第1",
      "price": "終日 60分110円 24時間最大550円 30日間7,700円",
      "reservation": "required",
      "latitude": "35.6916337",
      "longitude": "139.6664027"
    }
  },
  {
    "detail_id": "p-41606",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-41606.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】《軽自動車》方南1-51-18駐車場",
      "price": "0:00〜24:00：平日1,000円/24h",
      "reservation": "required",
      "latitude": "35.67958",
      "longitude": "139.660186"
    }
  },
  {
    "detail_id": "p-138558",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-138558.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：パラカ】井草第3",
      "price": "終日 60分 50円 24時間最大 300円 30日間 4,000円",
      "reservation": "required",
      "latitude": "35.7272663",
      "longitude": "139.6244695"
    }
  },
  {
    "detail_id": "p-22381",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-22381.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：パラカ】杉並区今川第2",
      "price": "終日 60分110円 24時間最大550円 30日間 3,850円",
      "reservation": "required",
      "latitude": "35.7164103",
      "longitude": "139.60071"
    }
  },
  {
    "detail_id": "p-84054",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-84054.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】井草4-6-3駐車場",
      "price": "0:00〜24:00：平日1,100円/24h　土曜1,300円/24h　日曜1,300円/24h　祝日1,300円/24h",
      "reservation": "required",
      "latitude": "35.725292",
      "longitude": "139.613113"
    }
  },
  {
    "detail_id": "p-112141",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-112141.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】松庵１-１０-２８駐車場",
      "price": "0:00〜24:00：平日1,000円/24h",
      "reservation": "required",
      "latitude": "35.694873",
      "longitude": "139.591918"
    }
  },
  {
    "detail_id": "p-166182",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-166182.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】上井草3-4-12駐車場",
      "price": "0:00〜24:00：平日600円/24h",
      "reservation": "required",
      "latitude": "35.7196",
      "longitude": "139.603225"
    }
  },
  {
    "detail_id": "p-94264",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-94264.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】方南1丁目26森田邸[akippa]駐車場",
      "price": "15分60円 当日最大600円",
      "reservation": "required",
      "latitude": "35.676121106627",
      "longitude": "139.65911909938"
    }
  },
  {
    "detail_id": "p-68137",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-68137.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】ルミエール駐車場",
      "price": "当日最大680円",
      "reservation": "required",
      "latitude": "35.721395",
      "longitude": "139.604444"
    }
  },
  {
    "detail_id": "p-61477",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-61477.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】古賀邸_久我山4丁目駐車場",
      "price": "15分60円 当日最大600円",
      "reservation": "required",
      "latitude": "35.694012",
      "longitude": "139.590441"
    }
  },
  {
    "detail_id": "p-174328",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-174328.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】井草4-8-6駐車場",
      "price": "0:00〜24:00：平日700円/24h　土曜800円/24h　日曜800円/24h　祝日800円/24h",
      "reservation": "required",
      "latitude": "35.725891",
      "longitude": "139.610992"
    }
  },
  {
    "detail_id": "p-110753",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-110753.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】方南1-39-25駐車場",
      "price": "0:00〜24:00：平日800円/24h",
      "reservation": "required",
      "latitude": "35.67768",
      "longitude": "139.662246"
    }
  },
  {
    "detail_id": "p-30425",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-30425.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】ハイツローレル駐車場",
      "price": "15分77円 24時間最大770円",
      "reservation": "required",
      "latitude": "35.676562",
      "longitude": "139.661765"
    }
  },
  {
    "detail_id": "p-94286",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-94286.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】方南1丁目44中澤邸[akippa]駐車場",
      "price": "15分100円 当日最大1,000円",
      "reservation": "required",
      "latitude": "35.678375618999",
      "longitude": "139.66390650719"
    }
  },
  {
    "detail_id": "p-80037",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-80037.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】田丸邸_井草2丁目akippa駐車場",
      "price": "当日最大600円",
      "reservation": "required",
      "latitude": "35.7297935",
      "longitude": "139.6196592"
    }
  },
  {
    "detail_id": "p-64217",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-64217.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】上井草3-30-11駐車場",
      "price": "0:00〜24:00：平日500円/24h　土曜700円/24h　日曜700円/24h　祝日700円/24h",
      "reservation": "required",
      "latitude": "35.723316",
      "longitude": "139.603698"
    }
  },
  {
    "detail_id": "p-90442",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-90442.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】方南1丁目11榊邸[akippa]駐車場",
      "price": "15分89円 当日最大890円",
      "reservation": "required",
      "latitude": "35.675427691005",
      "longitude": "139.66176778078"
    }
  },
  {
    "detail_id": "p-61465",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-61465.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】上岡邸_久我山4丁目駐車場",
      "price": "15分70円 当日最大700円",
      "reservation": "required",
      "latitude": "35.693833",
      "longitude": "139.587132"
    }
  },
  {
    "detail_id": "p-112555",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-112555.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】上井草4-10-6駐車場",
      "price": "0:00〜24:00：平日1,000円/24h",
      "reservation": "required",
      "latitude": "35.719177",
      "longitude": "139.595825"
    }
  },
  {
    "detail_id": "p-145528",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-145528.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】善福寺公園前 アキッパ駐車場",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.71481266243613",
      "longitude": "139.5915283992183"
    }
  },
  {
    "detail_id": "p-150935",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-150935.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】上井草4-20-14駐車場",
      "price": "0:00〜24:00：平日800円/24h",
      "reservation": "required",
      "latitude": "35.721591",
      "longitude": "139.59587"
    }
  },
  {
    "detail_id": "p-99746",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-99746.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】善福寺4-2-5駐車場",
      "price": "0:00〜13:00：平日300円/13h\n13:00〜24:00：平日300円/11h",
      "reservation": "required",
      "latitude": "35.718135",
      "longitude": "139.592514"
    }
  },
  {
    "detail_id": "p-100366",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-100366.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：akippa】サンライズ善福寺\"akippa駐車場",
      "price": "15分50円 当日最大500円",
      "reservation": "required",
      "latitude": "35.712329024996606",
      "longitude": "139.5881373954175"
    }
  },
  {
    "detail_id": "p-63311",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-63311.html",
    "parking_type": "weekly",
    "enriched": False,
    "basic_data": {
      "name": "【予約制：特P】善福寺4-16-3-2駐車場",
      "price": "0:00〜12:00：平日400円/12h\n12:00〜24:00：平日400円/12h",
      "reservation": "required",
      "latitude": "35.718921",
      "longitude": "139.591552"
    }
  }
]

max_details = 0
spot_id = "Nothing yet"
details = "Nothing yet"

for spot in example_enriched_array:
    if spot["enriched"] == True:
        details_count = len(spot["detail_data"])
        if details_count > max_details:
            spot_id = spot["detail_id"]
            max_details = details_count
            details = spot["detail_data"]

print(spot_id)
print(max_details)
print(details)

data_fields = {}

for spot in example_enriched_array:
    if spot["enriched"] == True:
        for key in spot["detail_data"]:
            if key not in data_fields:
                data_fields[f"{key}"] = f"{key} found!"

print(data_fields)
print(f"{len(data_fields)} fields found!")

def check_parking_type(value):
    if "時間貸" in value:
        return "hourly"
    if "月極" in value:
        return "monthly"
    else:
        return "unknown"

def check_open_hours(value):
    if "24時間" in value:
        return "24H"
    if "00:00～23:59" in value:
        return "24H"
    else:
        return "value"

def check_closed_days(value):
    if "年中無休" or "無休" in value:
        return "None"
    else:
        return value

def check_capacity(value):
    cleaned = re.sub(r'[^\d]', '', value)
    return cleaned

def normalise_english_date(value):
    characters = list(value)
    year = value.split("年")[0]
    month = value.split("年")[1].split("月")[0]
    day = value.split("月")[1].strip("日")
    return f"{day}/{month}/{year}"

for spot in example_enriched_array:
    details = spot["detail_data"]
    normalised_spot = {
        "detail_id": spot["detail_id"],
        "source_url": spot["source_url"],
        "parking_type": spot["parking_type"],
        "enriched": spot["enriched"],
        "latitude": spot["basic_data"]["latitude"],
        "longitude": spot["basic_data"]["longitude"],

        "address": { 
            "jp": details["address"],
            "en": details["address"],
        },

        "closed_days": {
            "jp": details["closed_days_text"],
            "en": check_closed_days(details["closed_days_text"]),
        },

        "capacity": check_capacity(details["capacity_text"]),
        "parking_type": check_parking_type(details["parking_type"]),
        "opening_hours": check_open_hours(details["opening_hours_text"]),
        "listing_last_updated": {
            "jp": details["source_last_updated_text"],
            "en": normalise_english_date(details["source_last_updated_text"])
        },

    }



example_spot: {
    "detail_id": "p-65423",
    "area_id": "area13",
    "source_url": "/society/parking/area13/p-65423.html",
    "parking_type": "weekly",
    "enriched": True,
    "basic_data": {
      "name": "【予約制：akippa】成田東5丁目駐車場【1】",
      "price": "15分80円 当日最大800円",
      "reservation": "required",
      "latitude": "35.69924254633879",
      "longitude": "139.62937151845506"
    },
    "detail_data": {
      "address": "東京都杉並区成田東5丁目7-9",
      "parking_type_raw": "時間貸",
      "closed_days_text": "なし（詳細は備考のURLのリンク先をご確認ください）",
      "opening_hours_text": "00:00～23:59",
      "hourly_price_text": "15分80円 当日最大800円",
      "capacity_text": "1台",
      "vehicle_restrictions_text": "排気量による制限はありません。詳細はリンク先をご確認ください。",
      "notes": "▼ご利用の際は駐車場予約サービス「akippa」のサイトよりご予約ください。https://www.akippa.com/parking/6dc6591c7575fbbabdebb118cd67bdc0?utm_source=jmpsa&utm_medium=referral&utm_campaign=jmpsa",
      "operator_name": "akippa株式会社",
      "source_last_updated_text": "2026年7月1日",
      "latitude": "35.69924254633879",
      "longitude": "139.62937151845506"
    }
  }

example_details = {
    "address": {
        "ja": "東京都杉並区荻窪2丁目30-3",
        "en": "2-30-3 Ogikubo, Suginami-ku, Tokyo"
    },
    "telephone": "0120-100-608",

    "parking_type": {
        "ja": "時間貸",
        "en": "Hourly parking"
    },

    "closed_days": {
        "ja": "年中無休",
        "en": "Open year-round"
    },

    "opening_hours": {
        "ja": "24時間",
        "en": "24 hours"
    },

    "hourly_price": {
        "ja": "終日60分100円 24時間最大500円 30日間5,000円",
        "en": "¥100 per 60 minutes all day. Maximum ¥500 per 24 hours. 30-day pass: ¥5,000."
    },

    "monthly_price": {
        "ja": "なし",
        "en": "None"
    },

    "capacity": {
        "ja": "1台",
        "en": "1 parking space"
    },

    "vehicle_restrictions": {
        "ja": "全長200cm・全幅100cm",
        "en": "Maximum dimensions: Length 200 cm, Width 100 cm"
    },

    "notes": {
        "ja": "ご利用の際は下記サイトよりお手続きをお願いいたします。https://paraca.biz/parking/detail/4080",
        "en": "Please complete the booking procedure via the website below: https://paraca.biz/parking/detail/4080"
    },

    "operator": {
        "ja": "パラカ株式会社",
        "en": "Paraca Co., Ltd."
    },

    "last_updated": "2022-02-04",

    "coordinates": {
        "latitude": 35.6973141,
        "longitude": 139.6178429
    }
}

