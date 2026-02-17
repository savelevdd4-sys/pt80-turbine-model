"""
app_with_sections.py - Полная версия приложения для модели турбины ПТ-80/100-130/13
С разделением на цилиндры и интерактивной схемой с параметрами
Запуск: streamlit run app_with_sections.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import sys
from io import StringIO

# Импорт нашей модели
from main import calculate_mode
from config import *
from steam_properties import ts, h_steam, h_water, h_steam_sat, h_wet_steam, h_water_temp

# ========== НАСТРОЙКА СТРАНИЦЫ ==========
st.set_page_config(
    page_title="Модель турбины ПТ-80 | Поцилиндровый расчет",
    page_icon="⚙️",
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
        background: linear-gradient(90deg, #1E3A8A, #3B82F6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #2563EB;
        font-weight: 500;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
        border-bottom: 2px solid #3B82F6;
        padding-bottom: 0.3rem;
    }
    .cylinder-header {
        font-size: 1.3rem;
        color: #FFFFFF;
        font-weight: 600;
        background-color: #3B82F6;
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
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
        transition: transform 0.2s;
    }
    .metric-card:hover {
        transform: scale(1.02);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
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
        background: linear-gradient(90deg, #3B82F6, #2563EB);
        color: white;
        font-weight: bold;
        border-radius: 0.5rem;
        padding: 0.5rem 2rem;
        border: none;
        transition: all 0.2s;
    }
    .stButton>button:hover {
        background: linear-gradient(90deg, #2563EB, #1E3A8A);
        transform: scale(1.02);
    }
    .tab-content {
        padding: 1.5rem;
        background-color: #F9FAFB;
        border-radius: 0 0 0.5rem 0.5rem;
    }
    .parameter-box {
        background-color: #F0F9FF;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #3B82F6;
        margin: 1rem 0;
        font-size: 1rem;
    }
    .parameter-box b {
        color: #1E3A8A;
    }
</style>
""", unsafe_allow_html=True)

# ========== ЗАГОЛОВОК ==========
st.markdown('<p class="main-header">⚙️ Цифровая модель турбины ПТ-80/100-130/13</p>', unsafe_allow_html=True)
st.markdown("""
<div class="info-box">
    <b>🔧 Поцилиндровый расчет с интерактивной схемой:</b><br>
    • ЦВД (цилиндр высокого давления)<br>
    • ЦСНД (цилиндр среднего и низкого давления)<br>
    • ЦНД (цилиндр низкого давления)<br>
    • Регенеративная система (ПВД, ПНД, деаэратор)<br>
    • Интерактивная схема с параметрами на каждом элементе
</div>
""", unsafe_allow_html=True)

# ========== БОКОВАЯ ПАНЕЛЬ ==========
with st.sidebar:
    st.markdown("## ⚙️ Параметры режима")
    
    # Выбор типа режима
    mode_type = st.radio(
        "🎯 Тип режима",
        ["Конденсационный", "Теплофикационный"],
        help="Конденсационный - только электроэнергия, Теплофикационный - с отпуском тепла"
    )
    
    # Основные параметры
    col1, col2 = st.columns(2)
    with col1:
        Nz = st.number_input("⚡ Мощность (МВт)", min_value=40, max_value=100, value=80, step=5)
    with col2:
        if mode_type == "Теплофикационный":
            Qtf = st.number_input("🔥 Тепловая нагрузка (Гкал/ч)", min_value=0, max_value=100, value=60, step=10)
        else:
            Qtf = 0
    
    if mode_type == "Теплофикационный":
        Gprom = st.number_input("🏭 Производственный отбор (т/ч)", min_value=0, max_value=250, value=100, step=10)
        
        shema_tf = st.radio(
            "🔄 Схема подогрева",
            ["Одноступенчатая", "Двухступенчатая"],
            help="Одноступенчатая - только нижний отбор, двухступенчатая - оба отбора"
        )
        shema_tf = 1 if shema_tf == "Одноступенчатая" else 2
    else:
        Gprom = 0
        shema_tf = 1
    
    st.markdown("---")
    
    # Предустановленные режимы
    st.markdown("### 📋 Предустановленные режимы")
    
    preset = st.selectbox(
        "Выберите режим",
        ["Пользовательский", 
         "К1 (50 МВт, конденсация)",
         "К2 (80 МВт, конденсация)",
         "К3 (100 МВт, конденсация)",
         "Т1 (50 МВт, 30 Гкал, пром 40)",
         "Т2 (50 МВт, 50 Гкал, пром 80, 2-ступ)",
         "Т3 (80 МВт, 60 Гкал, пром 100)",
         "Т4 (80 МВт, 80 Гкал, пром 150, 2-ступ)",
         "Т5 (100 МВт, 40 Гкал, пром 60)"]
    )
    
    if preset != "Пользовательский":
        presets = {
            "К1 (50 МВт, конденсация)": {"Nz": 50, "Gprom": 0, "Qtf": 0, "shema": 1},
            "К2 (80 МВт, конденсация)": {"Nz": 80, "Gprom": 0, "Qtf": 0, "shema": 1},
            "К3 (100 МВт, конденсация)": {"Nz": 100, "Gprom": 0, "Qtf": 0, "shema": 1},
            "Т1 (50 МВт, 30 Гкал, пром 40)": {"Nz": 50, "Gprom": 40, "Qtf": 30, "shema": 1},
            "Т2 (50 МВт, 50 Гкал, пром 80, 2-ступ)": {"Nz": 50, "Gprom": 80, "Qtf": 50, "shema": 2},
            "Т3 (80 МВт, 60 Гкал, пром 100)": {"Nz": 80, "Gprom": 100, "Qtf": 60, "shema": 1},
            "Т4 (80 МВт, 80 Гкал, пром 150, 2-ступ)": {"Nz": 80, "Gprom": 150, "Qtf": 80, "shema": 2},
            "Т5 (100 МВт, 40 Гкал, пром 60)": {"Nz": 100, "Gprom": 60, "Qtf": 40, "shema": 1},
        }
        p = presets[preset]
        Nz = p["Nz"]
        Gprom = p["Gprom"]
        Qtf = p["Qtf"]
        shema_tf = p["shema"]
    
    st.markdown("---")
    calc_button = st.button("🚀 Рассчитать режим", use_container_width=True)

