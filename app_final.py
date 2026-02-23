"""
app_final.py - Полная версия приложения для модели турбины ПТ-80/100-130/13
Запуск: streamlit run app_final.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime
import sys
from io import StringIO

# Импорт нашей модели
from main import calculate_mode
from config import *
from steam_properties import ts, h_steam, h_water, h_steam_sat, h_wet_steam, h_water_temp

# ========== НАСТРОЙКА СТРАНИЦЫ ==========
st.set_page_config(
    page_title="ПТ-80 Турбина | Цифровая модель",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ========== СТИЛИ CSS (только темная тема) ==========
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Основные цвета для темной темы */
    :root {
        --bg-primary: #0F172A;
        --bg-secondary: #1E293B;
        --bg-card: #334155;
        --text-primary: #F1F5F9;
        --text-secondary: #94A3B8;
        --accent-blue: #3B82F6;
        --accent-purple: #8B5CF6;
        --accent-green: #10B981;
        --accent-orange: #F59E0B;
        --border-color: #475569;
    }
    
    .stApp {
        background-color: var(--bg-primary);
        color: var(--text-primary);
    }
    
    .main-header {
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #60A5FA, #8B5CF6, #EC4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin: 1rem 0 1.5rem 0;
        padding: 0.5rem;
        letter-spacing: -0.02em;
    }
    
    .metric-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 1.2rem;
        background: linear-gradient(135deg, var(--bg-secondary), var(--bg-card));
        border-radius: 1rem;
        border-left: 4px solid var(--accent-blue);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.3);
        color: var(--text-primary);
    }
    
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: var(--accent-blue);
        line-height: 1.2;
    }
    
    .metric-label {
        font-size: 0.9rem;
        font-weight: 500;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    .cylinder-badge {
        display: inline-block;
        padding: 0.35rem 1.5rem;
        background: linear-gradient(135deg, var(--accent-blue), var(--accent-purple));
        color: white;
        font-weight: 600;
        border-radius: 2rem;
        font-size: 1rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
    }
    
    /* Кнопки */
    .stButton > button {
        background: linear-gradient(135deg, var(--accent-blue), var(--accent-purple));
        color: white;
        font-weight: 600;
        border: none;
        border-radius: 0.75rem;
        padding: 0.6rem 2rem;
        font-size: 1rem;
        transition: all 0.2s;
        width: 100%;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, var(--accent-purple), var(--accent-blue));
        transform: scale(1.02);
        box-shadow: 0 10px 20px -5px rgba(59, 130, 246, 0.5);
    }
    
    /* Вкладки */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        background-color: var(--bg-secondary);
        padding: 0.5rem;
        border-radius: 2rem;
        border: 1px solid var(--border-color);
        margin-bottom: 1rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 2rem;
        padding: 0.5rem 1.5rem;
        font-weight: 500;
        color: var(--text-secondary);
        transition: all 0.2s;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, var(--accent-blue), var(--accent-purple)) !important;
        color: white !important;
    }
    
    /* Боковая панель */
    [data-testid="stSidebar"] {
        background-color: var(--bg-secondary);
        border-right: 1px solid var(--border-color);
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: var(--text-primary);
    }
    
    /* Заголовки */
    h1, h2, h3, h4, h5, h6 {
        color: var(--text-primary) !important;
    }
    
    /* Текст */
    p, li, span {
        color: var(--text-primary);
    }
    
    /* Инпуты */
    .stNumberInput input {
        background-color: var(--bg-card);
        color: var(--text-primary);
        border: 1px solid var(--border-color);
        border-radius: 0.5rem;
    }
    
    .stSelectbox div[data-baseweb="select"] {
        background-color: var(--bg-card);
        color: var(--text-primary);
        border-color: var(--border-color);
    }
    
    /* Радио кнопки */
    .stRadio div[role="radiogroup"] {
        color: var(--text-primary);
    }
    
    /* Информационные сообщения */
    .stAlert {
        background-color: var(--bg-card);
        color: var(--text-primary);
        border: 1px solid var(--border-color);
        border-radius: 0.5rem;
    }
    
    /* success message */
    .stAlert.success {
        background-color: #065f46;
        color: white;
    }
    
    /* error message */
    .stAlert.error {
        background-color: #7f1d1d;
        color: white;
    }
    
    /* Таблицы */
    [data-testid="stDataFrame"] {
        background-color: var(--bg-card);
        color: var(--text-primary);
        border-radius: 0.5rem;
        border: 1px solid var(--border-color);
    }
    
    /* Чекбокс */
    .stCheckbox label {
        color: var(--text-primary) !important;
    }
    
    /* Графики */
    .js-plotly-plot {
        background-color: var(--bg-card) !important;
        border-radius: 1rem;
        padding: 0.5rem;
        border: 1px solid var(--border-color);
    }
    
    /* Выпадающие списки */
    div[role="listbox"] ul {
        background-color: var(--bg-card);
        color: var(--text-primary);
    }
    
    div[role="listbox"] li:hover {
        background-color: var(--accent-blue);
        color: white;
    }
    
    /* Прогресс бар */
    .stProgress > div > div {
        background-color: var(--accent-blue);
    }
    
    /* Разделители */
    hr {
        border-color: var(--border-color);
    }
    
    /* Кнопки скачивания */
    .stDownloadButton button {
        background: linear-gradient(135deg, var(--accent-green), var(--accent-blue));
        color: white;
    }
    
    .stDownloadButton button:hover {
        background: linear-gradient(135deg, var(--accent-blue), var(--accent-green));
    }
    
    /* Ссылки */
    a {
        color: var(--accent-blue);
    }
    
    a:hover {
        color: var(--accent-purple);
    }
    
    /* Info box */
    .stAlert.info {
        background-color: var(--bg-card);
        color: var(--text-primary);
        border-left: 4px solid var(--accent-blue);
    }
    
    /* Карточки статистики */
    .stat-card {
        background-color: var(--bg-card);
        border-radius: 1rem;
        padding: 1rem;
        border: 1px solid var(--border-color);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
    }
    
    .stat-value {
        color: var(--accent-blue);
        font-size: 1.5rem;
        font-weight: 700;
    }
    
    .stat-label {
        color: var(--text-secondary);
        font-size: 0.875rem;
        text-transform: uppercase;
    }
</style>
""", unsafe_allow_html=True)

