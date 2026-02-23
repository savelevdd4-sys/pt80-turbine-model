"""
turbine_scheme.py - Точная копия вашей схемы
Запуск: streamlit run turbine_scheme.py
"""

import streamlit as st
import plotly.graph_objects as go

st.set_page_config(layout="wide", page_title="Схема ПТ-80")

st.title("🔥 Принципиальная тепловая схема ПТ-80/100-130/13")

# Создаем схему
fig = go.Figure()

# ========== ГРАНИЦЫ (как на вашем рисунке) ==========
# Верхняя граница 100
fig.add_annotation(x=0, y=100, text="100", showarrow=False, font=dict(size=10))
fig.add_annotation(x=50, y=100, text="50", showarrow=False, font=dict(size=10))
fig.add_annotation(x=100, y=100, text="0", showarrow=False, font=dict(size=10))

# Нижняя граница 0
fig.add_annotation(x=0, y=0, text="0", showarrow=False, font=dict(size=10))
fig.add_annotation(x=50, y=0, text="50", showarrow=False, font=dict(size=10))
fig.add_annotation(x=100, y=0, text="100", showarrow=False, font=dict(size=10))

# ========== 1. ПАРОГЕНЕРАТОР (ПГ) ==========
fig.add_shape(type="rect", x0=20, y0=85, x1=40, y1=95, line=dict(color="red", width=3),
              fillcolor="#FFE4E1", opacity=0.8)
fig.add_annotation(x=30, y=90, text="ПГ", showarrow=False, font=dict(size=20, color="red"))
fig.add_annotation(x=30, y=83, text="перегретый пар", showarrow=False, font=dict(size=10))

# ========== 2. РЕГУЛИРУЮЩИЙ КЛАПАН (РК) ==========
fig.add_shape(type="circle", x0=45, y0=87, x1=48, y1=90, line=dict(color="black", width=2),
              fillcolor="white")
fig.add_annotation(x=46.5, y=88.5, text="РК", showarrow=False, font=dict(size=12))

# ========== 3. ЦВД ==========
fig.add_shape(type="rect", x0=50, y0=75, x1=70, y1=85, line=dict(color="blue", width=3),
              fillcolor="#E6F3FF", opacity=0.8)
fig.add_annotation(x=60, y=80, text="ЦВД", showarrow=False, font=dict(size=18, color="blue"))

# Отборы ЦВД (1-7)
for i in range(1, 8):
    x_pos = 52 + (i-1)*2.5
    fig.add_shape(type="circle", x0=x_pos, y0=73, x1=x_pos+1, y1=74, 
                  line=dict(color="green", width=1), fillcolor="lightgreen")
    fig.add_annotation(x=x_pos+0.5, y=73.5, text=str(i), showarrow=False, font=dict(size=8))

# ========== 4. ЦСНД ==========
fig.add_shape(type="rect", x0=50, y0=55, x1=70, y1=65, line=dict(color="green", width=3),
              fillcolor="#E8FFE8", opacity=0.8)
fig.add_annotation(x=60, y=60, text="ЦСНД", showarrow=False, font=dict(size=18, color="green"))

# Отборы ЦСНД (8-15)
for i in range(8, 16):
    x_pos = 52 + (i-8)*2.2
    fig.add_shape(type="circle", x0=x_pos, y0=53, x1=x_pos+1, y1=54, 
                  line=dict(color="orange", width=1), fillcolor="#FFF3E0")
    fig.add_annotation(x=x_pos+0.5, y=53.5, text=str(i), showarrow=False, font=dict(size=7))

# ========== 5. ЭЛЕКТРОГЕНЕРАТОР (ЭГ) ==========
fig.add_shape(type="rect", x0=75, y0=65, x1=85, y1=75, line=dict(color="purple", width=3),
              fillcolor="#F3E8FF", opacity=0.8)
fig.add_annotation(x=80, y=70, text="ЭГ", showarrow=False, font=dict(size=18, color="purple"))

# Выхлоп
fig.add_annotation(x=90, y=70, text="выхлоп", showarrow=False, font=dict(size=10))
fig.add_shape(type="line", x0=85, y0=70, x1=90, y1=70, line=dict(color="gray", width=2))

# ========== 6. ПВД (8 штук слева) ==========
for i in range(8):
    y_pos = 65 - i*6
    fig.add_shape(type="rect", x0=5, y0=y_pos-2, x1=15, y1=y_pos+2,
                  line=dict(color="#0066CC", width=2), fillcolor="#CCE5FF", opacity=0.8)
    fig.add_annotation(x=10, y=y_pos, text=f"ПВД {7-i}", showarrow=False, font=dict(size=10, color="#003366"))

