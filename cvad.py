
"""
cvad.py - Модуль расчета цилиндра высокого давления (ЦВД)
Исправленная версия
"""

import numpy as np
from steam_properties import ts, h_steam
from config import P0, t0

# Временно определим коэффициенты здесь для отладки
k_cvd = [0.00015, 0.00018, 0.00022, 0.00025]  # уменьшенные коэффициенты
eta_oi_cvd = [0.82, 0.84, 0.85, 0.86]

def calc_pressures_cvd(G0, G1, G2, G3):
    """
    Расчет давлений в отборах ЦВД по закону Стодолы
    """
    print(f"\nОтладка: G0={G0}, G1={G1}, G2={G2}, G3={G3}")
    
    # Давление за регулирующей ступенью
    # По рис.2 ТХ: при G0=300 т/ч, P_reg ≈ 7.8 МПа
    P_reg = P0 * (0.6 + 0.3 * (G0 - 200) / 300)
    P_reg = max(6.0, min(9.0, P_reg))
    print(f"P_reg = {P_reg:.3f} МПа")
    
    # Отсек 1: рег.ступень - 1 отбор
    G_ots1 = G0
    print(f"G_ots1 = {G_ots1:.1f} т/ч")
    under_root = P_reg**2 - k_cvd[0] * G_ots1**1.5  # уменьшили степень
    print(f"  under_root1 = {under_root:.3f}")
    P1 = np.sqrt(max(0.1, under_root))
    print(f"P1 = {P1:.3f} МПа")
    
    # Отсек 2: 1 отбор - 2 отбор
    G_ots2 = max(1.0, G0 - G1)
    print(f"G_ots2 = {G_ots2:.1f} т/ч")
    under_root = P1**2 - k_cvd[1] * G_ots2**1.5
    print(f"  under_root2 = {under_root:.3f}")
    P2 = np.sqrt(max(0.1, under_root))
    print(f"P2 = {P2:.3f} МПа")
    
    # Отсек 3: 2 отбор - 3 отбор
    G_ots3 = max(1.0, G0 - G1 - G2)
    print(f"G_ots3 = {G_ots3:.1f} т/ч")
    under_root = P2**2 - k_cvd[2] * G_ots3**1.5
    print(f"  under_root3 = {under_root:.3f}")
    P3 = np.sqrt(max(0.1, under_root))
    print(f"P3 = {P3:.3f} МПа")
    
    # Отсек 4: 3 отбор - промотбор
    G_ots4 = max(1.0, G0 - G1 - G2 - G3)
    print(f"G_ots4 = {G_ots4:.1f} т/ч")
    under_root = P3**2 - k_cvd[3] * G_ots4**1.5
    print(f"  under_root4 = {under_root:.3f}")
    P_prom = np.sqrt(max(0.1, under_root))
    print(f"P_prom = {P_prom:.3f} МПа")
    
    return {
        'P_reg': P_reg,
        'P1': P1,
        'P2': P2,
        'P3': P3,
        'P_prom': P_prom,
        'G_cvd_out': G_ots4
    }

def calc_power_cvd(G0, G1, G2, G3, pressures):
    """
    Расчет внутренней мощности ЦВД
    """
    # Энтальпия свежего пара
    h0 = h_steam(P0, t0)
    print(f"h0 = {h0:.1f} кДж/кг")
    
    # Энтальпии в отборах
    h1 = h_steam(pressures['P1'], ts(pressures['P1']) + 40)
    h2 = h_steam(pressures['P2'], ts(pressures['P2']) + 35)
    h3 = h_steam(pressures['P3'], ts(pressures['P3']) + 30)
    h_prom = h_steam(pressures['P_prom'], ts(pressures['P_prom']) + 25)
    
    print(f"h1 = {h1:.1f}, h2 = {h2:.1f}, h3 = {h3:.1f}, h_prom = {h_prom:.1f}")
    
    # Перевод т/ч в кг/с
    kgs = 1000 / 3600
    
    # Теплоперепады
    dH1 = h0 - h1
    dH2 = h1 - h2
    dH3 = h2 - h3
    dH4 = h3 - h_prom
    
    print(f"dH1 = {dH1:.1f}, dH2 = {dH2:.1f}, dH3 = {dH3:.1f}, dH4 = {dH4:.1f}")
    
    # Мощность отсеков
    N1 = G0 * kgs * dH1 * eta_oi_cvd[0] / 1000
    N2 = max(0, (G0 - G1)) * kgs * dH2 * eta_oi_cvd[1] / 1000
    N3 = max(0, (G0 - G1 - G2)) * kgs * dH3 * eta_oi_cvd[2] / 1000
    N4 = max(0, (G0 - G1 - G2 - G3)) * kgs * dH4 * eta_oi_cvd[3] / 1000
    
    print(f"N1 = {N1:.2f}, N2 = {N2:.2f}, N3 = {N3:.2f}, N4 = {N4:.2f}")
    
    return N1 + N2 + N3 + N4

if __name__ == "__main__":
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ МОДУЛЯ ЦВД")
    print("=" * 60)
    
    # Тестовые режимы
    test_modes = [
        (300, 15, 12, 10),   # номинальный
        (280, 10, 8, 6),      # пониженный
        (320, 20, 16, 12)     # повышенный
    ]
    
    for i, (G0, G1, G2, G3) in enumerate(test_modes):
        print(f"\n--- Тест {i+1} ---")
        pressures = calc_pressures_cvd(G0, G1, G2, G3)
        N_cvd = calc_power_cvd(G0, G1, G2, G3, pressures)
        
        print(f"\nРЕЗУЛЬТАТЫ ТЕСТА {i+1}:")
        print(f"  P_reg  = {pressures['P_reg']:.3f} МПа")
        print(f"  P1     = {pressures['P1']:.3f} МПа")
        print(f"  P2     = {pressures['P2']:.3f} МПа")
        print(f"  P3     = {pressures['P3']:.3f} МПа")
        print(f"  P_prom = {pressures['P_prom']:.3f} МПа")
        print(f"  G_цвд_вых = {pressures['G_cvd_out']:.1f} т/ч")
        print(f"  N_цвд  = {N_cvd:.2f} МВт")
        print("-" * 40)