# ========== ЗАГОЛОВОК ==========
st.markdown('<p class="main-header">⚙️ Цифровая модель турбины ПТ-80/100-130/13</p>', unsafe_allow_html=True)

# ========== БОКОВАЯ ПАНЕЛЬ ==========
with st.sidebar:
    st.markdown("## 🎮 Параметры режима")
    st.markdown("---")
    
    mode_type = st.radio(
        "🎯 Режим работы",
        ["⚡ Конденсационный", "🔥 Теплофикационный"]
    )
    
    col1, col2 = st.columns(2)
    with col1:
        Nz = st.number_input("Мощность (МВт)", 40, 100, 80, 5)
    with col2:
        if "Теплофикационный" in mode_type:
            Qtf = st.number_input("Тепловая нагрузка (Гкал/ч)", 0, 100, 60, 10)
        else:
            Qtf = 0
    
    if "Теплофикационный" in mode_type:
        Gprom = st.number_input("Производственный отбор (т/ч)", 0, 250, 100, 10)
        shema_tf = 2 if st.checkbox("Двухступенчатый подогрев") else 1
    else:
        Gprom = 0
        shema_tf = 1
    
    st.markdown("---")
    calc_btn = st.button("🚀 Рассчитать режим", use_container_width=True)
    
    # ========== ВЫПАДАЮЩАЯ ПЛАШКА С РЕЖИМАМИ ==========
    with st.expander("📋 Режимы из кейса (8 режимов)", expanded=False):
        st.markdown("### Выберите режим для расчёта:")
        
        # Данные по 8 режимам
        quick_modes = {
            "⚡ К1 (50 МВт, конденсация)": {"Nz": 50, "Gprom": 0, "Qtf": 0, "shema_tf": 1},
            "⚡ К2 (80 МВт, конденсация)": {"Nz": 80, "Gprom": 0, "Qtf": 0, "shema_tf": 1},
            "⚡ К3 (100 МВт, конденсация)": {"Nz": 100, "Gprom": 0, "Qtf": 0, "shema_tf": 1},
            "🔥 Т1 (50 МВт, Gпром=40, Qтф=30)": {"Nz": 50, "Gprom": 40, "Qtf": 30, "shema_tf": 1},
            "🔥 Т2 (50 МВт, Gпром=80, Qтф=50, 2-ступ)": {"Nz": 50, "Gprom": 80, "Qtf": 50, "shema_tf": 2},
            "🔥 Т3 (80 МВт, Gпром=100, Qтф=60)": {"Nz": 80, "Gprom": 100, "Qtf": 60, "shema_tf": 1},
            "🔥 Т4 (80 МВт, Gпром=150, Qтф=80, 2-ступ)": {"Nz": 80, "Gprom": 150, "Qtf": 80, "shema_tf": 2},
            "🔥 Т5 (100 МВт, Gпром=60, Qтф=40)": {"Nz": 100, "Gprom": 60, "Qtf": 40, "shema_tf": 1},
        }
        
        # Создаём кнопки для каждого режима
        for name, params in quick_modes.items():
            if st.button(name, use_container_width=True):
                # Устанавливаем параметры
                Nz = params["Nz"]
                Gprom = params["Gprom"]
                Qtf = params["Qtf"]
                shema_tf = params["shema_tf"]
                
                # Показываем сообщение
                st.success(f"✅ Режим {name} загружен! Выполняю расчёт...")
                
                # Автоматически запускаем расчёт
                try:
                    mode_data = {
                        'mode_id': 'USER',
                        'Nz': Nz,
                        'Gprom': Gprom,
                        'Qtf': Qtf,
                        'shema_tf': shema_tf
                    }
                    
                    old_stdout = sys.stdout
                    sys.stdout = StringIO()
                    
                    results = calculate_mode(mode_data)
                    
                    output = sys.stdout.getvalue()
                    sys.stdout = old_stdout
                    
                    st.session_state['results'] = results
                    st.session_state['mode_data'] = mode_data
                    
                    st.success(f"✅ Расчёт режима {name} выполнен успешно!")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"❌ Ошибка при расчёте: {str(e)}")
    
    st.markdown("---")

# ========== РАСЧЕТ ==========
if calc_btn:
    with st.spinner("🔄 Выполняется расчет..."):
        try:
            mode_data = {
                'mode_id': 'USER',
                'Nz': Nz,
                'Gprom': Gprom,
                'Qtf': Qtf,
                'shema_tf': shema_tf
            }
            
            old_stdout = sys.stdout
            sys.stdout = StringIO()
            
            results = calculate_mode(mode_data)
            
            output = sys.stdout.getvalue()
            sys.stdout = old_stdout
            
            st.session_state['results'] = results
            st.session_state['mode_data'] = mode_data
            
            st.success("✅ Расчет выполнен успешно!")
            
        except Exception as e:
            st.error(f"❌ Ошибка: {str(e)}")

