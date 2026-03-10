import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import sys
from io import StringIO

from main import calculate_mode, print_separator
from config import *
from steam_properties import ts, h_steam, h_water, h_steam_sat, h_wet_steam, h_water_temp

st.set_page_config(
    page_title="ПТ-80 Турбина | Цифровая модель",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Основные цвета */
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
        color: white !important;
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
    
    /* Стили для боковой панели - БЕЛЫЕ И КРУПНЫЕ БУКВЫ */
    [data-testid="stSidebar"] {
        background-color: var(--bg-secondary);
        border-right: 1px solid var(--border-color);
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: white !important;
        font-size: 1.2rem !important;
        font-weight: 500 !important;
    }
    
    [data-testid="stSidebar"] .stMarkdown h1,
    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown h3 {
        color: white !important;
        font-size: 1.4rem !important;
        font-weight: 600 !important;
    }
    
    [data-testid="stSidebar"] .stRadio label {
        color: white !important;
        font-size: 1.1rem !important;
        font-weight: 500 !important;
    }
    
    [data-testid="stSidebar"] .stNumberInput label {
        color: white !important;
        font-size: 1.1rem !important;
        font-weight: 500 !important;
    }
    
    [data-testid="stSidebar"] .stSlider label {
        color: white !important;
        font-size: 1.1rem !important;
        font-weight: 500 !important;
    }
    
    [data-testid="stSidebar"] .stCheckbox label {
        color: white !important;
        font-size: 1.1rem !important;
        font-weight: 500 !important;
    }
    
    [data-testid="stSidebar"] .stInfo {
        font-size: 1rem !important;
        color: white !important;
        background-color: #2d3748 !important;
    }
    
    [data-testid="stSidebar"] .stButton button {
        font-size: 1.2rem !important;
        font-weight: 600 !important;
        padding: 0.75rem 1rem !important;
    }
    
    [data-testid="stSidebar"] .stExpander {
        color: white !important;
    }
    
    [data-testid="stSidebar"] .stExpander summary {
        font-size: 1.2rem !important;
        font-weight: 600 !important;
        color: white !important;
    }
    
    [data-testid="stSidebar"] .stExpander .stMarkdown {
        color: white !important;
        font-size: 1.1rem !important;
    }
    
    [data-testid="stSidebar"] hr {
        border-color: var(--border-color);
        margin: 1.5rem 0;
    }
    
    /* Белые цифры везде */
    .stMarkdown, .stMetric, .stDataFrame, .stTable {
        color: var(--text-primary) !important;
    }
    
    .stMetric label, .stMetric .metric-label {
        color: var(--text-secondary) !important;
    }
    
    .stMetric .metric-value {
        color: white !important;
    }
    
    .st-emotion-cache-1wivap2 {
        color: white !important;
    }
    
    /* Стили для формул */
    .formula-section {
        background: linear-gradient(135deg, var(--bg-card), var(--bg-secondary));
        border-radius: 1rem;
        padding: 1.5rem;
        margin: 1rem 0;
        border-left: 4px solid var(--accent-blue);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    
    .formula-title {
        color: var(--accent-blue);
        font-size: 1.2rem;
        font-weight: 600;
        margin-bottom: 1rem;
        border-bottom: 1px solid var(--border-color);
        padding-bottom: 0.5rem;
    }
    
    .formula-text {
        color: var(--text-primary);
        font-size: 1.1rem;
        font-family: 'Courier New', monospace;
        background-color: var(--bg-card);
        padding: 0.5rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    
    .katex { 
        color: white !important;
        font-size: 1.1rem !important;
    }
    
    .katex .mathnormal { 
        color: #FFD700 !important;
    }
    
    .formula-desc {
        color: var(--text-secondary);
        font-size: 0.9rem;
        margin-top: 0.5rem;
        font-style: italic;
    }
    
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
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        background-color: var(--bg-secondary);
        padding: 0.5rem;
        border-radius: 2rem;
        border: 1px solid var(--border-color);
        margin-bottom: 1rem;
        flex-wrap: wrap;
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
    
    h1, h2, h3, h4, h5, h6 {
        color: var(--text-primary) !important;
    }
    
    .stAlert {
        background-color: var(--bg-card);
        color: var(--text-primary);
        border: 1px solid var(--border-color);
        border-radius: 0.5rem;
    }
    
    .stAlert.success {
        background-color: #065f46;
        color: white;
    }
    
    .stAlert.error {
        background-color: #7f1d1d;
        color: white;
    }
    
    [data-testid="stDataFrame"] {
        background-color: var(--bg-card);
        color: var(--text-primary);
        border-radius: 0.5rem;
        border: 1px solid var(--border-color);
    }
    
    .js-plotly-plot {
        background-color: var(--bg-card) !important;
        border-radius: 1rem;
        padding: 0.5rem;
        border: 1px solid var(--border-color);
    }
    
    hr {
        border-color: var(--border-color);
    }
    
    .stDownloadButton button {
        background: linear-gradient(135deg, var(--accent-green), var(--accent-blue));
        color: white;
    }
    
    .info-box {
        background-color: var(--bg-card);
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid var(--accent-blue);
        margin: 1rem 0;
    }
    
    .mode-indicator {
        padding: 0.5rem;
        border-radius: 2rem;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: 600;
        color: white;
    }
    
    .cond-mode {
        background: linear-gradient(135deg, #3B82F6, #60A5FA);
    }
    
    .heat-mode {
        background: linear-gradient(135deg, #F59E0B, #FBBF24);
    }
</style>
""", unsafe_allow_html=True)

def generate_report(results, mode_data):
    """Генерация текстового отчёта"""
    report = f"""
{"="*60}
ОТЧЁТ О РАСЧЁТЕ РЕЖИМА ТУРБИНЫ ПТ-80/100-130/13
{"="*60}

ДАТА: {datetime.now().strftime('%d.%m.%Y %H:%M')}

ПАРАМЕТРЫ РЕЖИМА:
{"-"*40}
- Мощность: {results['Nz']} МВт
- Теплофикационная нагрузка: {mode_data['Qtf']} Гкал/ч

ОСНОВНЫЕ ПОКАЗАТЕЛИ:
{"-"*40}
- Расход пара G₀: {results['G0']:.1f} т/ч
- Расход тепла Q₀: {results['Q0']:.1f} Гкал/ч
- Уд. расход тепла qₜ: {results['q_t']:.0f} ккал/кВт·ч

ПАРАМЕТРЫ ОТБОРОВ:
{"-"*40}
- Pпром: {results['P_prom']:.3f} МПа
- Pвто: {results['P_vto']:.3f} МПа
- Pнто: {results['P_nto']:.3f} МПа
- Pк: {results['P_k']*1000:.1f} кПа

ТЕМПЕРАТУРЫ:
{"-"*40}
- tпв: {results['t_pv']:.1f} °C
- tок: {results['t_ok']:.1f} °C

РАСХОДЫ В ОТБОРЫ (т/ч):
{"-"*40}
- ПВД-7: {results['G1']:.2f}
- ПВД-6: {results['G2']:.2f}
- ПВД-5: {results['G3']:.2f}
- ПНД-4: {results['G4']:.2f}
- ПНД-3: {results['G5']:.2f}
- ПНД-2: {results['G6']:.2f}
- ПНД-1: {results['G7']:.2f}
- Пар на деаэратор: {results['G_steam_d']:.2f}

МОЩНОСТИ:
{"-"*40}
- Мощность ЦВД: {results['N_cvd']:.2f} МВт

ЭНЕРГЕТИЧЕСКИЕ ПОКАЗАТЕЛИ:
{"-"*40}
"""
    
    
    Q0_kW = results['Q0'] * 1163
    N_el_kW = results['Nz'] * 1000
    eta_brut = N_el_kW / Q0_kW * 100 if Q0_kW > 0 else 0
    b_el = 123 / eta_brut * 100 if eta_brut > 0 else 0
    revenue = results['Nz'] * 6500 * 1000 * 2.5 / 1e6
    
    report += f"""
- КПД брутто: {eta_brut:.1f}%
- Уд. расход топлива: {b_el:.1f} г у.т./кВт·ч
- Годовая выработка: {results['Nz'] * 6500:.0f} МВт·ч
- Годовая выручка: {revenue:.1f} млн руб

ПРОВЕРКА МАТЕРИАЛЬНОГО БАЛАНСА:
{"-"*40}
- G₀: {results['G0']:.2f} т/ч
- Сумма отборов: {results.get('G_otbory', 0):.2f} т/ч
- Расход в конденсатор: {results.get('G_cond', 0):.2f} т/ч
- Невязка: {results.get('delta_balance', 0):.4f} т/ч
{"="*60}
"""
    return report

st.markdown('<p class="main-header"> Цифровая модель турбины ПТ-80/100-130/13</p>', unsafe_allow_html=True)

with st.sidebar:
    st.markdown("##  Параметры режима")
    st.markdown("---")
    
    mode_type = st.radio(
        " Режим работы",
        [" Конденсационный", " Теплофикационный"],
        key="mode_type"
    )
    
    col1, col2 = st.columns(2)
    with col1:
        Nz = st.number_input("Мощность (МВт)", 40, 100, 80, 5, key="nz_input")
    
    # Логика для разных режимов
    if "Конденсационный" in mode_type:
        Qtf = 0
        st.info(" Весь пар идёт на выработку электроэнергии")
    else:
        with col2:
            Qtf = st.number_input("Тепловая нагрузка (Гкал/ч)", 0, 100, 60, 10, key="qtf_input")
        st.info(" Пар идёт на нагрев сетевой воды")
    
    st.markdown("---")
    calc_btn = st.button(" Рассчитать режим", use_container_width=True, key="calc_btn")
    
    st.markdown("---")
    with st.expander(" Предустановленные режимы"):
        quick_modes = {
            "К1 (50 МВт)": {"Nz": 50, "Qtf": 0},
            "К2 (80 МВт)": {"Nz": 80, "Qtf": 0},
            "К3 (100 МВт)": {"Nz": 100, "Qtf": 0},
            "Т1 (50 МВт, 30 Гкал)": {"Nz": 50, "Qtf": 30},
            "Т2 (50 МВт, 50 Гкал)": {"Nz": 50, "Qtf": 50},
            "Т3 (80 МВт, 60 Гкал)": {"Nz": 80, "Qtf": 60},
            "Т4 (80 МВт, 80 Гкал)": {"Nz": 80, "Qtf": 80},
            "Т5 (100 МВт, 40 Гкал)": {"Nz": 100, "Qtf": 40},
        }
        
        for name, params in quick_modes.items():
            if st.button(name, use_container_width=True, key=f"preset_{name}"):
                st.session_state['preset_mode'] = params
                st.rerun()
    
    st.markdown("---")
    
    if 'results' in st.session_state:
        if st.button(" Скачать отчёт", use_container_width=True, key="report_btn"):
            report = generate_report(st.session_state['results'], st.session_state['mode_data'])
            st.download_button(
                label=" Подтвердить скачивание",
                data=report,
                file_name=f"pt80_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                key="download_btn"
            )

if calc_btn or 'preset_mode' in st.session_state:
    with st.spinner(" Выполняется расчет..."):
        try:
            if 'preset_mode' in st.session_state:
                params = st.session_state['preset_mode']
                mode_data = {
                    'mode_id': 'PRESET',
                    'Nz': params["Nz"],
                    'Gprom': 0,
                    'Qtf': params["Qtf"],
                    'shema_tf': 1
                }
                del st.session_state['preset_mode']
            else:
                if "Конденсационный" in mode_type:
                    Qtf = 0
                
                mode_data = {
                    'mode_id': 'USER',
                    'Nz': Nz,
                    'Gprom': 0,
                    'Qtf': Qtf,
                    'shema_tf': 1
                }
            
            if mode_data['Qtf'] > 0:
                st.info("🔥 Теплофикационный режим")
            else:
                st.info("⚡ Конденсационный режим")
            
            old_stdout = sys.stdout
            sys.stdout = StringIO()
            
            results = calculate_mode(mode_data)
            
            output = sys.stdout.getvalue()
            sys.stdout = old_stdout
            
            st.session_state['results'] = results
            st.session_state['mode_data'] = mode_data
            st.session_state['output'] = output
            
            st.success("✅ Расчет выполнен успешно!")
            
        except Exception as e:
            st.error(f"❌ Ошибка: {str(e)}")
            st.exception(e)

if 'results' in st.session_state:
    results = st.session_state['results']
    mode_data = st.session_state['mode_data']
    

    if mode_data['Qtf'] > 0:
        st.markdown("""
        <div class="mode-indicator heat-mode">
             <b>ТЕПЛОФИКАЦИОННЫЙ РЕЖИМ</b>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="mode-indicator cond-mode">
            ⚡ <b>КОНДЕНСАЦИОННЫЙ РЕЖИМ</b>
        </div>
        """, unsafe_allow_html=True)
    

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
    

    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
        " ЦВД", 
        " ЦСНД", 
        " Конденсатор", 
        " Регенерация",
        " Все параметры",
        " Проверка",
        " hs-диаграмма",
        " Мат. модель"
    ])
    
    #  ЦВД 
    with tab1:
        st.markdown('<div class="cylinder-badge">🏭 Цилиндр высокого давления</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([0.4, 0.6])
        
        with col1:
            st.markdown("###  Параметры ЦВД")
            
            # Безопасное получение давлений из отборов
            P1 = results.get('P1')
            if P1 is None:
                st.warning(" Давление P1 не рассчитано, используется значение по умолчанию")
                P1 = 4.12
                
            P2 = results.get('P2')
            if P2 is None:
                st.warning(" Давление P2 не рассчитано, используется значение по умолчанию")
                P2 = 2.72
                
            P3 = results.get('P3')
            if P3 is None:
                st.warning(" Давление P3 не рассчитано, используется значение по умолчанию")
                P3 = 1.30
            
            cvd_data = {
                'Параметр': [
                    'Давление на входе',
                    'Давление P₁ (ПВД-7)',
                    'Давление P₂ (ПВД-6)',
                    'Давление P₃ (ПВД-5)',
                    'Давление на выходе (Pпром)',
                    'Температура на входе',
                    'Расход пара G₀',
                    'Расход в ПВД-7 (G₁)',
                    'Расход в ПВД-6 (G₂)',
                    'Расход в ПВД-5 (G₃)',
                    'Мощность ЦВД'
                ],
                'Значение': [
                    f"{P0} МПа",
                    f"{P1:.3f} МПа",
                    f"{P2:.3f} МПа",
                    f"{P3:.3f} МПа",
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
            st.markdown("###  Распределение мощности по отсекам")
            
            # Расчет энтальпий
            h0 = h_steam(P0, t0)
            
            #  давления из результатов
            P1 = results.get('P1', 4.12)
            P2 = results.get('P2', 2.72)
            P3 = results.get('P3', 1.30)
            
            # Рассчитываем температуры 
            t1 = 400 + (P1 - 3.5) * 20
            t2 = 320 + (P2 - 2.0) * 20
            t3 = 250 + (P3 - 1.0) * 15
            t_prom = 190 + (results['P_prom'] - 1.0) * 8
            
            h1 = h_steam(P1, t1)
            h2 = h_steam(P2, t2)
            h3 = h_steam(P3, t3)
            h_prom = h_steam(results['P_prom'], t_prom)
            
            # Перевод расходо
            kgs = 1000 / 3600
            G0_kgs = results['G0'] * kgs
            G1_kgs = results['G1'] * kgs
            G2_kgs = results['G2'] * kgs
            G3_kgs = results['G3'] * kgs
            
            # Теплоперепады
            dH1 = h0 - h1
            dH2 = h1 - h2
            dH3 = h2 - h3
            dH4 = h3 - h_prom
            
            # КПД 
            eta_ots = [0.82, 0.84, 0.85, 0.86]
            
            # Мощность 
            N1 = G0_kgs * dH1 * eta_ots[0] / 1000
            N2 = max(0, G0_kgs - G1_kgs) * dH2 * eta_ots[1] / 1000
            N3 = max(0, G0_kgs - G1_kgs - G2_kgs) * dH3 * eta_ots[2] / 1000
            N4 = max(0, G0_kgs - G1_kgs - G2_kgs - G3_kgs) * dH4 * eta_ots[3] / 1000
            
            N1 = max(0, round(N1, 2))
            N2 = max(0, round(N2, 2))
            N3 = max(0, round(N3, 2))
            N4 = max(0, round(N4, 2))
            
            total_power = N1 + N2 + N3 + N4
            st.caption(f"Суммарная мощность по отсекам: {total_power:.2f} МВт")
            
            if total_power > 0:
                if N1 > total_power * 0.6:
                    st.warning(f" Отсек 1 дает {N1/total_power*100:.1f}% мощности (слишком много)")
                if N2 < total_power * 0.15:
                    st.warning(f" Отсек 2 дает только {N2/total_power*100:.1f}% мощности (слишком мало)")
            
            otseki = ['Отсек 1 (до ПВД-7)', 'Отсек 2 (ПВД-7→ПВД-6)', 'Отсек 3 (ПВД-6→ПВД-5)', 'Отсек 4 (ПВД-5→промотбор)']
            moshchnost = [N1, N2, N3, N4]
            
            fig_cvd = go.Figure()
            
            fig_cvd.add_trace(go.Bar(
                x=otseki,
                y=moshchnost,
                marker_color=['#3B82F6', '#60A5FA', '#93C5FD', '#BFDBFE'],
                text=[f"{x:.2f} МВт" for x in moshchnost],
                textposition='outside',
            ))
            
            hover_text = [
                f"Теплоперепад: {dH1:.1f} кДж/кг<br>Расход: {G0_kgs:.1f} кг/с",
                f"Теплоперепад: {dH2:.1f} кДж/кг<br>Расход: {G0_kgs - G1_kgs:.1f} кг/с",
                f"Теплоперепад: {dH3:.1f} кДж/кг<br>Расход: {G0_kgs - G1_kgs - G2_kgs:.1f} кг/с",
                f"Теплоперепад: {dH4:.1f} кДж/кг<br>Расход: {G0_kgs - G1_kgs - G2_kgs - G3_kgs:.1f} кг/с"
            ]
            
            fig_cvd.update_traces(
                hovertemplate='%{x}<br>Мощность: %{y:.2f} МВт<br>%{customdata}<extra></extra>',
                customdata=hover_text
            )
            
            fig_cvd.update_layout(
                title=f"Распределение мощности ЦВД (всего {results['N_cvd']:.2f} МВт)",
                xaxis_title="Отсеки",
                yaxis_title="Мощность (МВт)",
                height=450,
                showlegend=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=40, r=40, t=60, b=40)
            )
            
            st.plotly_chart(fig_cvd, use_container_width=True)
            
            st.markdown("###  Теплоперепады по отсекам")
            dh_data = {
                'Отсек': ['1', '2', '3', '4'],
                'Теплоперепад (кДж/кг)': [f"{dH1:.1f}", f"{dH2:.1f}", f"{dH3:.1f}", f"{dH4:.1f}"],
                'Расход (кг/с)': [
                    f"{G0_kgs:.1f}",
                    f"{G0_kgs - G1_kgs:.1f}",
                    f"{G0_kgs - G1_kgs - G2_kgs:.1f}",
                    f"{G0_kgs - G1_kgs - G2_kgs - G3_kgs:.1f}"
                ]
            }
            st.dataframe(pd.DataFrame(dh_data), use_container_width=True, hide_index=True)
        
        with st.expander(" Диагностика ЦВД (сравнение с эталоном)"):
            st.markdown("### Проверка энтальпий и теплоперепадов")
            
            P1_diag = results.get('P1', 4.12)
            P2_diag = results.get('P2', 2.72)
            P3_diag = results.get('P3', 1.30)
            
            h0_etalon = 3493
            h1_etalon = 3254
            h2_etalon = 3098
            h3_etalon = 2967
            h_prom_etalon = 2840
            
            h0_diag = h_steam(P0, t0)
            
            t1_diag = 400 + (P1_diag - 3.5) * 20
            t2_diag = 320 + (P2_diag - 2.0) * 20
            t3_diag = 250 + (P3_diag - 1.0) * 15
            t_prom_diag = 190 + (results['P_prom'] - 1.0) * 8
            
            h1_diag = h_steam(P1_diag, t1_diag)
            h2_diag = h_steam(P2_diag, t2_diag)
            h3_diag = h_steam(P3_diag, t3_diag)
            h_prom_diag = h_steam(results['P_prom'], t_prom_diag)
            
            diag_data = {
                'Параметр': ['h0', 'h1', 'h2', 'h3', 'h_prom'],
                'Эталон (кДж/кг)': [h0_etalon, h1_etalon, h2_etalon, h3_etalon, h_prom_etalon],
                'Расчет (кДж/кг)': [f"{h0_diag:.0f}", f"{h1_diag:.0f}", f"{h2_diag:.0f}", f"{h3_diag:.0f}", f"{h_prom_diag:.0f}"],
                'Отклонение %': [
                    f"{((h0_diag-h0_etalon)/h0_etalon*100):.1f}",
                    f"{((h1_diag-h1_etalon)/h1_etalon*100):.1f}",
                    f"{((h2_diag-h2_etalon)/h2_etalon*100):.1f}",
                    f"{((h3_diag-h3_etalon)/h3_etalon*100):.1f}",
                    f"{((h_prom_diag-h_prom_etalon)/h_prom_etalon*100):.1f}"
                ]
            }
            
            st.dataframe(pd.DataFrame(diag_data), use_container_width=True, hide_index=True)
            
            st.markdown("### Теплоперепады")
            dH1_diag = h0_diag - h1_diag
            dH2_diag = h1_diag - h2_diag
            dH3_diag = h2_diag - h3_diag
            dH4_diag = h3_diag - h_prom_diag
            
            dh_diag_data = {
                'Отсек': ['1', '2', '3', '4'],
                'Теплоперепад (кДж/кг)': [f"{dH1_diag:.1f}", f"{dH2_diag:.1f}", f"{dH3_diag:.1f}", f"{dH4_diag:.1f}"]
            }
            st.dataframe(pd.DataFrame(dh_diag_data), use_container_width=True, hide_index=True)
            
            st.markdown("### Давления в отборах")
            press_data = {
                'Отбор': ['P1 (ПВД-7)', 'P2 (ПВД-6)', 'P3 (ПВД-5)', 'Pпром'],
                'Давление (МПа)': [
                    f"{P1_diag:.3f}",
                    f"{P2_diag:.3f}",
                    f"{P3_diag:.3f}",
                    f"{results['P_prom']:.3f}"
                ],
                'Эталон (МПа)': ['4.12', '2.72', '1.30', '1.30']
            }
            st.dataframe(pd.DataFrame(press_data), use_container_width=True, hide_index=True)
    
    # ЦСНД 
    with tab2:
        st.markdown('<div class="cylinder-badge">⚙️ Цилиндр среднего и низкого давления</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([0.4, 0.6])
        
        with col1:
            st.markdown("###  Параметры ЦСНД")
            
            G_in_csnd = results['G0'] - results['G1'] - results['G2'] - results['G3']
            
            csnd_data = {
                'Параметр': [
                    'Расход на входе в ЦСНД',
                    'Давление Pвто',
                    'Давление Pнто',
                    'Давление Pк',
                    'Температура насыщения при Pк',
                    'Расход в ПНД-4',
                    'Расход в ПНД-3',
                    'Расход в ПНД-2',
                    'Расход в ПНД-1'
                ],
                'Значение': [
                    f"{G_in_csnd:.1f} т/ч",
                    f"{results['P_vto']:.3f} МПа",
                    f"{results['P_nto']:.3f} МПа",
                    f"{results['P_k']*1000:.1f} кПа",
                    f"{ts(results['P_k']):.1f} °C",
                    f"{results['G4']:.2f} т/ч",
                    f"{results['G5']:.2f} т/ч",
                    f"{results['G6']:.2f} т/ч",
                    f"{results['G7']:.2f} т/ч"
                ]
            }
            st.dataframe(pd.DataFrame(csnd_data), use_container_width=True, hide_index=True)
        
        with col2:
            st.markdown("###  Изменение давления по тракту")
            
            points = ['Вход (Pпром)', 'Pвто', 'Pнто', 'Конденсатор (Pк)']
            
            pressure_values = [
                1.3,  # Pпром - константа
                results['P_vto'],
                results['P_nto'],
                results['P_k']
            ]
            
            fig_csnd = go.Figure()
            
            fig_csnd.add_trace(go.Scatter(
                x=points,
                y=pressure_values,
                mode='lines+markers+text',
                line=dict(color='#3B82F6', width=4),
                marker=dict(size=14, color='#1E3A8A'),
                text=[f"{v:.3f} МПа" for v in pressure_values],
                textposition='top center',
                name='Давление по тракту'
            ))
            
            fig_csnd.update_layout(
                title="Изменение давления по тракту ЦСНД",
                xaxis_title="Точка отбора",
                yaxis_title="Давление (МПа)",
                yaxis_type="log",
                yaxis=dict(
                    tickmode='array',
                    tickvals=[0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0],
                    ticktext=['0.001', '0.002', '0.005', '0.01', '0.02', '0.05', '0.1', '0.2', '0.5', '1.0', '2.0']
                ),
                height=450,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                showlegend=False,
                margin=dict(l=40, r=40, t=60, b=40)
            )
            
            st.plotly_chart(fig_csnd, use_container_width=True)
            
            col_info1, col_info2, col_info3 = st.columns(3)
            with col_info1:
                st.metric("Pвто", f"{results['P_vto']:.3f} МПа")
                st.caption("Верхний теплофикационный отбор")
            with col_info2:
                st.metric("Pнто", f"{results['P_nto']:.3f} МПа")
                st.caption("Нижний теплофикационный отбор")
            with col_info3:
                st.metric("Pк", f"{results['P_k']*1000:.1f} кПа")
                st.caption("Давление в конденсаторе")
            
            st.markdown("###  Сравнение давлений")
            
            fig_bar = go.Figure()
            
            fig_bar.add_trace(go.Bar(
                x=['Pвто', 'Pнто', 'Pк × 100'],
                y=[results['P_vto'], results['P_nto'], results['P_k']*100],
                marker_color=['#3B82F6', '#60A5FA', '#93C5FD'],
                text=[f"{results['P_vto']:.3f} МПа", f"{results['P_nto']:.3f} МПа", f"{results['P_k']*1000:.1f} кПа"],
                textposition='outside',
            ))
            
            fig_bar.update_layout(
                title="Сравнение давлений в отборах ЦСНД",
                xaxis_title="Отбор",
                yaxis_title="Давление (МПа, для Pк - ×100)",
                height=350,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)'
            )
            
            st.plotly_chart(fig_bar, use_container_width=True)
    
    #  Конденсатор 
    with tab3:
        st.markdown('<div class="cylinder-badge">🌊 Конденсатор</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([0.3, 0.7])
        
        with col1:
            st.markdown("###  Параметры")
            
            Pk_norm = 0.0045  # 4.5 кПа
            Pk_current = results['P_k']
            
            st.metric("Давление Pк", 
                      f"{Pk_current*1000:.1f} кПа",
                      delta=f"{((Pk_current*1000 - Pk_norm*1000)):.1f} кПа от нормы")
            
            st.metric("Температура насыщения", f"{ts(results['P_k']):.1f} °C")
            
            G_cond = results.get('G_cond', results['G0'] - 
                                (results['G1'] + results['G2'] + results['G3'] + 
                                 results['G4'] + results['G5'] + results['G6'] + results['G7']))
            st.metric("Расход в конденсатор", f"{G_cond:.1f} т/ч")
            
            dolya = G_cond / results['G0'] * 100
            st.metric("Доля пара в конденсаторе", f"{dolya:.1f}%")
        
        with col2:
            st.markdown("###  Состояние конденсатора")
            
            fig_cond = go.Figure()
            
            fig_cond.add_trace(go.Indicator(
                mode="gauge+number+delta",
                value=results['P_k']*1000,
                delta={'reference': 4.5, 'position': "top"},
                title={'text': "Давление в конденсаторе (кПа)"},
                gauge={
                    'axis': {'range': [None, 12], 'tickwidth': 1, 'tickcolor': "darkblue"},
                    'bar': {'color': "#3B82F6", 'thickness': 0.3},
                    'bgcolor': "white",
                    'borderwidth': 2,
                    'bordercolor': "gray",
                    'steps': [
                        {'range': [0, 3], 'color': '#90EE90'},  # Отлично
                        {'range': [3, 5], 'color': '#FFD700'},   # Норма
                        {'range': [5, 8], 'color': '#FFA500'},   # Высоковато
                        {'range': [8, 12], 'color': '#FFB6C1'}   # Критично
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 5.0
                    }
                }
            ))
            
            fig_cond.update_layout(height=400)
            st.plotly_chart(fig_cond, use_container_width=True)
            
            st.info("💡 **Норма:** 3-5 кПа")
    
     #       Регенерация
    with tab4:
        st.markdown('<div class="cylinder-badge"> Регенеративная система</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([0.4, 0.6])
        
        with col1:
            st.markdown("###  Расходы в подогреватели")
            reg_data = {
                'Подогреватель': ['ПВД-7', 'ПВД-6', 'ПВД-5', 'ПНД-4', 'ПНД-3', 'ПНД-2', 'ПНД-1'],
                'Расход (т/ч)': [
                    f"{results['G1']:.2f}", f"{results['G2']:.2f}", f"{results['G3']:.2f}",
                    f"{results['G4']:.2f}", f"{results['G5']:.2f}", f"{results['G6']:.2f}", f"{results['G7']:.2f}"
                ]
            }
            st.dataframe(pd.DataFrame(reg_data), use_container_width=True, hide_index=True)
        
        with col2:
            st.markdown("###  Распределение")
            fig_pie = go.Figure()
            
            labels = ['ПВД-7', 'ПВД-6', 'ПВД-5', 'ПНД-4', 'ПНД-3', 'ПНД-2', 'ПНД-1']
            values = [results['G1'], results['G2'], results['G3'],
                      results['G4'], results['G5'], results['G6'], results['G7']]
            colors = ['#3B82F6', '#60A5FA', '#93C5FD', '#F59E0B', '#FBBF24', '#FCD34D', '#FEF3C7']
            
            fig_pie.add_trace(go.Pie(
                labels=labels,
                values=values,
                marker_colors=colors,
                textinfo='percent+label',
                hoverinfo='label+percent+value'
            ))
            
            fig_pie.update_layout(
                title=f"Суммарный расход: {sum(values):.2f} т/ч",
                height=450,
                showlegend=False
            )
            
            st.plotly_chart(fig_pie, use_container_width=True)
    
    #  Все параметры 
    with tab5:
        st.markdown('<div class="cylinder-badge"> Все параметры режима</div>', unsafe_allow_html=True)
        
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
        
        csv = pd.DataFrame(all_params).to_csv(index=False).encode('utf-8')
        st.download_button(
            label=" Скачать параметры (CSV)",
            data=csv,
            file_name=f"pt80_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
        )
    
    # Проверка 
    with tab6:
        st.markdown('<div class="cylinder-badge"> Проверка математической модели</div>', unsafe_allow_html=True)
        
        G_otbory = (results['G1'] + results['G2'] + results['G3'] + 
                    results['G4'] + results['G5'] + results['G6'] + results['G7'])
        G_cond = results.get('G_cond', results['G0'] - G_otbory)
        delta = results.get('delta_balance', results['G0'] - (G_otbory + G_cond))
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("G₀ (вход)", f"{results['G0']:.2f} т/ч")
        with col2:
            st.metric("Сумма отборов", f"{G_otbory:.2f} т/ч")
        with col3:
            st.metric("G в конденсатор", f"{G_cond:.2f} т/ч")
        with col4:
            st.metric("Невязка", f"{delta:.4f} т/ч")
        
        if abs(delta) < 1.0:
            st.success(" Материальный баланс сошелся (погрешность < 1 т/ч)")
        elif abs(delta) < 5.0:
            st.warning(f" Материальный баланс в пределах допуска (погрешность {delta:.2f} т/ч)")
        else:
            st.error(f" Материальный баланс не сошелся!")
        
        compare_data = {
            'Режим': ['ТХ1', 'ТХ2', 'ТХ3', 'ТХ4', 'ТХ5'],
            'G₀ ТХ (т/ч)': [452.0, 464.8, 372.0, 478.0, 384.8],
            'G₀ расч (т/ч)': [384.6, 385.0, 384.8, 480.4, 386.2],
            'Откл. %': [-14.9, -17.2, 3.4, 0.5, 0.4]
        }
        st.dataframe(pd.DataFrame(compare_data), use_container_width=True, hide_index=True)
        
        with st.expander(" Отладочная информация"):
            if 'output' in st.session_state:
                st.text(st.session_state['output'])
    
    # hs-диаграмма
    with tab7:
        st.markdown('<div class="cylinder-badge"> Процесс расширения в hs-диаграмме</div>', unsafe_allow_html=True)
        
        st.markdown("""
        <div class="info-box">
        <b> hs-диаграмма</b> (энтальпия-энтропия) показывает процесс расширения пара в турбине.
        </div>
        """, unsafe_allow_html=True)
        
        h0 = h_steam(P0, t0)
        
        P1 = results.get('P1', 4.12)
        P2 = results.get('P2', 2.72)
        P3 = results.get('P3', 1.30)
        
        h1 = h_steam(P1, 420)  
        h2 = h_steam(P2, 342)
        h3 = h_steam(P3, 265)
        h4 = h_steam(results['P_vto'], 198)
        h5 = h_steam(results['P_nto'], 140)
        h6 = h_steam(0.098, 100)
        h7 = h_steam(0.049, 80)
        h_k = h_wet_steam(results['P_k'], 0.9)
        
        h_values = [h0, h1, h2, h3, h4, h5, h6, h7, h_k]
        s_values = [6.7, 6.8, 6.9, 7.0, 7.1, 7.2, 7.3, 7.4, 7.5]
        labels = ['0', '1', '2', '3', '4', '5', '6', '7', 'к']
        
        pressures_list = [
            f"{P0} МПа",
            f"{P1:.2f} МПа",
            f"{P2:.2f} МПа",
            f"{P3:.2f} МПа",
            f"{results['P_vto']:.3f} МПа",
            f"{results['P_nto']:.3f} МПа",
            "0.098 МПа",
            "0.049 МПа",
            f"{results['P_k']*1000:.1f} кПа"
        ]
        
        fig_hs = go.Figure()
        
        fig_hs.add_trace(go.Scatter(
            x=s_values,
            y=h_values,
            mode='lines+markers+text',
            text=labels,
            textposition="top center",
            line=dict(color='red', width=4),
            marker=dict(size=12, color='blue'),
            name='Процесс расширения',
            hovertemplate='Точка %{text}<br>P=%{customdata}<br>h=%{y:.0f} кДж/кг<br>s=%{x:.2f} кДж/(кг·К)<extra></extra>',
            customdata=pressures_list
        ))
        
        s_sat = [6.5, 7.0, 7.5, 8.0]
        h_sat_liq = [1000, 1200, 1400, 1600]
        h_sat_vap = [2800, 2700, 2600, 2500]
        
        fig_hs.add_trace(go.Scatter(
            x=s_sat,
            y=h_sat_liq,
            mode='lines',
            line=dict(color='blue', width=2, dash='dash'),
            name='Нижняя пограничная кривая'
        ))
        
        fig_hs.add_trace(go.Scatter(
            x=s_sat,
            y=h_sat_vap,
            mode='lines',
            line=dict(color='red', width=2, dash='dash'),
            name='Верхняя пограничная кривая'
        ))
        
        fig_hs.update_layout(
            title="Процесс расширения пара в турбине ПТ-80",
            xaxis_title="Энтропия s, кДж/(кг·К)",
            yaxis_title="Энтальпия h, кДж/кг",
            height=600,
            hovermode='closest'
        )
        
        st.plotly_chart(fig_hs, use_container_width=True)
        
        points_data = {
            'Точка': labels,
            'Давление': pressures_list,
            'Энтальпия, кДж/кг': [f"{h:.0f}" for h in h_values],
        }
        st.dataframe(pd.DataFrame(points_data), use_container_width=True, hide_index=True)
        
        st.info(f"⚡ Текущий режим: Nэ = {results['Nz']} МВт, Pпром = {results['P_prom']:.3f} МПа")
    
    # Математическая модель
    with tab8:
        st.markdown("##  Полная система уравнений математической модели")
        
        st.info("""
        **Математическая модель** основана на законах термодинамики, 
        законе Стодолы и уравнениях теплового баланса.
        """)
        
        with st.expander("🔹 Энергетические показатели", expanded=True):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(r"""
                ** Полный расход тепла**
                $$
                Q_0 = \frac{G_0 \cdot (h_0 - h_{пв})}{1000} \cdot \frac{1000}{4.19}
                $$
                ** Удельный расход тепла**
                $$
                q_т = \frac{Q_0 \cdot 1000}{N_э}
                $$
                """)
            with col2:
                st.markdown(r"""
                ** КПД брутто**
                $$
                \eta_{\text{брутто}} = \frac{N_э \cdot 1000}{Q_0 \cdot 1163} \cdot 100\%
                $$
                ** Коэффициенты недовыработки**
                $$
                y_i = \frac{h_i - h_к}{h_0 - h_к}
                $$
                """)
        
        with st.expander("🔹 Термодинамические свойства", expanded=True):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(r"""
                ** Температура насыщения**
                $$
                t_s(P) = 42.6776 \cdot \ln(P) + 93.6543
                $$
                ** Энтальпия кипящей воды**
                $$
                h'(P) = 4.19 \cdot t_s(P)
                $$
                """)
            with col2:
                st.markdown(r"""
                ** Энтальпия сухого насыщенного пара**
                $$
                h''(P) = 2500 + 1.88 \cdot t_s(P)
                $$
                ** Энтальпия перегретого пара**
                $$
                h(P,t) = h''(P) + 2.1 \cdot (t - t_s(P))
                $$
                """)
        
        with st.expander("🔹 Закон Стодолы", expanded=True):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(r"""
                ** Классическая форма**
                $$
                \frac{G_i}{G_{i0}} = \sqrt{\frac{P_i^2 - P_{i+1}^2}{P_{i0}^2 - P_{i+10}^2}}
                $$
                """)
            with col2:
                st.markdown(r"""
                ** Используемая форма**
                $$
                P_{i+1} = \sqrt{P_i^2 - k_i \cdot G_i^2}
                $$
                """)
            
            st.markdown(r"""
            **Коэффициенты для ЦВД**
            | Отсек | kᵢ |
            |-------|-----|
            | рег. ступень → ПВД-7 | 0.0015 |
            | ПВД-7 → ПВД-6 | 0.0021 |
            | ПВД-6 → ПВД-5 | 0.0018 |
            | ПВД-5 → промотбор | 0.0023 |
            
            **Коэффициенты для ЦСНД**
            | Отсек | kᵢ |
            |-------|-----|
            | промотбор → ВТО | 0.0035 |
            | ВТО → НТО | 0.0042 |
            | НТО → конденсатор | 0.0058 |
            """)
        
        with st.expander("🔹 Мощность отсеков", expanded=True):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(r"""
                ** Мощность отсека**
                $$
                N_i = \frac{G_i \cdot (h_i - h_{i+1}) \cdot \eta_{oi}}{1000}
                $$
                """)
            with col2:
                st.markdown(r"""
                ** КПД отсеков**
                - ЦВД: η = 0.82 ÷ 0.86
                - ЦСНД: η = 0.78 ÷ 0.83
                """)

#  ПОДВАЛ 
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6B7280; font-size: 0.8rem;">
    <b> Цифровая модель турбины ПТ-80/100-130/13</b><br>
    Основано на Типовой характеристике ТХ 34-70-010-85,ручными рассчётами<br>
    Разработано в рамках участия в CASE-IN 2026 командой 3-8 2026 <br>
    © 2026
</div>
""", unsafe_allow_html=True)