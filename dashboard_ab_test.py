import streamlit as st
import json
import base64
from PIL import Image
from rec_5 import get_recommendations # Импортируем нашу главную функцию

# --- Настройка страницы ---
st.set_page_config(page_title="A/B Test Recommender", page_icon="🧪", layout="wide")

# --- Функция для установки фона ---
def set_background(image_file):
    try:
        with open(image_file, "rb") as f:
            img_data = f.read()
        b64_encoded_img = base64.b64encode(img_data).decode()
        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image: url(data:image/png;base64,{b64_encoded_img});
                background-size: cover;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )
    except FileNotFoundError:
        st.warning(f"Файл для фона '{image_file}' не найден.")

set_background('background.jpg')

# --- ЛОГИКА A/B ТЕСТА ---
def get_user_group(user_id):
    """Делит пользователей на группы A и B."""
    # Простой, но стабильный способ: один и тот же user_id всегда попадет в одну группу
    if hash(user_id) % 2 == 0:
        return 'A', 'simple' # Группа А видит простой метод
    else:
        return 'B', 'ml'     # Группа B видит ML-модель

# --- ОСНОВНОЙ ИНТЕРФЕЙС ---
st.title("Система рекомендаций с A/B Тестированием 🧪")

col1, col2 = st.columns([1, 2])

with col1:
    st.header("Управление")
    # Предлагаем двух пользователей для наглядной демонстрации A/B теста
    user_id = st.text_input("Введите ID пользователя:", "user123")
    st.caption("Попробуйте также: user456")

    if st.button("Получить рекомендации"):
        if user_id:
            # Автоматически определяем группу и метод для пользователя
            group, method_key = get_user_group(user_id)
            
            # Показываем, в какую группу попал пользователь
            st.toast(f"Пользователь в группе '{group}' -> используется метод '{method_key}'", icon='🎉')
            
            result = get_recommendations(user_id, method=method_key)
            
            st.session_state['result'] = result
            st.session_state['user_id'] = user_id
            st.session_state['group_info'] = f"Группа '{group}' (Метод: {method_key})"
        else:
            st.warning("Пожалуйста, введите ID пользователя.")

with col2:
    st.header("Результаты")
    if 'result' in st.session_state:
        # Отображаем информацию о группе
        st.info(st.session_state['group_info'])
        
        # ... (остальной код для отображения такой же, как раньше)
        result = st.session_state['result']
        current_user_id = st.session_state['user_id']
        cache_icon = "⚡" if result.get("cache_status") == "HIT" else "🐌"
        st.info(f"Статус кэша: {result.get('cache_status')} {cache_icon}")
        st.subheader(f"Рекомендации для `{current_user_id}`")
        recommendations = result.get("recommendations")
        if recommendations:
            st.metric(label="Определенный интерес", value=result.get("top_category"))
            for rec in recommendations:
                st.success(f"🔹 {rec}")
        else:
            st.error("Не удалось сгенерировать рекомендации.")
