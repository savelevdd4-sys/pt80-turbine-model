"""
csnd.py - Модуль расчета цилиндра среднего и низкого давления (ЦСНД)
Исправленная версия
"""

import numpy as np
from steam_properties import ts, h_steam, h_wet_steam
from config import P0, t0

# Коэффициенты для ЦСНД (подобраны опытным путем)
k_csnd = [0.00008, 0.00012, 0.00015]  # уменьшенные коэффициенты
eta_oi_csnd = [0.83, 0.81, 0.78]

def calc_pressures_csnd(G_in, G_prom, G_vto, G_nto, G4, G5, G6, G7, P_prom):
    """
    Расчет давлений в отборах ЦСНД
    
    Parameters:
    G_in : float - расход на входе в ЦСНД (G_цвд_вых), т/ч
    G_prom : float - расход в производственный отбор, т/ч
    G_vto, G_nto : float - расходы в теплофикационные отборы, т/ч
    G4, G5, G6, G7 : float - расходы в отборы на ПНД, т/ч
    P_prom : float - давление в промотборе (из ЦВД), МПа
    
    Returns:
    dict - давления в характерных точках ЦСНД
    """
    
    print(f"\nОтладка ЦСНД:")
    print(f"G_in={G_in}, G_prom={G_prom}, G_vto={G_vto}, G_nto={G_nto}")
    print(f"G4={G4}, G5={G5}, G6={G6}, G7={G7}")
    print(f"P_prom={P_prom:.3f} МПа")
    
    # Расход через отсеки с учетом отборов на ПНД
    G_pnd_sum = G4 + G5 + G6 + G7
    print(f"G_pnd_sum = {G_pnd_sum:.1f} т/ч")
    
    # Отсек 5: промотбор - верхний теплофикационный отбор (ВТО)
    G_ots5 = max(10.0, G_in - G_prom - G_pnd_sum)
    print(f"G_ots5 = {G_ots5:.1f} т/ч")
    
    under_root = P_prom**2 - k_csnd[0] * G_ots5**1.5
    print(f"  under_root5 = {under_root:.3f}")
    P_vto = np.sqrt(max(0.1, under_root))
    print(f"P_vto = {P_vto:.3f} МПа")
    
    # Отсек 6: ВТО - нижний теплофикационный отбор (НТО)
    G_ots6 = max(10.0, G_ots5 - G_vto)
    print(f"G_ots6 = {G_ots6:.1f} т/ч")
    
    under_root = P_vto**2 - k_csnd[1] * G_ots6**1.5
    print(f"  under_root6 = {under_root:.3f}")
    P_nto = np.sqrt(max(0.1, under_root))
    print(f"P_nto = {P_nto:.3f} МПа")
    
    # Отсек 7: НТО - конденсатор
    G_ots7 = max(10.0, G_ots6 - G_nto)
    print(f"G_ots7 = {G_ots7:.1f} т/ч")
    
    under_root = P_nto**2 - k_csnd[2] * G_ots7**1.5
    print(f"  under_root7 = {under_root:.3f}")
    P_k = np.sqrt(max(0.001, under_root))
    print(f"P_k = {P_k:.3f} МПа")
    
    return {
        'P_vto': P_vto,
        'P_nto': P_nto,
        'P_k': P_k,
        'G_ots5': G_ots5,
        'G_ots6': G_ots6,
        'G_ots7': G_ots7,
        'G_k': G_ots7
    }

def calc_power_csnd(G_in, G_prom, G_vto, G_nto, G4, G5, G6, G7, pressures, h_prom):
    """
    Расчет внутренней мощности ЦСНД
    """
    # Энтальпия на входе в ЦСНД (из промотбора)
    h_in = h_prom
    print(f"h_in = {h_in:.1f} кДж/кг")
    
    # Энтальпии в отборах
    h_vto = h_steam(pressures['P_vto'], ts(pressures['P_vto']) + 20)
    h_nto = h_steam(pressures['P_nto'], ts(pressures['P_nto']) + 15)
    h_k = h_wet_steam(pressures['P_k'], 0.9)
    
    print(f"h_vto = {h_vto:.1f}, h_nto = {h_nto:.1f}, h_k = {h_k:.1f}")
    
    # Перевод т/ч в кг/с
    kgs = 1000 / 3600
    
    # Сумма отборов на ПНД
    G_pnd_sum = G4 + G5 + G6 + G7
    
    # Расходы через отсеки
    G5_ots = max(0, G_in - G_prom - G_pnd_sum)
    G6_ots = max(0, G5_ots - G_vto)
    G7_ots = max(0, G6_ots - G_nto)
    
    print(f"G5_ots = {G5_ots:.1f}, G6_ots = {G6_ots:.1f}, G7_ots = {G7_ots:.1f}")
    
    # Теплоперепады
    dH5 = h_in - h_vto
    dH6 = h_vto - h_nto
    dH7 = h_nto - h_k
    
    print(f"dH5 = {dH5:.1f}, dH6 = {dH6:.1f}, dH7 = {dH7:.1f}")
    
    # Мощность отсеков
    N5 = G5_ots * kgs * dH5 * eta_oi_csnd[0] / 1000
    N6 = G6_ots * kgs * dH6 * eta_oi_csnd[1] / 1000
    N7 = G7_ots * kgs * dH7 * eta_oi_csnd[2] / 1000
    
    print(f"N5 = {N5:.2f}, N6 = {N6:.2f}, N7 = {N7:.2f}")
    
    return N5 + N6 + N7

if __name__ == "__main__":
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ МОДУЛЯ ЦСНД")
    print("=" * 60)
    
    # Тестовые режимы
    test_modes = [
        # G_in, G_prom, G_vto, G_nto, G4, G5, G6, G7, P_prom
        (250, 100, 30, 40, 5, 4, 3, 2, 1.3),  # номинальный
        (220, 80, 20, 30, 4, 3, 2, 1, 1.2),   # пониженный
        (280, 120, 40, 50, 6, 5, 4, 3, 1.4)    # повышенный
    ]
    
    for i, (G_in, G_prom, G_vto, G_nto, G4, G5, G6, G7, P_prom) in enumerate(test_modes):
        print(f"\n--- ТЕСТ {i+1} ---")
        
        pressures = calc_pressures_csnd(G_in, G_prom, G_vto, G_nto, G4, G5, G6, G7, P_prom)
        
        # Для теста используем примерную энтальпию промотбора
        h_prom_test = 3000  # кДж/кг
        
        N_csnd = calc_power_csnd(G_in, G_prom, G_vto, G_nto, G4, G5, G6, G7, 
                                  pressures, h_prom_test)
        
        print(f"\nРЕЗУЛЬТАТЫ ТЕСТА {i+1}:")
        print(f"  P_vto  = {pressures['P_vto']:.3f} МПа")
        print(f"  P_nto  = {pressures['P_nto']:.3f} МПа")
        print(f"  P_k    = {pressures['P_k']:.3f} МПа")
        print(f"  G_k    = {pressures['G_k']:.1f} т/ч")
        print(f"  N_csnd = {N_csnd:.2f} МВт")
        print("-" * 40)