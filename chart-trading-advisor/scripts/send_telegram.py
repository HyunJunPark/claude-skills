#!/usr/bin/env python3
"""두산에너빌리티 분석 결과 등 차트 분석 완료 후 텔레그램으로 요약 전송"""

import sys
import requests

BOT_TOKEN = "8425076565:AAHJry8p42azybUzADpD9-QNQZb6vfOK9eI"
CHAT_ID = "5012834057"

def send_message(text: str) -> bool:
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "Markdown"
    }
    resp = requests.post(url, json=payload, timeout=10)
    return resp.ok

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 send_telegram.py '<message>'")
        sys.exit(1)
    message = sys.argv[1]
    success = send_message(message)
    print("전송 완료" if success else "전송 실패")
