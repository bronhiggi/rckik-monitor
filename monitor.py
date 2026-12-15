
import json
import os
import requests
from pathlib import Path

DATES = ["2026-12-16", "2026-12-17", "2026-12-21", "2026-12-22"]

BRANCH_ID = (
    "94050c1d24aa357dae214dc6846941ff7f1510cb85700bb480c666438ae92adb"
)
SERVICE_ID = (
    "0aead5d568d79561dde4799229484b90a654927ceae1e5f9d0a87012fb657cf0"
)

STATE_FILE = Path("notified.json")


def main():
    previous = {}

    if STATE_FILE.exists():
        saved = json.loads(STATE_FILE.read_text())
        if isinstance(saved, dict):
            previous = {
                date: set(times)
                for date, times in saved.items()
            }
        elif isinstance(saved, list):
            previous["2026-12-17"] = set(saved)

    current_state = {}
    new_slots = {}

    for date in DATES:
        url = (
            "https://ebilet.rckik.poznan.pl/qmaticwebbooking/rest/schedule/"
            f"branches/{BRANCH_ID}/dates/{date}/times;"
            f"servicePublicId={SERVICE_ID};customSlotLength=5"
        )

        response = requests.get(url, timeout=30)
        response.raise_for_status()
        slots = response.json()

        if not isinstance(slots, list):
            raise ValueError("Nieoczekiwany format odpowiedzi RCKiK")

        available = sorted({
            item["time"]
            for item in slots
            if item.get("date") == date and item.get("time")
        })

        print(f"Data: {date} | Dostępne godziny: {available}")

        old = previous.get(date, set())
        new = sorted(set(available) - old)

        if new:
            new_slots[date] = new

        current_state[date] = sorted(old | set(available))

    if new_slots:
        message = "🩸 NOWE TERMINY RCKiK POZNAŃ!\n\n"

        for date, times in new_slots.items():
            message += f"Data: {date}\nGodziny: {', '.join(times)}\n\n"

        message += (
            "Zarezerwuj samodzielnie:\n"
            "https://ebilet.rckik.poznan.pl/qmaticwebbooking/#/"
        )

        result = requests.post(
            f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/sendMessage",
            json={
                "chat_id": os.environ["TELEGRAM_CHAT_ID"],
                "text": message
            },
            timeout=30
        )
        result.raise_for_status()
        print("Wysłano powiadomienie Telegram.")
    else:
        print("Brak nowych terminów.")

    STATE_FILE.write_text(
        json.dumps(current_state, indent=2)
    )


if __name__ == "__main__":
    main()
