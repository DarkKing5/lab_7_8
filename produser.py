from flask import Flask, request, jsonify
from kafka import KafkaProducer # 1. Импортируем инструмент для отправки в Kafka
import json

app = Flask(__name__)

# 2. Настраиваем подключение к Kafka
producer = KafkaProducer(
    bootstrap_servers=['localhost:9092'], # Адрес, где работает Kafka
    # Эта сложная строка говорит: "Перед отправкой, преврати мой Python-словарь в текст (JSON), а потом в байты"
    value_serializer=lambda v: json.dumps(v).encode('utf-8') 
)

KAFKA_TOPIC = 'user-events' # 3. Название "лотка" (очереди), куда будем класть события

@app.route('/event', methods=['POST'])
def track_event():
    event_data = request.get_json() # Получаем событие от клиента

    # 4. Самое главное: отправляем событие в Kafka
    # Команда: "Отправь эти данные (event_data) в лоток с названием KAFKA_TOPIC"
    producer.send(KAFKA_TOPIC, event_data)
    
    print(f"Sent event to Kafka: {event_data}")
    # Сразу же отвечаем клиенту "Все хорошо!", не дожидаясь записи в файл
    return jsonify({"status": "success"}), 201

if __name__ == '__main__':
    app.run(port=5001) # Запускаем сервер