import os
import threading
import time
import requests
from flask import Flask

app = Flask(__name__)

TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = os.environ.get("ADMIN_ID")

@app.route("/")
def home():
    return "Cloud Factory server is running!"

def telegram_bot():
    offset = None

    while True:
        try:
            response = requests.get(
                f"https://api.telegram.org/bot{TOKEN}/getUpdates",
                params={"offset": offset, "timeout": 30},
                timeout=35
            ).json()

            for update in response.get("result", []):
                offset = update["update_id"] + 1
                message = update.get("message", {})
                chat_id = message.get("chat", {}).get("id")
                user_id = str(message.get("from", {}).get("id"))
                text = message.get("text", "")

                if text == "/admin":
                    if user_id == ADMIN_ID:
                        answer = "Панель администратора открыта."
                    else:
                        answer = "У вас нет доступа."

                    requests.post(
                        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                        json={"chat_id": chat_id, "text": answer}
                    )

        except Exception as error:
            print(error)
            time.sleep(5)

if __name__ == "__main__":
    threading.Thread(target=telegram_bot, daemon=True).start()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
