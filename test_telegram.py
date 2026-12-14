import os
import requests

token = os.environ["TELEGRAM_BOT_TOKEN"]
chat_id = os.environ["TELEGRAM_CHAT_ID"]

response = requests.post(
    f"https://api.telegram.org/bot{token}/sendMessage",
    json={
        "chat_id": chat_id,
        "text": "🩸 TEST RCKiK Monitor\n\nPowiadomienia Telegram działają poprawnie!"
    },
    timeout=30
)

response.raise_for_status()
print("Wiadomość testowa wysłana poprawnie.")
