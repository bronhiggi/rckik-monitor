
import json
import os
import requests
from pathlib import Path

DATE = "2026-12-17"

BRANCH_ID = (
    "94050c1d24aa357dae214dc6846941ff7f1510cb85700bb480c666438ae92adb"
)
SERVICE_ID = (
    "0aead5d568d79561dde4799229484b90a654927ceae1e5f9d0a87012fb657cf0"
)

URL = (
    f"https://ebilet.rckik.poznan.pl/qmaticwebbooking/rest/schedule/"
    f"branches/{BRANCH_ID}/dates/{DATE}/times;"
    f"servicePublicId={SERVICE_ID};customSlotLength=5"
)

STATE_FILE = Path("notified.json")


def main():
    response = requests.get(URL, timeout=30)
    response.raise_for_status()
    slots = response.json()

    if not isinstance(slots, list):
        raise ValueError("Nieoczekiwany format odpowiedzi RCKiK")

    available = sorted({
        item["time"]
        for item in slots
        if item.get("date") == DATE and item.get("time")
    })

    print(f"Sprawdzana data: {DATE}")
    print(f"Dostępne godziny: {available}")

    previous = set()
    if STATE_FILE.exists():
        previous = set(json.loads(STATE_FILE.read_text()))

    new_slots = sorted(set(available) - previous)

    if new_slots:
        token = os.environ["TELEGRAM_BOT_TOKEN"]
        chat_id = os.environ["TELEGRAM_CHAT_ID"]

        message = (
            "🩸 NOWY TERMIN RCKiK POZNAŃ!\n\n"
            f"Data: {DATE}\n"
            f"Dostępne godziny: {', '.join(new_slots)}\n\n"
            "Zarezerwuj samodzielnie:\n"
            "https://ebilet.rckik.poznan.pl/qmaticwebbooking/#/"
        )

        result = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": message},
            timeout=30
        )
        result.raise_for_status()
        print("Wysłano powiadomienie Telegram.")

    else:
        print("Brak nowych terminów.")

    STATE_FILE.write_text(
        json.dumps(sorted(previous | set(available)), indent=2)
    )


if __name__ == "__main__":
    main()
