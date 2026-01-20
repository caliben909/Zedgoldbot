# alerts/telegram.py - Alert engine
import requests
from config.settings import TELEGRAM_BOT_TOKEN

def send_alert(message, chat_id=None):
    if not chat_id:
        return  # Placeholder, need chat_id
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = {"chat_id": chat_id, "text": message}
    requests.post(url, data=data)