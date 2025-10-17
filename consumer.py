import json
import os
import requests
from kafka import KafkaConsumer

# --- НАСТРОЙКИ ---
KAFKA_TOPIC = 'user-events'
EVENTS_FILE = 'events.json'

# --- НАСТРОЙКИ TELEGRAM ---
# Я вставил ваш токен. Замените CHAT_ID на ваш.
BOT_TOKEN = "7757848438:AAE8IB-l3dKAMSTxKQ8gKpdLIjFT7EzAbT8" 
CHAT_ID = "1751433056" # <-- ЗАМЕНИТЕ ЭТО ЗНАЧЕНИЕ!

# --- ФУНКЦИЯ ДЛЯ ОТПРАВКИ УВЕДОМЛЕНИЙ ---
def send_telegram_notification(message):
    if not BOT_TOKEN or CHAT_ID == "1751433056":
        print("Telegram BOT_TOKEN or CHAT_ID not set. Skipping notification.")
        return

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"}
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            print("Telegram notification sent successfully.")
        else:
            print(f"Failed to send notification: {response.text}")
    except Exception as e:
        print(f"Error sending Telegram notification: {e}")


# --- ИНИЦИАЛИЗАЦИЯ ФАЙЛА ---
if not os.path.exists(EVENTS_FILE):
    with open(EVENTS_FILE, 'w') as f:
        json.dump([], f)

# --- ОСНОВНОЙ КОД КОНСЮМЕРА ---
consumer = KafkaConsumer(
    KAFKA_TOPIC,
    bootstrap_servers=['localhost:9092'],
    value_deserializer=lambda m: json.loads(m.decode('utf-8')),
    auto_offset_reset='earliest'
)

print("Consumer is listening for events from Kafka...")

for message in consumer:
    event_data = message.value
    print(f"Received event: {event_data}")

    # 1. Записываем событие в файл
    try:
        with open(EVENTS_FILE, 'r+') as f:
            events = json.load(f)
            events.append(event_data)
            f.seek(0)
            json.dump(events, f, indent=4)
        print(f"Successfully wrote event to {EVENTS_FILE}")
    except Exception as e:
        print(f"Error writing to file: {e}")
        continue

    # 2. Проверяем, не нужно ли отправить уведомление
    if event_data.get('event_type') == 'like':
        user_id = event_data['user_id']
        liked_category = event_data['item_category']
        
        # Считаем лайки этого юзера в этой категории
        user_likes_in_category = [
            e for e in events 
            if e.get('user_id') == user_id and 
               e.get('item_category') == liked_category and 
               e.get('event_type') == 'like'
        ]
        
        # ТРИГГЕР: если набралось ровно 2 лайка
        if len(user_likes_in_category) == 2:
            message_to_send = (
                f"🔥 *Пользователь `{user_id}` проявляет интерес!*\n"
                f"Он(а) поставил(а) уже 2 лайка в категории: *{liked_category}*."
            )
            send_telegram_notification(message_to_send)