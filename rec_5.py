import json
from collections import Counter
import redis
import joblib  # <-- Добавлено
import pandas as pd  # <-- Добавлено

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

# --- Подключение к Redis ---
try:
    redis_client = redis.Redis(host='localhost', port=6379, db=0)
    redis_client.ping()
    print("Successfully connected to Redis.")
except redis.exceptions.ConnectionError as e:
    print(f"Could not connect to Redis: {e}")
    redis_client = None

# --- НОВЫЙ БЛОК: Загрузка ML модели ---
try:
    model = joblib.load('recommendation_model.joblib')
    encoder = joblib.load('encoder.joblib')
    print("ML model and encoder loaded successfully.")
except FileNotFoundError:
    print("Model not found. Run train_model.py to create them.")
    model = None
    encoder = None

# --- СТАРЫЙ АЛГОРИТМ: Рекомендации по топ-категории ---
def get_simple_recommendations(user_id, num_recommendations=2):
    with open(EVENTS_FILE, 'r') as f:
        events = json.load(f)

    user_events = [e for e in events if e.get('user_id') == user_id]
    if not user_events:
        return {"recommendations": [], "top_category": None}

    liked_categories = [e['item_category'] for e in user_events if e.get('event_type') == 'like']
    category_counts = Counter(liked_categories)
    if not category_counts:
        return {"recommendations": [], "top_category": "N/A"}
        
    top_category = category_counts.most_common(1)[0][0]
    
    interacted_item_ids = {e['item_id'] for e in user_events}
    
    recommendations = []
    for item_id, details in CATALOG.items():
        if details['category'] == top_category and item_id not in interacted_item_ids:
            recommendations.append(details['title'])
            if len(recommendations) >= num_recommendations:
                break
    
    return {"recommendations": recommendations, "top_category": top_category}

# --- НОВЫЙ АЛГОРИТМ: Рекомендации на основе ML ---
def get_ml_recommendations(user_id, num_recommendations=2):
    if not model or not encoder:
        # Если модель не загружена, возвращаем пустой результат
        return {"recommendations": [], "top_category": "ML Model Not Found"}

    with open(EVENTS_FILE, 'r') as f:
        events = json.load(f)
    seen_items = {e['item_id'] for e in events if e['user_id'] == user_id}
    
    items_to_predict = []
    for item_id, details in CATALOG.items():
        if item_id not in seen_items:
            items_to_predict.append({
                "user_id": user_id,
                "item_id": item_id,
                "item_category": details['category']
            })

    if not items_to_predict:
        return {"recommendations": [], "top_category": "N/A"}

    df_to_predict = pd.DataFrame(items_to_predict)
    X_to_predict_encoded = encoder.transform(df_to_predict[['user_id', 'item_id', 'item_category']])
    probabilities = model.predict_proba(X_to_predict_encoded)[:, 1]
    
    df_to_predict['probability'] = probabilities
    
    # Сортируем по вероятности, получаем ID и затем названия из каталога
    top_ids = df_to_predict.sort_values(by='probability', ascending=False).head(num_recommendations)['item_id'].tolist()
    top_titles = [CATALOG[item_id]['title'] for item_id in top_ids]
    
    return {"recommendations": top_titles, "top_category": "ML Predicted"}

# --- ГЛАВНАЯ ФУНКЦИЯ-ПЕРЕКЛЮЧАТЕЛЬ ---
def get_recommendations(user_id, num_recommendations=2, method='simple'):
    """
    Главная функция. Выбирает метод и использует кэширование.
    method: 'simple' или 'ml'
    """
    # Кэширование работает для обоих методов
    if redis_client:
        cache_key = f"user:{user_id}:recs:{method}" # Ключ теперь зависит от метода
        cached_data = redis_client.get(cache_key)
        if cached_data:
            cached_result = json.loads(cached_data.decode('utf-8'))
            cached_result["cache_status"] = "HIT"
            return cached_result

    # Выбор алгоритма для расчета
    if method == 'ml':
        print("Using ML method...")
        result_data = get_ml_recommendations(user_id, num_recommendations)
    else:
        print("Using simple method...")
        result_data = get_simple_recommendations(user_id, num_recommendations)

    # Добавляем статус кэша и сохраняем результат
    result = {
        "recommendations": result_data.get("recommendations"),
        "top_category": result_data.get("top_category"),
        "cache_status": "MISS"
    }

    if redis_client:
        redis_client.set(cache_key, json.dumps(result_data), ex=3600)
    
    return result
