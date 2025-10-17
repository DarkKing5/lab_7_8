import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
import joblib
import json

# --- 1. Загрузка и подготовка данных ---
print("Loading data...")
with open('events.json', 'r') as f:
    events = json.load(f)

df = pd.DataFrame(events)

# Создаем целевую переменную: 1 если 'like', 0 если 'view'
df['liked'] = df['event_type'].apply(lambda x: 1 if x == 'like' else 0)

# Отбираем только нужные колонки
df = df[['user_id', 'item_id', 'item_category', 'liked']]
print(f"Data loaded. Shape: {df.shape}")

# --- 2. Feature Engineering (Превращаем категории в числа) ---
print("Preparing features...")
# Используем One-Hot Encoding для категориальных признаков
encoder = OneHotEncoder(handle_unknown='ignore')
X_encoded = encoder.fit_transform(df[['user_id', 'item_id', 'item_category']])
y = df['liked']

# --- 3. Обучение модели ---
print("Training model...")
# Разделяем данные на обучающую и тестовую выборки
X_train, X_test, y_train, y_test = train_test_split(X_encoded, y, test_size=0.2, random_state=42)

# Создаем и обучаем модель логистической регрессии
model = LogisticRegression()
model.fit(X_train, y_train)

# Оцениваем точность модели на тестовых данных
accuracy = model.score(X_test, y_test)
print(f"Model training complete. Accuracy: {accuracy:.2f}")

# --- 4. Сохранение модели и энкодера ---
print("Saving model and encoder...")
joblib.dump(model, 'recommendation_model.joblib')
joblib.dump(encoder, 'encoder.joblib')
print("Done.")
