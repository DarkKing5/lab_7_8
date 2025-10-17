import streamlit as st
import json
import base64  # <--- ВОТ ИЗМЕНЕНИЕ №1
from PIL import Image
from rec_5 import get_recommendations, EVENTS_FILE

# --- Настройка страницы ---
st.set_page_config(
    page_title="Real-time Recommender",
    page_icon="🎬",
    layout="wide"
)

# --- Функция для установки фона ---
def set_background(image_file):
    try:
        with open(image_file, "rb") as f:
            img_data = f.read()
        # <--- ВОТ ИЗМЕНЕНИЕ №2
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
        st.warning(f"Файл для фона '{image_file}' не найден. Фон не будет установлен.")


set_background('background.jpg')

# --- Основной интерфейс ---
st.title("Система рекомендаций в реальном времени 🚀")

col1, col2 = st.columns([1, 2])

with col1:
    st.header("Управление")
    user_id = st.text_input("Введите ID пользователя:", "user123")
    
    method_choice = st.radio(
        "Выберите метод рекомендаций:",
        ('Простой (топ-категория)', 'ML-модель (умный)')
    )
    
    if st.button("Получить рекомендации"):
        if user_id:
            method_key = 'ml' if 'ML' in method_choice else 'simple'
            result = get_recommendations(user_id, method=method_key)
            st.session_state['result'] = result
            st.session_state['user_id'] = user_id
        else:
            st.warning("Пожалуйста, введите ID пользователя.")

with col2:
    st.header("Результаты")
    if 'result' in st.session_state:
        result = st.session_state['result']
        current_user_id = st.session_state['user_id']
        
        cache_icon = "⚡" if result.get("cache_status") == "HIT" else "🐌"
        st.info(f"Статус кэша: {result.get('cache_status')} {cache_icon}")
        
        st.subheader(f"Рекомендации для `{current_user_id}`")
        
        recommendations = result.get("recommendations")
        top_category = result.get("top_category")

        if recommendations:
            st.metric(label="Определенный интерес", value=top_category)
            for rec in recommendations:
                st.success(f"🔹 {rec}")
        else:
            st.error("Не удалось сгенерировать рекомендации.")

with st.expander("Показать текущие события (events.json)"):
    try:
        with open(EVENTS_FILE, 'r') as f:
            events_data = json.load(f)
        st.json(events_data)
    except FileNotFoundError:
        st.warning("Файл events.json не найден.")