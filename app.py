"""
app.py - Графическое приложение для модели турбины ПТ-80/100-130/13
Запуск: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
from datetime import datetime
import io

# Импорт нашей модели
from main import calculate_mode, print_separator
from config import *
from steam_properties import ts, h_steam, h_water, h_steam_sat, h_wet_steam, h_water_temp

# ========== НАСТРОЙКА СТРАНИЦЫ ==========
st.set_page_config(
    page_title="Цифровая модель турбины ПТ-80",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ========== СТИЛИ CSS ==========
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E3A8A;
        font-weight: bold;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #2563EB;
        font-weight: 500;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
    }
    .info-box {
        background-color: #F3F4F6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #3B82F6;
        margin-bottom: 1rem;
    }
    .success-box {
        background-color: #D1FAE5;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #10B981;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #1E3A8A;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #6B7280;
    }
    .stButton>button {
        background-color: #3B82F6;
        color: white;
        font-weight: bold;
        border-radius: 0.5rem;
        padding: 0.5rem 2rem;
        border: none;
    }
    .stButton>button:hover {
        background-color: #2563EB;
    }
</style>
""", unsafe_allow_html=True)

# ========== ЗАГОЛОВОК ==========
st.markdown('<p class="main-header">⚡ Цифровая модель турбины ПТ-80/100-130/13</p>', unsafe_allow_html=True)
st.markdown("""
<div class="info-box">
    <b>Основано на Типовой характеристике ТХ 34-70-010-85</b><br>
    Модель позволяет рассчитывать параметры турбины в различных режимах работы:
    конденсационные и теплофикационные режимы.
</div>
""", unsafe_allow_html=True)

# ========== БОКОВАЯ ПАНЕЛЬ ==========
with st.sidebar:
    st.image("https://raw.githubusercontent.com/streamlit/streamlit/develop/examples/img/logo.png", width=200)
    st.markdown("## ⚙️ Параметры расчета")
    
    # Выбор режима
    mode_type = st.radio(
        "Тип режима",
        ["Конденсационный", "Теплофикационный"],
        help="Конденсационный - только выработка электроэнергии. Теплофикационный - с отпуском тепла"
    )
    
    # Мощность
    if mode_type == "Конденсационный":
        Nz = st.slider("Электрическая мощность (МВт)", 40, 100, 80, step=5)
        Gprom = 0
        Qtf = 0
        shema_tf = 1
    else:
        col1, col2 = st.columns(2)
        with col1:
            Nz = st.slider("Электрическая мощность (МВт)", 40, 100, 80, step=5)
        with col2:
            Qtf = st.slider("Тепловая нагрузка (Гкал/ч)", 0, 100, 60, step=10)
        
        Gprom = st.slider("Производственный отбор (т/ч)", 0, 250, 100, step=10)
        
        shema_tf = st.radio(
            "Схема подогрева",
            ["Одноступенчатая", "Двухступенчатая"],
            help="Одноступенчатая - только нижний отбор, двухступенчатая - оба отбора"
        )
        shema_tf = 1 if shema_tf == "Одноступенчатая" else 2
    
    st.markdown("---")
    st.markdown("### 🧮 Параметры расчета")
    
    calc_button = st.button("🚀 Рассчитать режим", use_container_width=True)
    
    st.markdown("---")
    st.markdown("### 📊 Предустановленные режимы")
    
    preset = st.selectbox(
        "Выберите готовый режим",
        ["Пользовательский", "К1 (50 МВт, конд)", "К2 (80 МВт, конд)", "К3 (100 МВт, конд)",
         "Т1 (50 МВт, 30 Гкал)", "Т2 (50 МВт, 50 Гкал)", "Т3 (80 МВт, 60 Гкал)",
         "Т4 (80 МВт, 80 Гкал)", "Т5 (100 МВт, 40 Гкал)"]
    )
    
    if preset != "Пользовательский":
        presets = {
            "К1 (50 МВт, конд)": {"Nz": 50, "Gprom": 0, "Qtf": 0, "shema": 1},
            "К2 (80 МВт, конд)": {"Nz": 80, "Gprom": 0, "Qtf": 0, "shema": 1},
            "К3 (100 МВт, конд)": {"Nz": 100, "Gprom": 0, "Qtf": 0, "shema": 1},
            "Т1 (50 МВт, 30 Гкал)": {"Nz": 50, "Gprom": 40, "Qtf": 30, "shema": 1},
            "Т2 (50 МВт, 50 Гкал)": {"Nz": 50, "Gprom": 80, "Qtf": 50, "shema": 2},
            "Т3 (80 МВт, 60 Гкал)": {"Nz": 80, "Gprom": 100, "Qtf": 60, "shema": 1},
            "Т4 (80 МВт, 80 Гкал)": {"Nz": 80, "Gprom": 150, "Qtf": 80, "shema": 2},
            "Т5 (100 МВт, 40 Гкал)": {"Nz": 100, "Gprom": 60, "Qtf": 40, "shema": 1},
        }
        p = presets[preset]
        Nz = p["Nz"]
        Gprom = p["Gprom"]
        Qtf = p["Qtf"]
        shema_tf = p["shema"]
        mode_type = "Теплофикационный" if Qtf > 0 else "Конденсационный"