# ========== 7. КОНДЕНСАТОР ==========
fig.add_shape(type="rect", x0=75, y0=35, x1=95, y1=45, line=dict(color="navy", width=3),
              fillcolor="#CCE5FF", opacity=0.8)
fig.add_annotation(x=85, y=40, text="Конденсатор", showarrow=False, font=dict(size=12))

# ========== 8. ПНД (4 штуки) ==========
pnd_y = [25, 18, 11, 4]
for i, y_pos in enumerate(pnd_y):
    fig.add_shape(type="rect", x0=20, y0=y_pos-2, x1=30, y1=y_pos+2,
                  line=dict(color="#009999", width=2), fillcolor="#CCFFFF", opacity=0.8)
    fig.add_annotation(x=25, y=y_pos, text=f"ПНД {4-i}", showarrow=False, font=dict(size=9))

# ========== 9. ПСГ ==========
fig.add_shape(type="rect", x0=40, y0=20, x1=50, y1=25, line=dict(color="#FF9933", width=2),
              fillcolor="#FFE5CC", opacity=0.8)
fig.add_annotation(x=45, y=22.5, text="ПСГ 1", showarrow=False, font=dict(size=10))

# ========== 10. ПВК ==========
fig.add_shape(type="rect", x0=40, y0=12, x1=50, y1=17, line=dict(color="#FF6666", width=2),
              fillcolor="#FFCCCC", opacity=0.8)
fig.add_annotation(x=45, y=14.5, text="ПВК", showarrow=False, font=dict(size=10))

# ========== 11. ДН (деаэраторные колонки) ==========
for i in range(7):
    x_pos = 55 + i*4
    fig.add_shape(type="rect", x0=x_pos-1, y0=25, x1=x_pos+1, y1=30,
                  line=dict(color="brown", width=2), fillcolor="#F4A460", opacity=0.8)
    fig.add_annotation(x=x_pos, y=27.5, text="ДН", showarrow=False, font=dict(size=8))

# ========== 12. Линия рециркуляции ==========
fig.add_shape(type="line", x0=45, y0=25, x1=45, y1=35, line=dict(color="green", width=2, dash="dash"))
fig.add_annotation(x=47, y=30, text="линия рециркуляции", showarrow=False, font=dict(size=8))

# ========== 13. ТРУБОПРОВОДЫ ==========
# Основные связи
connections = [
    # ПГ -> РК -> ЦВД
    ((40, 90), (45, 88.5)),
    ((48, 88.5), (50, 82)),
    
    # ЦВД -> ЦСНД
    ((60, 75), (60, 65)),
    
    # ЦСНД -> ЭГ
    ((70, 60), (75, 70)),
    
    # ЦСНД -> Конденсатор
    ((65, 55), (75, 42)),
    
    # Отборы к ПВД
    ((55, 74), (15, 63)),
    ((60, 74), (15, 57)),
    ((65, 74), (15, 51)),
    
    # Отборы к ПНД
    ((55, 54), (25, 24)),
    ((60, 54), (25, 17)),
    ((65, 54), (25, 10)),
    
    # Питательная вода обратно
    ((15, 55), (25, 85)),
]

for (x1, y1), (x2, y2) in connections:
    fig.add_shape(type="line", x0=x1, y0=y1, x1=x2, y1=y2, line=dict(color="gray", width=2))

# Настройка графика
fig.update_layout(
    xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, 100]),
    yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, 100]),
    plot_bgcolor='white',
    width=1400,
    height=900,
    showlegend=False,
    title=dict(text="Принципиальная тепловая схема ПТ-80/100-130/13", font=dict(size=24))
)

st.plotly_chart(fig, use_container_width=True)

# Легенда
with st.expander("📖 Легенда"):
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("🔴 **ПГ** - Парогенератор")
        st.markdown("⚫ **РК** - Регулирующий клапан")
        st.markdown("🔵 **ЦВД** - Цилиндр высокого давления")
    with col2:
        st.markdown("🟢 **ЦСНД** - Цилиндр среднего давления")
        st.markdown("🟣 **ЭГ** - Электрогенератор")
        st.markdown("🟦 **ПВД 0-7** - Подогреватели высокого давления")
    with col3:
        st.markdown("🟩 **ПНД 1-4** - Подогреватели низкого давления")
        st.markdown("🟨 **ПСГ** - Сетевой подогреватель")
        st.markdown("🟫 **ДН** - Деаэраторные колонки")