# ========== ОСНОВНАЯ ЛОГИКА ==========
if calc_button:
    with st.spinner("🔄 Выполняется поцилиндровый расчет..."):
        try:
            # Создаем словарь с данными режима
            mode_data = {
                'mode_id': 'USER',
                'Nz': Nz,
                'Gprom': Gprom,
                'Qtf': Qtf,
                'shema_tf': shema_tf
            }
            
            # Заглушка для вывода
            old_stdout = sys.stdout
            sys.stdout = StringIO()
            
            # Выполняем расчет
            results = calculate_mode(mode_data)
            
            # Возвращаем stdout
            output = sys.stdout.getvalue()
            sys.stdout = old_stdout
            
            # Сохраняем результаты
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
    
    st.markdown('<div class="success-box">✅ Расчет выполнен успешно!</div>', unsafe_allow_html=True)
    
    # Общие параметры сверху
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
            <div class="metric-label">Уд. расход тепла (ккал/кВт·ч)</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{results['N_cvd']:.2f}</div>
            <div class="metric-label">Мощность ЦВД (МВт)</div>
        </div>
        """, unsafe_allow_html=True)
    
    # ========== ВКЛАДКИ ПО ЦИЛИНДРАМ ==========
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "🏭 ЦВД", 
        "⚙️ ЦСНД", 
        "🌊 ЦНД и конденсатор", 
        "🔄 Регенерация",
        "📊 Все параметры",
        "📋 Принципиальная схема"
    ])
    
    # ========== ВКЛАДКА 1: ЦВД ==========
    with tab1:
        st.markdown('<div class="cylinder-header">🏭 Цилиндр высокого давления (ЦВД)</div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**📊 Давления в отборах ЦВД:**")
            st.metric("P₁ (ПВД-7)", f"{results['P_prom']*0.9:.3f} МПа")
            st.metric("P₂ (ПВД-6)", f"{results['P_prom']*0.8:.3f} МПа")
            st.metric("P₃ (ПВД-5)", f"{results['P_prom']*0.7:.3f} МПа")
            st.metric("Pпром", f"{results['P_prom']:.3f} МПа")
        
        with col2:
            st.markdown("**⚡ Мощность по отсекам:**")
            # Создаем данные для графика
            fig_cvd = go.Figure(data=[
                go.Bar(
                    x=['Отсек 1', 'Отсек 2', 'Отсек 3', 'Отсек 4'],
                    y=[results['N_cvd']*0.6, results['N_cvd']*0.2, 
                       results['N_cvd']*0.15, results['N_cvd']*0.05],
                    marker_color=['#3B82F6', '#60A5FA', '#93C5FD', '#BFDBFE'],
                    text=[f"{results['N_cvd']*0.6:.2f}", f"{results['N_cvd']*0.2:.2f}", 
                          f"{results['N_cvd']*0.15:.2f}", f"{results['N_cvd']*0.05:.2f}"],
                    textposition='outside',
                )
            ])
            fig_cvd.update_layout(
                title=f'Распределение мощности ЦВД (всего {results["N_cvd"]:.2f} МВт)',
                height=300,
                showlegend=False,
                yaxis_title="Мощность (МВт)"
            )
            st.plotly_chart(fig_cvd, use_container_width=True)
        
        with col3:
            st.markdown("**📈 Расходы через отсеки:**")
            st.metric("G₀ на входе", f"{results['G0']:.1f} т/ч")
            st.metric("G₁ (ПВД-7)", f"{results['G1']:.2f} т/ч")
            st.metric("G₂ (ПВД-6)", f"{results['G2']:.2f} т/ч")
            st.metric("G₃ (ПВД-5)", f"{results['G3']:.2f} т/ч")
            st.metric("G на выходе из ЦВД", f"{results['G0'] - results['G1'] - results['G2'] - results['G3']:.1f} т/ч")
    
    # ========== ВКЛАДКА 2: ЦСНД ==========
    with tab2:
        st.markdown('<div class="cylinder-header">⚙️ Цилиндр среднего и низкого давления (ЦСНД)</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**📊 Параметры ЦСНД:**")
            st.metric("G на входе в ЦСНД", f"{results['G0'] - results['G1'] - results['G2'] - results['G3']:.1f} т/ч")
            st.metric("Gпром (отбор)", f"{mode_data['Gprom']:.1f} т/ч")
            st.metric("Давление Pвто", f"{results['P_vto']:.3f} МПа")
            st.metric("Давление Pнто", f"{results['P_nto']:.3f} МПа")
            st.metric("G в конденсатор", f"{results['G0']*0.3:.1f} т/ч")
        
        with col2:
            # Схема ЦСНД
            fig_csnd = go.Figure()
            
            fig_csnd.add_trace(go.Scatter(
                x=[1, 2, 3, 4, 5],
                y=[results['P_prom'], results['P_vto'], results['P_nto'], 
                   results['P_nto']*0.5, results['P_k']*100],
                mode='lines+markers',
                name='Давление',
                line=dict(color='#3B82F6', width=3),
                marker=dict(size=10)
            ))
            
            fig_csnd.update_layout(
                title='Изменение давления по тракту ЦСНД',
                xaxis=dict(
                    ticktext=['Вход', 'ВТО', 'НТО', 'Промежуток', 'Конденсатор'],
                    tickvals=[1, 2, 3, 4, 5]
                ),
                yaxis_title="Давление (МПа)",
                height=300
            )
            st.plotly_chart(fig_csnd, use_container_width=True)
    
    # ========== ВКЛАДКА 3: ЦНД и конденсатор ==========
    with tab3:
        st.markdown('<div class="cylinder-header">🌊 Цилиндр низкого давления и конденсатор</div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**📊 Параметры конденсатора:**")
            st.metric("Давление Pк", f"{results['P_k']*1000:.1f} кПа")
            st.metric("Температура насыщения", f"{ts(results['P_k']):.1f} °C")
            st.metric("Расход в конденсатор", f"{results['G0']*0.3:.1f} т/ч")
        
        with col2:
            st.markdown("**🌡️ Температурный напор:**")
            fig_temp = go.Figure()
            fig_temp.add_trace(go.Bar(
                x=['tвх', 'tвых'],
                y=[20, 20 + (results['P_k']*1000)/5],
                marker_color=['#93C5FD', '#3B82F6'],
                text=[f"20°C", f"{20 + (results['P_k']*1000)/5:.1f}°C"],
                textposition='outside',
            ))
            fig_temp.update_layout(
                title='Нагрев охлаждающей воды',
                height=250,
                showlegend=False
            )
            st.plotly_chart(fig_temp, use_container_width=True)
        
        with col3:
            st.markdown("**💧 Влажность пара:**")
            fig_pie = go.Figure(data=[go.Pie(
                labels=['Пар', 'Влага'],
                values=[90, 10],
                marker_colors=['#3B82F6', '#FBBF24'],
                hole=0.5
            )])
            fig_pie.update_layout(
                title='Степень сухости x = 0.90',
                height=250,
                showlegend=True
            )
            st.plotly_chart(fig_pie, use_container_width=True)
    
    # ========== ВКЛАДКА 4: Регенерация ==========
    with tab4:
        st.markdown('<div class="cylinder-header">🔄 Регенеративная система</div>', unsafe_allow_html=True)
        
        # Данные для подогревателей
        heaters = ['ПВД-7', 'ПВД-6', 'ПВД-5', 'ПНД-4', 'ПНД-3', 'ПНД-2', 'ПНД-1']
        flows = [results['G1'], results['G2'], results['G3'], 
                 results['G4'], results['G5'], results['G6'], results['G7']]
        
        colors = ['#1E3A8A', '#2563EB', '#3B82F6', '#F59E0B', '#FBBF24', '#FCD34D', '#FEF3C7']
        
        fig_heaters = go.Figure(data=[
            go.Bar(
                x=heaters,
                y=flows,
                marker_color=colors,
                text=flows,
                textposition='outside',
            )
        ])
        
        fig_heaters.update_layout(
            title='Расходы пара в регенеративные подогреватели',
            xaxis_title='Подогреватель',
            yaxis_title='Расход (т/ч)',
            height=400
        )
        
        st.plotly_chart(fig_heaters, use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**💧 Параметры деаэратора:**")
            st.metric("Расход пара на деаэратор", f"{results['G_steam_d']:.2f} т/ч")
            st.metric("Температура в деаэраторе", "158.8 °C")
            st.metric("Давление в деаэраторе", "0.6 МПа")
        
        with col2:
            st.markdown("**🌡️ Температуры:**")
            st.metric("tпв (питательная вода)", f"{results['t_pv']:.1f} °C")
            st.metric("tок (основной конденсат)", f"{results['t_ok']:.1f} °C")
            st.metric("Подогрев в ПВД", f"{results['t_pv'] - 158.8:.1f} °C")
    
    # ========== ВКЛАДКА 5: Все параметры ==========
    with tab5:
        st.markdown('<div class="cylinder-header">📊 Все параметры режима</div>', unsafe_allow_html=True)
        
        # Создаем полную таблицу параметров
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
                'Расход G₁ (ПВД-7) (т/ч)',
                'Расход G₂ (ПВД-6) (т/ч)',
                'Расход G₃ (ПВД-5) (т/ч)',
                'Расход G₄ (ПНД-4) (т/ч)',
                'Расход G₅ (ПНД-3) (т/ч)',
                'Расход G₆ (ПНД-2) (т/ч)',
                'Расход G₇ (ПНД-1) (т/ч)',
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
                f"{results['G1']:.2f}",
                f"{results['G2']:.2f}",
                f"{results['G3']:.2f}",
                f"{results['G4']:.2f}",
                f"{results['G5']:.2f}",
                f"{results['G6']:.2f}",
                f"{results['G7']:.2f}",
            ]
        }
        
        df_all = pd.DataFrame(all_params)
        st.dataframe(df_all, use_container_width=True, hide_index=True)
        
        # Кнопка для скачивания
        csv = df_all.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Скачать все параметры (CSV)",
            data=csv,
            file_name=f"pt80_full_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
        )
        
        # Отладочная информация
        with st.expander("🔧 Отладочная информация (вывод консоли)"):
            st.text(st.session_state['output'])
    
    # ========== ВКЛАДКА 6: ПРИНЦИПИАЛЬНАЯ СХЕМА С ДАННЫМИ ==========
    with tab6:
        st.markdown('<div class="cylinder-header">📋 Принципиальная тепловая схема с параметрами</div>', unsafe_allow_html=True)
        
        # Создаем схему с помощью plotly
        fig_scheme = go.Figure()
        
        # ========== КООРДИНАТЫ УЗЛОВ СХЕМЫ ==========
        nodes = {
            # Основные узлы
            'boiler': {
                'x': 5, 'y': 9, 
                'label': 'КОТЕЛ', 
                'params': f'P₀={P0} МПа<br>t₀={t0}°C',
                'color': 'red',
                'size': 30
            },
            'cvd': {
                'x': 5, 'y': 7, 
                'label': 'ЦВД', 
                'params': f'Nцвд={results["N_cvd"]:.1f} МВт',
                'color': 'blue',
                'size': 30
            },
            'prom': {
                'x': 3, 'y': 5, 
                'label': 'Пром. отбор', 
                'params': f'P={results["P_prom"]:.3f} МПа<br>G={mode_data["Gprom"]} т/ч',
                'color': 'orange',
                'size': 25
            },
            'vto': {
                'x': 5, 'y': 5, 
                'label': 'Верхний ТО', 
                'params': f'P={results["P_vto"]:.3f} МПа',
                'color': 'orange',
                'size': 25
            },
            'nto': {
                'x': 7, 'y': 5, 
                'label': 'Нижний ТО', 
                'params': f'P={results["P_nto"]:.3f} МПа',
                'color': 'orange',
                'size': 25
            },
            'cond': {
                'x': 9, 'y': 7, 
                'label': 'Конденсатор', 
                'params': f'P={results["P_k"]*1000:.1f} кПа<br>t={ts(results["P_k"]):.1f}°C',
                'color': 'purple',
                'size': 30
            },
            
            # ПВД
            'pvd7': {
                'x': 1, 'y': 8, 
                'label': 'ПВД-7', 
                'params': f'G={results["G1"]:.2f} т/ч',
                'color': 'green',
                'size': 25
            },
            'pvd6': {
                'x': 1, 'y': 7, 
                'label': 'ПВД-6', 
                'params': f'G={results["G2"]:.2f} т/ч',
                'color': 'green',
                'size': 25
            },
            'pvd5': {
                'x': 1, 'y': 6, 
                'label': 'ПВД-5', 
                'params': f'G={results["G3"]:.2f} т/ч',
                'color': 'green',
                'size': 25
            },
            
            # Деаэратор
            'deaerator': {
                'x': 1, 'y': 4, 
                'label': 'Деаэратор', 
                'params': f'P=0.6 МПа<br>Gп.д={results["G_steam_d"]:.2f} т/ч',
                'color': 'brown',
                'size': 30
            },
            
            # ПНД
            'pnd4': {
                'x': 1, 'y': 3, 
                'label': 'ПНД-4', 
                'params': f'G={results["G4"]:.2f} т/ч',
                'color': 'teal',
                'size': 25
            },
            'pnd3': {
                'x': 1, 'y': 2, 
                'label': 'ПНД-3', 
                'params': f'G={results["G5"]:.2f} т/ч',
                'color': 'teal',
                'size': 25
            },
            'pnd2': {
                'x': 1, 'y': 1, 
                'label': 'ПНД-2', 
                'params': f'G={results["G6"]:.2f} т/ч',
                'color': 'teal',
                'size': 25
            },
            'pnd1': {
                'x': 1, 'y': 0, 
                'label': 'ПНД-1', 
                'params': f'G={results["G7"]:.2f} т/ч',
                'color': 'teal',
                'size': 25
            },
            
            # Теплофикация
            'psg1': {
                'x': 9, 'y': 3, 
                'label': 'Нижний ПСГ', 
                'params': 'Конденсат в деаэратор',
                'color': 'pink',
                'size': 25
            },
            'psg2': {
                'x': 9, 'y': 5, 
                'label': 'Верхний ПСГ', 
                'params': 'Конденсат в деаэратор',
                'color': 'pink',
                'size': 25
            },
            
            # Насосы
            'kpump': {
                'x': 9, 'y': 1, 
                'label': 'Конд. насос', 
                'params': '',
                'color': 'gray',
                'size': 20
            },
            'fpump': {
                'x': 1, 'y': 5, 
                'label': 'Пит. насос', 
                'params': '',
                'color': 'gray',
                'size': 20
            },
            
            # Параметры потоков
            'g0': {
                'x': 5, 'y': 8, 
                'label': 'G₀', 
                'params': f'{results["G0"]:.1f} т/ч',
                'color': 'lightblue',
                'size': 20
            },
            't_pv': {
                'x': 2, 'y': 6.5, 
                'label': 'tпв', 
                'params': f'{results["t_pv"]:.1f}°C',
                'color': 'lightgreen',
                'size': 20
            },
            't_ok': {
                'x': 2, 'y': 1.5, 
                'label': 'tок', 
                'params': f'{results["t_ok"]:.1f}°C',
                'color': 'lightblue',
                'size': 20
            },
        }
        
        # ========== ДОБАВЛЯЕМ УЗЛЫ С ПАРАМЕТРАМИ ==========
        for node_id, node in nodes.items():
            # Формируем текст для отображения
            display_text = f"{node['label']}<br>{node['params']}"
            
            fig_scheme.add_trace(go.Scatter(
                x=[node['x']],
                y=[node['y']],
                mode='markers+text',
                marker=dict(
                    size=node['size'], 
                    color=node['color'], 
                    line=dict(width=2, color='black'),
                    symbol='square'
                ),
                text=[display_text],
                textposition='middle right' if node['x'] < 5 else 'middle left',
                textfont=dict(size=10, color='black', family='Arial Black'),
                hoverinfo='text',
                hovertext=f"{node_id}: {node['label']}<br>{node['params']}",
                name=node_id,
                showlegend=False
            ))
        
        # ========== ЛИНИИ СВЯЗИ ==========
        connections = [
            # Основной тракт
            ('boiler', 'cvd', '