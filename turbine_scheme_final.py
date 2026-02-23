"""
turbine_scheme_final.py - Отображение схемы из DXF файла
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd

def show_turbine_scheme(results=None):
    """
    Загружает и отображает схему из DXF координат
    
    Args:
        results: результаты расчета (опционально)
    
    Returns:
        plotly.graph_objects.Figure или None
    """
    
    try:
        # Пытаемся загрузить координаты из CSV
        df = pd.read_csv("dxf_coordinates.csv")
        
        # Создаем фигуру
        fig = go.Figure()
        
        # Рисуем линии
        if 'type' in df.columns and 'x1' in df.columns:
            lines_df = df[df['type'] == 'line']
            for _, line in lines_df.iterrows():
                fig.add_shape(
                    type="line",
                    x0=line['x1'], y0=line['y1'],
                    x1=line['x2'], y1=line['y2'],
                    line=dict(color="gray", width=1.5)
                )
        
        # Рисуем окружности (оборудование)
        if 'type' in df.columns and 'radius' in df.columns:
            circles_df = df[df['type'] == 'circle']
            for _, circle in circles_df.iterrows():
                fig.add_shape(
                    type="circle",
                    x0=circle['x'] - circle['radius'],
                    y0=circle['y'] - circle['radius'],
                    x1=circle['x'] + circle['radius'],
                    y1=circle['y'] + circle['radius'],
                    line=dict(color="blue", width=2),
                    fillcolor="lightblue",
                    opacity=0.3
                )
        
        # Добавляем текст (подписи)
        if 'type' in df.columns and 'text' in df.columns:
            text_df = df[df['type'] == 'text']
            for _, text in text_df.iterrows():
                fig.add_annotation(
                    x=text['x'],
                    y=text['y'],
                    text=text['text'],
                    showarrow=False,
                    font=dict(size=10)
                )
        
        # Добавляем точки датчиков
        if 'type' in df.columns:
            points_df = df[df['type'] == 'point']
            if not points_df.empty:
                fig.add_trace(go.Scatter(
                    x=points_df['x'],
                    y=points_df['y'],
                    mode='markers',
                    marker=dict(size=4, color='red'),
                    name='Датчики',
                    hoverinfo='text',
                    text=points_df.get('text', ['']*len(points_df))
                ))
        
        # Если есть результаты расчета, добавляем параметры
        if results:
            # Добавляем основные параметры на схему
            fig.add_annotation(
                x=50, y=95,
                text=f"G₀={results['G0']:.1f} т/ч",
                showarrow=False,
                font=dict(size=12, color="red", weight="bold")
            )
            
            fig.add_annotation(
                x=50, y=90,
                text=f"Pк={results['P_k']*1000:.1f} кПа",
                showarrow=False,
                font=dict(size=12, color="blue", weight="bold")
            )
        
        # Определяем границы графика
        all_x = []
        all_y = []
        
        if 'x1' in df.columns:
            all_x.extend(df['x1'].dropna())
            all_x.extend(df['x2'].dropna())
        if 'x' in df.columns:
            all_x.extend(df['x'].dropna())
        if 'y1' in df.columns:
            all_y.extend(df['y1'].dropna())
            all_y.extend(df['y2'].dropna())
        if 'y' in df.columns:
            all_y.extend(df['y'].dropna())
        
        if all_x and all_y:
            x_min, x_max = min(all_x), max(all_x)
            y_min, y_max = min(all_y), max(all_y)
            
            # Добавляем отступы
            x_pad = (x_max - x_min) * 0.05
            y_pad = (y_max - y_min) * 0.05
            
            fig.update_layout(
                xaxis=dict(range=[x_min - x_pad, x_max + x_pad]),
                yaxis=dict(range=[y_min - y_pad, y_max + y_pad])
            )
        
        # Настройка внешнего вида
        fig.update_layout(
            title="Точная схема из DXF файла",
            xaxis=dict(showgrid=True, gridcolor='lightgray'),
            yaxis=dict(showgrid=True, gridcolor='lightgray'),
            plot_bgcolor='white',
            width=1400,
            height=800,
            showlegend=True
        )
        
        return fig
        
    except FileNotFoundError:
        st.warning("⚠️ Файл dxf_coordinates.csv не найден")
        return None
    except Exception as e:
        st.error(f"❌ Ошибка при загрузке схемы: {e}")
        return None