# ========== ОСНОВНАЯ ЛОГИКА ==========
if calc_button:
    with st.spinner("🔄 Выполняется расчет..."):
        try:
            # Создаем словарь с данными режима
            mode_data = {
                'mode_id': 'USER',
                'Nz': Nz,
                'Gprom': Gprom,
                'Qtf': Qtf,
                'shema_tf': shema_tf
            }
            
            # Заглушка для вывода (перехватываем print)
            import sys
            from io import StringIO
            
            old_stdout = sys.stdout
            sys.stdout = StringIO()
            
            # Выполняем расчет
            results = calculate_mode(mode_data)
            
            # Возвращаем stdout
            output = sys.stdout.getvalue()
            sys.stdout = old_stdout
            
            # Сохраняем результаты в session_state
            st.session_state['results'] = results
            st.session_state['output'] = output
            st.session_state['mode_data'] = mode_data
            
        except Exception as e:
            st.error(f"❌ Ошибка расчета: {str(e)}")
            st.stop()

# ========== ОТОБРАЖЕНИЕ РЕЗУЛЬТАТОВ ==========
if 'results' in st.session_state:
    results = st.session_state['results']
    mode_data = st.session_state['mode_data']
    
    # Успешный расчет
    st.markdown('<div class="success-box">✅ Расчет выполнен успешно!</div>', unsafe_allow_html=True)
    
    # Основные параметры в карточках
    st.markdown('<p class="sub-header">📊 Основные параметры</p>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{results['G0']:.1f}</div>
            <div class="metric-label">Расход пара G₀ (т/ч)</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{results['Q0']:.1f}</div>
            <div class="metric-label">Расход тепла Q₀ (Гкал/ч)</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{results['q_t']:.0f}</div>
            <div class="metric-label">Уд. расход тепла qₜ (ккал/кВт·ч)</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{results['P_k']*1000:.1f}</div>
            <div class="metric-label">Давление в конденсаторе (кПа)</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Давления в отборах
    st.markdown('<p class="sub-header">📈 Давления в отборах</p>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Pпром (МПа)", f"{results['P_prom']:.3f}")
    with col2:
        st.metric("Pвто (МПа)", f"{results['P_vto']:.3f}")
    with col3:
        st.metric("Pнто (МПа)", f"{results['P_nto']:.3f}")
    with col4:
        st.metric("tпв (°C)", f"{results['t_pv']:.1f}")
    
    # График расходов в отборы
    st.markdown('<p class="sub-header">📊 Расходы пара в отборы</p>', unsafe_allow_html=True)
    
    # Данные для графика
    bleed_data = {
        'Отбор': ['ПВД-7', 'ПВД-6', 'ПВД-5', 'ПНД-4', 'ПНД-3', 'ПНД-2', 'ПНД-1'],
        'Расход (т/ч)': [
            results['G1'], results['G2'], results['G3'],
            results['G4'], results['G5'], results['G6'], results['G7']
        ]
    }
    
    df_bleed = pd.DataFrame(bleed_data)
    
    # Создаем график с помощью plotly
    fig = go.Figure(data=[
        go.Bar(
            x=df_bleed['Отбор'],
            y=df_bleed['Расход (т/ч)'],
            marker_color=['#3B82F6', '#60A5FA', '#93C5FD', '#F59E0B', '#FBBF24', '#FCD34D', '#FEF3C7'],
            text=df_bleed['Расход (т/ч)'],
            textposition='outside',
        )
    ])
    
    fig.update_layout(
        title='Расходы пара в регенеративные отборы',
        xaxis_title='Подогреватель',
        yaxis_title='Расход (т/ч)',
        height=400,
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Детальная таблица
    with st.expander("📋 Детальные результаты"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Общие параметры:**")
            params1 = {
                'Мощность Nэ (МВт)': results['Nz'],
                'Расход пара G0 (т/ч)': f"{results['G0']:.1f}",
                'Расход тепла Q0 (Гкал/ч)': f"{results['Q0']:.1f}",
                'Уд. расход тепла qт (ккал/кВт·ч)': f"{results['q_t']:.0f}",
                'Давление Pпром (МПа)': f"{results['P_prom']:.3f}",
                'Давление Pвто (МПа)': f"{results['P_vto']:.3f}",
            }
            for k, v in params1.items():
                st.text(f"{k}: {v}")
        
        with col2:
            st.markdown("**Параметры конденсатора и регенерации:**")
            params2 = {
                'Давление Pнто (МПа)': f"{results['P_nto']:.3f}",
                'Давление Pк (кПа)': f"{results['P_k']*1000:.1f}",
                'tпв (°C)': f"{results['t_pv']:.1f}",
                'tок (°C)': f"{results['t_ok']:.1f}",
                'Расход на деаэратор (т/ч)': f"{results['G_steam_d']:.2f}",
                'Мощность ЦВД (МВт)': f"{results['N_cvd']:.2f}",
            }
            for k, v in params2.items():
                st.text(f"{k}: {v}")
        
        # Таблица расходов в отборы
        st.markdown("**Расходы в отборы (т/ч):**")
        st.dataframe(df_bleed, use_container_width=True)
    
    # Кнопка для сохранения
    csv = df_bleed.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Скачать результаты (CSV)",
        data=csv,
        file_name=f"pt80_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv",
    )
    
    # Отладочная информация
    with st.expander("🔧 Отладочная информация"):
        st.text(st.session_state['output'])

else:
    # Приветственный экран
    st.markdown("""
    <div style="text-align: center; padding: 3rem;">
        <h2>👋 Добро пожаловать в цифровую модель турбины ПТ-80/100-130/13</h2>
        <p style="color: #6B7280; font-size: 1.2rem;">
            Выберите параметры режима в боковой панели и нажмите "Рассчитать режим"
        </p>
    </div>
    """, unsafe_allow_html=True)

# ========== ИНФОРМАЦИЯ В ПОДВАЛЕ ==========
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6B7280; font-size: 0.8rem;">
    <b>Цифровая модель турбины ПТ-80/100-130/13</b><br>
    Разработано на основе Типовой характеристики ТХ 34-70-010-85<br>
    © 2026
</div>
""", unsafe_allow_html=True)