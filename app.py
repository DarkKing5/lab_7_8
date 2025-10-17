from flask import Flask, request, jsonify
import json
import os

# Создаем Flask-приложение
app = Flask(__name__)

# Указываем, где хранить события
EVENTS_FILE = 'events.json'

# Инициализируем файл, если его нет
if not os.path.exists(EVENTS_FILE):
    with open(EVENTS_FILE, 'w') as f:
        json.dump([], f)

# Создаем endpoint /event, который принимает POST-запросы
@app.route('/event', methods=['POST'])
def track_event():
    # Получаем JSON-данные из тела запроса
    event_data = request.get_json()
    if not event_data:
        return jsonify({"error": "Invalid data"}), 400

    # Читаем все старые события
    with open(EVENTS_FILE, 'r+') as f:
        events = json.load(f)
        # Добавляем новое событие
        events.append(event_data)
        # Возвращаемся в начало файла и записываем обновленный список
        f.seek(0)
        json.dump(events, f, indent=4)

    print(f"Received event: {event_data}")
    return jsonify({"status": "success", "event": event_data}), 201

if __name__ == '__main__':
    # Запускаем сервер
    app.run(debug=True)