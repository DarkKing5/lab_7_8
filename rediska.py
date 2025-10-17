import json
from collections import Counter
import redis # <-- Импортируем redis

# --- НАСТРОЙКИ ---
CATALOG = {
    "movie101": {"title": "Interstellar", "category": "Sci-Fi"},
    "movie456": {"title": "The Matrix", "category": "Sci-Fi"},
    "movie789": {"title": "Inception", "category": "Sci-Fi"},
    "movie202": {"title": "The Hangover", "category": "Comedy"},
    "movie303": {"title": "Superbad", "category": "Comedy"},
    "movie505": {"title": "The Dark Knight", "category": "Action"},
}
EVENTS_FILE = 'events.json'
# Подключаемся к нашему локальному Redis
redis_client = redis.Redis(host='localhost', port=6379, db=0)


def get_recommendations(user_id, num_recommendations=2):
    """
    Главная функция: сначала ищет в Redis, и только потом считает заново.
    """
    # 1. СНАЧАЛА ПРОВЕРЯЕМ КЭШ В REDIS
    cache_key = f"user:{user_id}:recommendations"
    cached_recommendations = redis_client.get(cache_key)

    if cached_recommendations:
        print(f"CACHE HIT for user {user_id}!")
        # Данные в Redis хранятся в байтах, их нужно декодировать и превратить из JSON-строки в Python-объект
        return json.loads(cached_recommendations.decode('utf-8'))

    # 2. ЕСЛИ В КЭШЕ НИЧЕГО НЕТ (CACHE MISS), ТО ЗАПУСКАЕМ СТАРУЮ ЛОГИКУ
    print(f"CACHE MISS for user {user_id}. Calculating recommendations...")
    
    with open(EVENTS_FILE, 'r') as f:
        events = json.load(f)

    user_events = [e for e in events if e.get('user_id') == user_id]
    if not user_events:
        return []

    liked_categories = [e['item_category'] for e in user_events if e.get('event_type') == 'like']
    category_counts = Counter(liked_categories)
    if not category_counts:
        return []
        
    top_category = category_counts.most_common(1)[0][0]
    print(f"User {user_id}'s top category is: {top_category}")
    
    interacted_item_ids = {e['item_id'] for e in user_events}
    
    recommendations = []
    for item_id, details in CATALOG.items():
        if details['category'] == top_category and item_id not in interacted_item_ids:
            recommendations.append(details['title'])
            if len(recommendations) >= num_recommendations:
                break
    
    # 3. СОХРАНЯЕМ РЕЗУЛЬТАТ В КЭШ ПЕРЕД ВОЗВРАТОМ
    # Превращаем список в JSON-строку и устанавливаем "время жизни" записи в 1 час (3600 секунд)
    redis_client.set(cache_key, json.dumps(recommendations), ex=3600)
    
    return recommendations

# --- Пример использования ---
if __name__ == "__main__":
    test_user_id = "user123"
    print("--- First request ---")
    recs = get_recommendations(test_user_id)
    print(f"Recommendations: {recs}\n")

    print("--- Second request (should be faster) ---")
    recs = get_recommendations(test_user_id)
    print(f"Recommendations: {recs}")