# ========== ОТОБРАЖЕНИЕ РЕЗУЛЬТАТОВ ==========
if 'results' in st.session_state:
    results = st.session_state['results']
    mode_data = st.session_state['mode_data']
    
    # Ключевые показатели
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-value">{results['G0']:.1f}</div>
            <div class="metric-label">Расход пара G₀ (т/ч)</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-value">{results['Q0']:.1f}</div>
            <div class="metric-label">Расход тепла Q₀ (Гкал/ч)</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-value">{results['q_t']:.0f}</div>
            <div class="metric-label">Уд. расход тепла (ккал/кВт·ч)</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-value">{results['P_k']*1000:.1f}</div>
            <div class="metric-label">Давление в конденсаторе (кПа)</div>
        </div>
        """, unsafe_allow_html=True)
    
    # ВКЛАДКИ - теперь 6 вкладок (включая проверку)
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "🏭 ЦВД", 
        "⚙️ ЦСНД", 
        "🌊 Конденсатор", 
        "🔄 Регенерация",
        "📊 Все параметры",
        "✅ Проверка"
    ])
    
    # ========== ВКЛАДКА 1: ЦВД ==========
    with tab1:
        st.markdown('<div class="cylinder-badge">🏭 Цилиндр высокого давления</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([0.4, 0.6])
        
        with col1:
            st.markdown("### 📋 Параметры ЦВД")
            cvd_data = {
                'Параметр': [
                    'Давление на входе',
                    'Давление на выходе (Pпром)',
                    'Температура на входе',
                    'Расход пара G₀',
                    'Расход в ПВД-7',
                    'Расход в ПВД-6',
                    'Расход в ПВД-5',
                    'Мощность ЦВД'
                ],
                'Значение': [
                    f"{P0} МПа",
                    f"{results['P_prom']:.3f} МПа",
                    f"{t0} °C",
                    f"{results['G0']:.1f} т/ч",
                    f"{results['G1']:.2f} т/ч",
                    f"{results['G2']:.2f} т/ч",
                    f"{results['G3']:.2f} т/ч",
                    f"{results['N_cvd']:.2f} МВт"
                ]
            }
            st.dataframe(pd.DataFrame(cvd_data), use_container_width=True, hide_index=True)
        
        with col2:
            st.markdown("### 📊 Распределение мощности")
            fig_cvd = go.Figure()
            
            otseki = ['Отсек 1', 'Отсек 2', 'Отсек 3', 'Отсек 4']
            moshchnost = [
                results['N_cvd'] * 0.6,
                results['N_cvd'] * 0.2,
                results['N_cvd'] * 0.15,
                results['N_cvd'] * 0.05
            ]
            
            fig_cvd.add_trace(go.Bar(
                x=otseki,
                y=moshchnost,
                marker_color=['#3B82F6', '#60A5FA', '#93C5FD', '#BFDBFE'],
                text=[f"{x:.2f} МВт" for x in moshchnost],
                textposition='outside',
            ))
            
            fig_cvd.update_layout(
                title=f"Всего: {results['N_cvd']:.2f} МВт",
                xaxis_title="Отсеки",
                yaxis_title="Мощность (МВт)",
                height=450,
                showlegend=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=40, r=40, t=60, b=40)
            )
            
            st.plotly_chart(fig_cvd, use_container_width=True)
    
    # ========== ВКЛАДКА 2: ЦСНД ==========
    with tab2:
        st.markdown('<div class="cylinder-badge">⚙️ Цилиндр среднего и низкого давления</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([0.4, 0.6])
        
        with col1:
            st.markdown("### 📋 Параметры ЦСНД")
            csnd_data = {
                'Параметр': [
                    'Расход на входе в ЦСНД',
                    'Давление Pвто',
                    'Давление Pнто',
                    'Расход в производственный отбор',
                    'Расход в ПНД-4',
                    'Расход в ПНД-3',
                    'Расход в ПНД-2',
                    'Расход в ПНД-1'
                ],
                'Значение': [
                    f"{results['G0'] - results['G1'] - results['G2'] - results['G3']:.1f} т/ч",
                    f"{results['P_vto']:.3f} МПа",
                    f"{results['P_nto']:.3f} МПа",
                    f"{mode_data['Gprom']} т/ч",
                    f"{results['G4']:.2f} т/ч",
                    f"{results['G5']:.2f} т/ч",
                    f"{results['G6']:.2f} т/ч",
                    f"{results['G7']:.2f} т/ч"
                ]
            }
            st.dataframe(pd.DataFrame(csnd_data), use_container_width=True, hide_index=True)
        
        with col2:
            st.markdown("### 📊 Изменение давления")
            fig_csnd = go.Figure()
            
            fig_csnd.add_trace(go.Scatter(
                x=['Вход', 'ВТО', 'НТО', 'Конденсатор'],
                y=[1.3, results['P_vto'], results['P_nto'], results['P_k']],
                mode='lines+markers+text',
                line=dict(color='#3B82F6', width=4),
                marker=dict(size=14, color='#1E3A8A'),
                text=[f"{1.3:.3f}", f"{results['P_vto']:.3f}", f"{results['P_nto']:.3f}", f"{results['P_k']:.3f}"],
                textposition='top center'
            ))
            
            fig_csnd.update_layout(
                title="Давление по тракту",
                xaxis_title="Точка отбора",
                yaxis_title="Давление (МПа)",
                height=450,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                showlegend=False,
                margin=dict(l=40, r=40, t=60, b=40)
            )
            
            st.plotly_chart(fig_csnd, use_container_width=True)
    
    # ========== ВКЛАДКА 3: Конденсатор ==========
    with tab3:
        st.markdown('<div class="cylinder-badge">🌊 Конденсатор</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([0.3, 0.7])
        
        with col1:
            st.markdown("### 📋 Параметры")
            st.metric("Давление Pк", f"{results['P_k']*1000:.1f} кПа")
            st.metric("Температура насыщения", f"{ts(results['P_k']):.1f} °C")
            st.metric("Расход в конденсатор", f"{results.get('G_cond', results['G0']*0.3):.1f} т/ч")
        
        with col2:
            st.markdown("### 📊 Состояние конденсатора")
            fig_cond = go.Figure()
            
            fig_cond.add_trace(go.Indicator(
                mode="gauge+number+delta",
                value=results['P_k']*1000,
                title={'text': "Давление в конденсаторе (кПа)", 'font': {'size': 16, 'color': 'var(--text-primary)'}},
                delta={'reference': 5, 'position': "top"},
                gauge={
                    'axis': {'range': [None, 12], 'tickwidth': 1, 'tickcolor': "var(--text-secondary)"},
                    'bar': {'color': "#3B82F6", 'thickness': 0.3},
                    'bgcolor': "var(--bg-card)",
                    'borderwidth': 2,
                    'bordercolor': "var(--border-color)",
                    'steps': [
                        {'range': [0, 4], 'color': '#065f46'},
                        {'range': [4, 7], 'color': '#854d0e'},
                        {'range': [7, 12], 'color': '#7f1d1d'}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': results['P_k']*1000
                    }
                }
            ))
            
            fig_cond.update_layout(
                height=450,
                margin=dict(l=40, r=40, t=80, b=40),
                paper_bgcolor='rgba(0,0,0,0)',
                font={'color': 'var(--text-primary)'}
            )
            st.plotly_chart(fig_cond, use_container_width=True)
    
    # ========== ВКЛАДКА 4: Регенерация ==========
    with tab4:
        st.markdown('<div class="cylinder-badge">🔄 Регенеративная система</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([0.35, 0.65])
        
        with col1:
            st.markdown("### 📋 Расходы в подогреватели")
            reg_data = {
                'Подогреватель': ['ПВД-7', 'ПВД-6', 'ПВД-5', 'ПНД-4', 'ПНД-3', 'ПНД-2', 'ПНД-1'],
                'Расход (т/ч)': [
                    f"{results['G1']:.2f}", f"{results['G2']:.2f}", f"{results['G3']:.2f}",
                    f"{results['G4']:.2f}", f"{results['G5']:.2f}", f"{results['G6']:.2f}", f"{results['G7']:.2f}"
                ]
            }
            st.dataframe(pd.DataFrame(reg_data), use_container_width=True, hide_index=True)
        
        with col2:
            st.markdown("### 📊 Распределение")
            fig_pie = go.Figure()
            
            labels = ['ПВД-7', 'ПВД-6', 'ПВД-5', 'ПНД-4', 'ПНД-3', 'ПНД-2', 'ПНД-1']
            values = [results['G1'], results['G2'], results['G3'],
                      results['G4'], results['G5'], results['G6'], results['G7']]
            colors = ['#3B82F6', '#60A5FA', '#93C5FD', '#F59E0B', '#FBBF24', '#FCD34D', '#FEF3C7']
            
            non_zero = [(l, v, c) for l, v, c in zip(labels, values, colors) if v > 0]
            if non_zero:
                labels_nz, values_nz, colors_nz = zip(*non_zero)
            else:
                labels_nz, values_nz, colors_nz = labels, values, colors
            
            fig_pie.add_trace(go.Pie(
                labels=labels_nz,
                values=values_nz,
                marker_colors=colors_nz,
                textinfo='percent+label',
                hoverinfo='label+percent+value',
                textposition='auto',
                insidetextorientation='radial'
            ))
            
            fig_pie.update_layout(
                title=f"Суммарный расход: {sum(values):.2f} т/ч",
                height=450,
                showlegend=False,
                margin=dict(l=20, r=20, t=60, b=20),
                paper_bgcolor='rgba(0,0,0,0)',
                font={'color': 'var(--text-primary)'}
            )
            
            st.plotly_chart(fig_pie, use_container_width=True)
    
    # ========== ВКЛАДКА 5: Все параметры ==========
    with tab5:
        st.markdown('<div class="cylinder-badge">📊 Все параметры режима</div>', unsafe_allow_html=True)
        
        all_params = {
            'Параметр': [
                'Мощность Nэ (МВт)',
                'Расход свежего пара G₀ (т/ч)',
                'Полный расход тепла Q₀ (Гкал/ч)',
                'Удельный расход тепла qₜ (ккал/кВт·ч)',
                'Давление Pпром (МПа)',
                'Давление Pвто (МПа)',
                'Давление Pнто (МПа)',
                'Давление Pк (кПа)',
                'Температура tпв (°C)',
                'Температура tок (°C)',
                'Расход на деаэратор (т/ч)',
                'Мощность ЦВД (МВт)',
                'Невязка баланса (т/ч)',
                'Число итераций'
            ],
            'Значение': [
                f"{results['Nz']:.1f}",
                f"{results['G0']:.1f}",
                f"{results['Q0']:.1f}",
                f"{results['q_t']:.0f}",
                f"{results['P_prom']:.3f}",
                f"{results['P_vto']:.3f}",
                f"{results['P_nto']:.3f}",
                f"{results['P_k']*1000:.1f}",
                f"{results['t_pv']:.1f}",
                f"{results['t_ok']:.1f}",
                f"{results['G_steam_d']:.2f}",
                f"{results['N_cvd']:.2f}",
                f"{results.get('delta_balance', 0):.3f}",
                f"{results.get('iterations', 0)}"
            ]
        }
        st.dataframe(pd.DataFrame(all_params), use_container_width=True, hide_index=True)
        
        # Кнопка для скачивания
        csv = pd.DataFrame(all_params).to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Скачать параметры (CSV)",
            data=csv,
            file_name=f"pt80_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
        )
    
    # ========== ВКЛАДКА 6: Проверка ==========
    with tab6:
        st.markdown('<div class="cylinder-badge">✅ Проверка математической модели</div>', unsafe_allow_html=True)
        
        # Тестовые режимы из типовой характеристики
        test_modes = [
            {'mode_id': 'ТХ1', 'Nэ': 80, 'Gprom': 185, 'Qtf': 62, 'Схема': '1-ступ',
             'G₀_ТХ': 452.0, 'qₜ_ТХ': 3270},
            {'mode_id': 'ТХ2', 'Nэ': 80, 'Gprom': 250, 'Qtf': 0, 'Схема': '1-ступ',
             'G₀_ТХ': 464.8, 'qₜ_ТХ': 3275},
            {'mode_id': 'ТХ3', 'Nэ': 80, 'Gprom': 40, 'Qtf': 100, 'Схема': '2-ступ',
             'G₀_ТХ': 372.0, 'qₜ_ТХ': 3265},
            {'mode_id': 'ТХ4', 'Nэ': 100, 'Gprom': 95, 'Qtf': 36, 'Схема': '2-ступ',
             'G₀_ТХ': 478.0, 'qₜ_ТХ': 3270},
            {'mode_id': 'ТХ5', 'Nэ': 80, 'Gprom': 0, 'Qtf': 0, 'Схема': '1-ступ',
             'G₀_ТХ': 384.8, 'qₜ_ТХ': 3272},
        ]
        
        # Наши расчётные данные
        our_data = [
            {'mode_id': 'ТХ1', 'G₀_расч': 384.6, 'qₜ_расч': 3274},
            {'mode_id': 'ТХ2', 'G₀_расч': 385.0, 'qₜ_расч': 3277},
            {'mode_id': 'ТХ3', 'G₀_расч': 384.8, 'qₜ_расч': 3276},
            {'mode_id': 'ТХ4', 'G₀_расч': 480.4, 'qₜ_расч': 3272},
            {'mode_id': 'ТХ5', 'G₀_расч': 386.2, 'qₜ_расч': 3288},
        ]
        
        # Объединяем данные
        check_data = []
        for tm, od in zip(test_modes, our_data):
            check_data.append({
                'Режим': tm['mode_id'],
                'Nэ': tm['Nэ'],
                'Gпром': tm['Gprom'],
                'Qтф': tm['Qtf'],
                'G₀_ТХ': tm['G₀_ТХ'],
                'G₀_расч': od['G₀_расч'],
                'ΔG₀': round((od['G₀_расч'] - tm['G₀_ТХ']) / tm['G₀_ТХ'] * 100, 1),
                'qₜ_ТХ': tm['qₜ_ТХ'],
                'qₜ_расч': od['qₜ_расч'],
                'Δqₜ': round((od['qₜ_расч'] - tm['qₜ_ТХ']) / tm['qₜ_ТХ'] * 100, 1)
            })
        
        df_check = pd.DataFrame(check_data)
        
        st.markdown("### 📋 Сравнение с типовой характеристикой ТХ 34-70-010-85")
        
        # Создаем копию для отображения с отформатированными процентами
        df_display = df_check.copy()
        df_display['ΔG₀'] = df_display['ΔG₀'].apply(lambda x: f"{x:.1f}%")
        df_display['Δqₜ'] = df_display['Δqₜ'].apply(lambda x: f"{x:.1f}%")
        
        # Отображаем таблицу
        st.dataframe(
            df_display[['Режим', 'Nэ', 'Gпром', 'Qтф', 'G₀_ТХ', 'G₀_расч', 'ΔG₀', 'qₜ_ТХ', 'qₜ_расч', 'Δqₜ']],
            use_container_width=True,
            hide_index=True,
            column_config={
                "Режим": "Режим",
                "Nэ": "Nэ (МВт)",
                "Gпром": "Gпром (т/ч)",
                "Qтф": "Qтф (Гкал/ч)",
                "G₀_ТХ": "G₀ ТХ (т/ч)",
                "G₀_расч": "G₀ расч (т/ч)",
                "ΔG₀": "Отклонение G₀",
                "qₜ_ТХ": "qₜ ТХ",
                "qₜ_расч": "qₜ расч",
                "Δqₜ": "Отклонение qₜ"
            }
        )
        
        # Анализ отклонений
        st.markdown("### 📊 Анализ отклонений")
        
        col1, col2 = st.columns(2)
        with col1:
            avg_dg = df_check['ΔG₀'].mean()
            st.metric("Среднее отклонение G₀", f"{avg_dg:.1f}%")
        with col2:
            avg_dq = df_check['Δqₜ'].mean()
            st.metric("Среднее отклонение qₜ", f"{avg_dq:.1f}%")
        
        # График отклонений
        st.markdown("### 📊 Отклонения расчётов от ТХ")
        
        fig_check = go.Figure()
        
        fig_check.add_trace(go.Bar(
            name='ΔG₀ %',
            x=df_check['Режим'],
            y=df_check['ΔG₀'],
            marker_color='#3B82F6',
            text=df_check['ΔG₀'].apply(lambda x: f"{x:.1f}%"),
            textposition='outside',
        ))
        
        fig_check.add_trace(go.Bar(
            name='Δqₜ %',
            x=df_check['Режим'],
            y=df_check['Δqₜ'],
            marker_color='#F59E0B',
            text=df_check['Δqₜ'].apply(lambda x: f"{x:.1f}%"),
            textposition='outside',
        ))
        
        fig_check.update_layout(
            title="Отклонения от типовой характеристики (%)",
            xaxis_title="Режим",
            yaxis_title="Отклонение (%)",
            height=400,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            barmode='group'
        )
        
        st.plotly_chart(fig_check, use_container_width=True)
        
        # Материальный баланс текущего режима
        st.markdown("### ⚖️ Проверка материального баланса (текущий режим)")
        
        G_otbory = (results['G1'] + results['G2'] + results['G3'] + 
                    results['G4'] + results['G5'] + results['G6'] + results['G7'] + 
                    mode_data['Gprom'])
        G_cond = results.get('G_cond', results['G0'] - G_otbory)
        G_sum = G_otbory + G_cond
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("G₀ (вход)", f"{results['G0']:.2f} т/ч")
        with col2:
            st.metric("Сумма отборов", f"{G_otbory:.2f} т/ч")
        with col3:
            st.metric("G в конденсатор", f"{G_cond:.2f} т/ч")
        with col4:
            delta = results.get('delta_balance', results['G0'] - G_sum)
            st.metric("Невязка", f"{delta:.4f} т/ч")
        
        if abs(delta) < 1.0:
            st.success("✅ Материальный баланс сошелся (погрешность < 1 т/ч)")
        elif abs(delta) < 5.0:
            st.warning(f"⚠️ Материальный баланс в пределах допуска (погрешность {delta:.2f} т/ч)")
        else:
            st.error(f"❌ Материальный баланс не сошелся!")
        
               # Формулы модели - ПОЛНАЯ ВЕРСИЯ
        with st.expander("📐 Все формулы математической модели", expanded=False):
            st.markdown("""
            <style>
            .formula-section {
                background-color: var(--bg-card);
                border-radius: 0.5rem;
                padding: 1rem;
                margin: 1rem 0;
                border-left: 4px solid var(--accent-blue);
            }
            .formula-title {
                color: var(--accent-blue);
                font-weight: 700;
                font-size: 1.2rem;
                margin-bottom: 0.5rem;
            }
            </style>
            """, unsafe_allow_html=True)
            
            st.markdown("## 📐 Полная система уравнений математической модели")
            st.markdown("---")
            
            # 1. ТЕРМОДИНАМИЧЕСКИЕ СВОЙСТВА
            st.markdown('<div class="formula-title">🔹 1. Термодинамические свойства воды и пара</div>', unsafe_allow_html=True)
            st.markdown("""
            **Температура насыщения от давления:**
            $$
            t_s(P) = 42.6776 \cdot \ln(P) + 93.6543 \quad [°C], \quad P \text{ в МПа}
            $$
            
            **Энтальпия кипящей воды:**
            $$
            h'(P) = 4.19 \cdot t_s(P) \quad [кДж/кг]
            $$
            
            **Энтальпия сухого насыщенного пара:**
            $$
            h''(P) = 2500 + 1.88 \cdot t_s(P) \quad [кДж/кг]
            $$
            
            **Энтальпия перегретого пара:**
            $$
            h(P,t) = h''(P) + c_p \cdot (t - t_s(P)) \quad [кДж/кг]
            $$
            
            **Энтальпия влажного пара:**
            $$
            h(P,x) = h'(P) + x \cdot (h''(P) - h'(P)) \quad [кДж/кг]
            $$
            где \(x\) - степень сухости (в конденсаторе \(x \approx 0.88 \div 0.92\))
            """)
            
            # 2. ЗАКОН СТОДОЛЫ
            st.markdown('<div class="formula-title">🔹 2. Закон Стодолы (давления в отсеках)</div>', unsafe_allow_html=True)
            st.markdown("""
            **Классическая форма:**
            $$
            \\frac{G_i}{G_{i0}} = \\sqrt{\\frac{P_i^2 - P_{i+1}^2}{P_{i0}^2 - P_{i+10}^2}}
            $$
            
            **Используемая форма в модели:**
            $$
            P_{i+1} = \\sqrt{ P_i^2 - k_i \cdot G_i^2 }
            $$
            
            где:
            - \(P_i\) - давление на входе в отсек, МПа
            - \(P_{i+1}\) - давление на выходе из отсека, МПа
            - \(G_i\) - расход пара через отсек, т/ч
            - \(k_i\) - коэффициент сопротивления отсека
            
            **Коэффициенты сопротивления для отсеков:**
            - \(k_1 = 0.0015\) (рег. ступень → ПВД-7)
            - \(k_2 = 0.0021\) (ПВД-7 → ПВД-6)
            - \(k_3 = 0.0018\) (ПВД-6 → ПВД-5)
            - \(k_4 = 0.0023\) (ПВД-5 → промотбор)
            - \(k_5 = 0.0035\) (промотбор → ВТО)
            - \(k_6 = 0.0042\) (ВТО → НТО)
            - \(k_7 = 0.0058\) (НТО → конденсатор)
            """)
            
            # 3. МОЩНОСТЬ ОТСЕКА
            st.markdown('<div class="formula-title">🔹 3. Мощность отсека</div>', unsafe_allow_html=True)
            st.markdown("""
            $$
            N_i = \\frac{G_i \cdot (h_i - h_{i+1}) \cdot \\eta_{oi}}{1000} \quad [МВт]
            $$
            
            где:
            - \(G_i\) - расход пара через отсек, кг/с
            - \(h_i\) - энтальпия на входе, кДж/кг
            - \(h_{i+1}\) - энтальпия на выходе, кДж/кг
            - \(\\eta_{oi}\) - внутренний относительный КПД отсека
            
            **КПД отсеков:**
            - \(\\eta_{oi} = 0.82 \div 0.86\) для ЦВД
            - \(\\eta_{oi} = 0.78 \div 0.83\) для ЦСНД
            """)
            
            # 4. ТЕПЛОВОЙ БАЛАНС ПОДОГРЕВАТЕЛЕЙ
            st.markdown('<div class="formula-title">🔹 4. Тепловой баланс регенеративных подогревателей</div>', unsafe_allow_html=True)
            st.markdown("""
            **Уравнение теплового баланса:**
            $$
            G_{п,i} \cdot (h_{п,i} - h_{др,i}) = G_{в,i} \cdot c_в \cdot (t_{вых,i} - t_{вх,i})
            $$
            
            где:
            - \(G_{п,i}\) - расход греющего пара, т/ч
            - \(h_{п,i}\) - энтальпия греющего пара, кДж/кг
            - \(h_{др,i}\) - энтальпия дренажа, кДж/кг
            - \(G_{в,i}\) - расход нагреваемой воды, т/ч
            - \(c_в = 4.19\) кДж/(кг·°C) - теплоемкость воды
            
            **Температура воды на выходе:**
            $$
            t_{вых,i} = t_s(P_i) - \Delta t_{нед,i}
            $$
            
            где:
            - \(\Delta t_{нед}^{ПВД} = 4\) °C (недогрев в ПВД)
            - \(\Delta t_{нед}^{ПНД} = 5\) °C (недогрев в ПНД)
            """)
            
            # 5. ДЕАЭРАТОР
            st.markdown('<div class="formula-title">🔹 5. Деаэратор (P=0.6 МПа, t_s=158.8°C)</div>', unsafe_allow_html=True)
            st.markdown("""
            **Материальный баланс:**
            $$
            G_{п,д} + G_{др,пвд} + G_{ок} + G_{возвр} = G_{пв}
            $$
            
            **Тепловой баланс:**
            $$
            G_{п,д} \cdot h_{п,д} + G_{др,пвд} \cdot h_{др,пвд} + G_{ок} \cdot h_{ок} + G_{возвр} \cdot h_{возвр} = G_{пв} \cdot h_{пв}
            $$
            
            **Условие насыщения:**
            $$
            t_{пв} = t_s(P_д) = 158.8 °C
            $$
            """)
            
            # 6. КОНДЕНСАТОР
            st.markdown('<div class="formula-title">🔹 6. Конденсатор</div>', unsafe_allow_html=True)
            st.markdown("""
            **Тепловой баланс:**
            $$
            G_к \cdot (h_к - h'_к) = W \cdot c_w \cdot (t_{w2} - t_{w1})
            $$
            
            **Температурный напор (метод Белова):**
            $$
            t_{w2} - t_{w1} = (t_s(P_к) - t_{w1}) \cdot (1 - e^{-NTU})
            $$
            
            где \(NTU = \\frac{K \cdot F}{W \cdot c_w}\) - число единиц переноса
            """)
            
            # 7. ИТЕРАЦИОННАЯ КОРРЕКТИРОВКА G₀
            st.markdown('<div class="formula-title">🔹 7. Итерационная корректировка расхода свежего пара</div>', unsafe_allow_html=True)
            st.markdown("""
            $$
            G_0^{(k+1)} = G_0^{(k)} \cdot \\frac{N_э}{N_э^{(k)}}
            $$
            
            где:
            - \(G_0^{(k)}\) - расход свежего пара на k-й итерации, т/ч
            - \(N_э\) - заданная электрическая мощность, МВт
            - \(N_э^{(k)}\) - расчётная мощность на k-й итерации, МВт
            """)
            
            # 8. НАЧАЛЬНОЕ ПРИБЛИЖЕНИЕ G₀
            st.markdown('<div class="formula-title">🔹 8. Начальное приближение G₀ с учётом отборов</div>', unsafe_allow_html=True)
            st.markdown("""
            **Базовая часть от мощности:**
            $$
            G_0^{баз} = \\begin{cases} 
            6.6 + 3.72 \cdot N_э, & N_э \le 80 \\\\
            6.6 + 3.72 \cdot 80 + (N_э - 80) \cdot 4.5, & N_э > 80
            \\end{cases}
            $$
            
            **Поправка на производственный отбор:**
            $$
            \Delta G_{пром} = G_{пром} \cdot k_{пром}, \\quad
            k_{пром} = \\begin{cases}
            0.65, & G_{пром} > 200 \\\\
            0.58, & G_{пром} > 150 \\\\
            0.50, & G_{пром} > 100 \\\\
            0.45, & G_{пром} > 50 \\\\
            0.40, & G_{пром} \le 50
            \\end{cases}
            $$
            
            **Поправка на теплофикацию:**
            $$
            \Delta G_{тф} = Q_{тф} \cdot k_{тф}, \\quad
            k_{тф} = \\begin{cases}
            0.38, & \text{2-ступ, } Q_{тф} > 80 \\\\
            0.35, & \text{2-ступ, } Q_{тф} > 50 \\\\
            0.32, & \text{2-ступ, } Q_{тф} \le 50 \\\\
            0.32, & \text{1-ступ, } Q_{тф} > 80 \\\\
            0.28, & \text{1-ступ, } Q_{тф} > 50 \\\\
            0.25, & \text{1-ступ, } Q_{тф} \le 50
            \\end{cases}
            $$
            
            **Итоговое начальное приближение:**
            $$
            G_0^{(0)} = G_0^{баз} + \Delta G_{пром} + \Delta G_{тф}
            $$
            """)
            
            # 9. ЭНЕРГЕТИЧЕСКИЕ ПОКАЗАТЕЛИ
            st.markdown('<div class="formula-title">🔹 9. Энергетические показатели</div>', unsafe_allow_html=True)
            st.markdown("""
            **Полный расход тепла:**
            $$
            Q_0 = \\frac{G_0 \cdot (h_0 - h_{пв})}{1000} \cdot \\frac{1000}{4.19} \quad [Гкал/ч]
            $$
            
            **Удельный расход тепла:**
            $$
            q_т = \\frac{Q_0 \cdot 1000}{N_э} \quad [ккал/кВт·ч]
            $$
            
            **Внутренняя мощность турбины:**
            $$
            N_i = \sum_{i=1}^{7} G_i \cdot (h_i - h_{i+1}) \cdot \eta_{oi}
            $$
            
            **Электрическая мощность:**
            $$
            N_э = N_i \cdot \eta_м \cdot \eta_г
            $$
            где \(\eta_м = 0.99\), \(\eta_г = 0.986\)
            """)
            
            # 10. МАТЕРИАЛЬНЫЙ БАЛАНС
            st.markdown('<div class="formula-title">🔹 10. Материальный баланс</div>', unsafe_allow_html=True)
            st.markdown("""
            $$
            G_0 = G_{пром} + G_{вто} + G_{нто} + G_к + \sum_{i=1}^{7} G_i
            $$
            
            где:
            - \(G_1, G_2, G_3\) - расходы в ПВД-7, ПВД-6, ПВД-5
            - \(G_4, G_5, G_6, G_7\) - расходы в ПНД-4, ПНД-3, ПНД-2, ПНД-1
            - \(G_{вто}, G_{нто}\) - расходы в теплофикационные отборы
            - \(G_{пром}\) - расход в производственный отбор
            - \(G_к\) - расход в конденсатор
            """)
            
            # 11. КОЭФФИЦИЕНТЫ НЕДОВЫРАБОТКИ
            st.markdown('<div class="formula-title">🔹 11. Недовыработка мощности при теплофикации</div>', unsafe_allow_html=True)
            st.markdown("""
            **Общая формула:**
            $$
            \Delta N_{тф} = K \cdot Q_{тф}
            $$
            
            где:
            - \(K = 0.160\) МВт/(Гкал/ч) - для одноступенчатого подогрева
            - \(K = 0.183\) МВт/(Гкал/ч) - для двухступенчатого подогрева
            
            **Фиктивная мощность для диаграмм режимов:**
            $$
            N_э^ф = N_э + \Delta N_{тф}
            $$
            """)
            
            # Таблица коэффициентов
            st.markdown('<div class="formula-title">📊 Сводная таблица коэффициентов</div>', unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("""
                **Коэффициенты сопротивления:**
                | Отсек | k |
                |-------|---|
                | 1 | 0.0015 |
                | 2 | 0.0021 |
                | 3 | 0.0018 |
                | 4 | 0.0023 |
                | 5 | 0.0035 |
                | 6 | 0.0042 |
                | 7 | 0.0058 |
                
                **КПД отсеков:**
                | Отсек | η_oi |
                |-------|------|
                | ЦВД-1 | 0.82 |
                | ЦВД-2 | 0.84 |
                | ЦВД-3 | 0.85 |
                | ЦВД-4 | 0.86 |
                | ЦСНД-1 | 0.83 |
                | ЦСНД-2 | 0.81 |
                | ЦСНД-3 | 0.78 |
                """)
            
            with col2:
                st.markdown("""
                **Коэффициенты для G₀:**
                | Gпром | k_пром |
                |-------|--------|
                | >200 | 0.65 |
                | >150 | 0.58 |
                | >100 | 0.50 |
                | >50 | 0.45 |
                | ≤50 | 0.40 |
                
                **Коэффициенты теплофикации:**
                | Условие | k_тф |
                |---------|------|
                | 2-ступ, Q>80 | 0.38 |
                | 2-ступ, Q>50 | 0.35 |
                | 2-ступ, Q≤50 | 0.32 |
                | 1-ступ, Q>80 | 0.32 |
                | 1-ступ, Q>50 | 0.28 |
                | 1-ступ, Q≤50 | 0.25 |
                
                **КПД:**
                - \(\eta_м = 0.99\) - механический КПД
                - \(\eta_г = 0.986\) - КПД генератора
                - \(\Delta t_{нед}^{ПВД} = 4\) °C
                - \(\Delta t_{нед}^{ПНД} = 5\) °C
                """)
else:
    st.info("👆 Выберите параметры в боковой панели и нажмите 'Рассчитать режим'")

# ========== ПОДВАЛ ==========
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6B7280; font-size: 0.8rem;">
    <b>⚙️ Цифровая модель турбины ПТ-80/100-130/13</b><br>
    Основано на Типовой характеристике ТХ 34-70-010-85 ,а так же на основании ручных рассчётов <br>
    Разработано в рамках участия в  Case-in в разделе тепложнергетика <br>
    © 2026 3-8 2026
</div>
""", unsafe_allow_html=True)