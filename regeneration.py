"""
regeneration.py - Модуль расчета регенеративной системы
турбины ПТ-80/100-130/13
Включает ПНД, деаэратор и ПВД
Полностью исправленная версия
"""

import numpy as np
import math
from config import dt_ned_PND, dt_ned_PVD, Pd, ts_d, t_vozvrat, beta_vozvrat, cw

# ========== СВОЙСТВА ВОДЫ И ПАРА ==========

def ts(P):
    """
    Температура насыщения от давления
    P - давление в МПа
    возвращает температуру в °C
    
    Исправленная версия для всех диапазонов
    """
    # Табличные значения для ключевых точек
    if P <= 0.003:
        return 24.1
    elif P <= 0.005:
        # 0.003-0.005 МПа
        return 24.1 + (32.9 - 24.1) * (P - 0.003) / 0.002
    elif P <= 0.01:
        # 0.005-0.01 МПа
        return 32.9 + (45.8 - 32.9) * (P - 0.005) / 0.005
    elif P <= 0.02:
        # 0.01-0.02 МПа
        return 45.8 + (60.1 - 45.8) * (P - 0.01) / 0.01
    elif P <= 0.03:
        # 0.02-0.03 МПа
        return 60.1 + (69.1 - 60.1) * (P - 0.02) / 0.01
    elif P <= 0.04:
        # 0.03-0.04 МПа
        return 69.1 + (75.9 - 69.1) * (P - 0.03) / 0.01
    elif P <= 0.05:
        # 0.04-0.05 МПа
        return 75.9 + (81.3 - 75.9) * (P - 0.04) / 0.01
    elif P <= 0.06:
        # 0.05-0.06 МПа
        return 81.3 + (85.9 - 81.3) * (P - 0.05) / 0.01
    elif P <= 0.07:
        # 0.06-0.07 МПа
        return 85.9 + (89.9 - 85.9) * (P - 0.06) / 0.01
    elif P <= 0.08:
        # 0.07-0.08 МПа
        return 89.9 + (93.5 - 89.9) * (P - 0.07) / 0.01
    elif P <= 0.09:
        # 0.08-0.09 МПа
        return 93.5 + (96.7 - 93.5) * (P - 0.08) / 0.01
    elif P <= 0.10:
        # 0.09-0.10 МПа
        return 96.7 + (99.6 - 96.7) * (P - 0.09) / 0.01
    elif P <= 0.15:
        # 0.10-0.15 МПа
        return 99.6 + (111.4 - 99.6) * (P - 0.10) / 0.05
    elif P <= 0.20:
        # 0.15-0.20 МПа
        return 111.4 + (120.2 - 111.4) * (P - 0.15) / 0.05
    elif P <= 0.30:
        # 0.20-0.30 МПа
        return 120.2 + (133.5 - 120.2) * (P - 0.20) / 0.10
    elif P <= 0.40:
        # 0.30-0.40 МПа
        return 133.5 + (143.6 - 133.5) * (P - 0.30) / 0.10
    elif P <= 0.50:
        # 0.40-0.50 МПа
        return 143.6 + (151.8 - 143.6) * (P - 0.40) / 0.10
    elif P <= 0.60:
        # 0.50-0.60 МПа
        return 151.8 + (158.8 - 151.8) * (P - 0.50) / 0.10
    elif P <= 0.70:
        # 0.60-0.70 МПа
        return 158.8 + (165.0 - 158.8) * (P - 0.60) / 0.10
    elif P <= 0.80:
        # 0.70-0.80 МПа
        return 165.0 + (170.4 - 165.0) * (P - 0.70) / 0.10
    elif P <= 0.90:
        # 0.80-0.90 МПа
        return 170.4 + (175.4 - 170.4) * (P - 0.80) / 0.10
    elif P <= 1.00:
        # 0.90-1.00 МПа
        return 175.4 + (179.9 - 175.4) * (P - 0.90) / 0.10
    else:
        # Для высоких давлений (от 1.0 МПа и выше)
        # Формула из ТХ
        return 42.6776 * math.log(P) + 93.6543

def h_water(P):
    """Энтальпия кипящей воды, кДж/кг"""
    return 4.19 * ts(P)

def h_steam_sat(P):
    """Энтальпия сухого насыщенного пара, кДж/кг"""
    return 2500 + 1.88 * ts(P)

def h_steam(P, t):
    """Энтальпия перегретого пара, кДж/кг"""
    tsat = ts(P)
    if t <= tsat:
        return h_steam_sat(P)
    else:
        return h_steam_sat(P) + 2.1 * (t - tsat)

def h_wet_steam(P, x):
    """Энтальпия влажного пара, кДж/кг"""
    return h_water(P) + x * (h_steam_sat(P) - h_water(P))

def h_water_temp(t):
    """Энтальпия воды по температуре, кДж/кг"""
    return 4.19 * t

# ========== РАСЧЕТ ПНД ==========

def calc_pnd(pressures, G_ok, t_k):
    """
    Расчет подогревателей низкого давления (ПНД-1..4)
    """
    print("\n--- Расчет ПНД ---")
    print(f"G_ok = {G_ok:.1f} т/ч, t_k = {t_k:.1f}°C")
    
    # Давления в отборах (от более высокого к низкому)
    P4 = pressures.get('P4', 0.15)  # ПНД-4 (самое высокое давление)
    P5 = pressures.get('P5', 0.10)  # ПНД-3
    P6 = pressures.get('P6', 0.06)  # ПНД-2
    P7 = pressures.get('P7', 0.03)  # ПНД-1 (самое низкое давление)
    
    ts4 = ts(P4)
    ts5 = ts(P5)
    ts6 = ts(P6)
    ts7 = ts(P7)
    
    print(f"P4 (ПНД-4) = {P4:.4f} МПа, ts4 = {ts4:.1f}°C")
    print(f"P5 (ПНД-3) = {P5:.4f} МПа, ts5 = {ts5:.1f}°C")
    print(f"P6 (ПНД-2) = {P6:.4f} МПа, ts6 = {ts6:.1f}°C")
    print(f"P7 (ПНД-1) = {P7:.4f} МПа, ts7 = {ts7:.1f}°C")
    
    # Перевод расхода в кг/с
    G_ok_kg_s = G_ok * 1000 / 3600
    
    # Расчет ПНД-1 (первый по ходу конденсата)
    t_out1 = ts7 - dt_ned_PND  # температура после подогрева
    t_in1 = t_k                # температура на входе
    if t_out1 > t_in1:
        Q1 = G_ok_kg_s * cw * (t_out1 - t_in1)  # кВт
        G7 = Q1 / (h_steam_sat(P7) - h_water_temp(t_out1)) * 3600 / 1000  # т/ч
    else:
        Q1 = 0
        G7 = 0
        t_out1 = t_in1
    
    # Расчет ПНД-2
    t_out2 = ts6 - dt_ned_PND
    t_in2 = t_out1
    if t_out2 > t_in2:
        Q2 = G_ok_kg_s * cw * (t_out2 - t_in2)
        G6 = Q2 / (h_steam_sat(P6) - h_water_temp(t_out2)) * 3600 / 1000
    else:
        Q2 = 0
        G6 = 0
        t_out2 = t_in2
    
    # Расчет ПНД-3
    t_out3 = ts5 - dt_ned_PND
    t_in3 = t_out2
    if t_out3 > t_in3:
        Q3 = G_ok_kg_s * cw * (t_out3 - t_in3)
        G5 = Q3 / (h_steam_sat(P5) - h_water_temp(t_out3)) * 3600 / 1000
    else:
        Q3 = 0
        G5 = 0
        t_out3 = t_in3
    
    # Расчет ПНД-4
    t_out4 = ts4 - dt_ned_PND
    t_in4 = t_out3
    if t_out4 > t_in4:
        Q4 = G_ok_kg_s * cw * (t_out4 - t_in4)
        G4 = Q4 / (h_steam_sat(P4) - h_water_temp(t_out4)) * 3600 / 1000
    else:
        Q4 = 0
        G4 = 0
        t_out4 = t_in4
    
    # Температура основного конденсата перед деаэратором
    t_ok = t_out4
    
    print(f"\nРезультаты расчета ПНД:")
    print(f"  ПНД-1: {t_in1:.1f}°C → {t_out1:.1f}°C, G7={G7:.2f} т/ч")
    print(f"  ПНД-2: {t_in2:.1f}°C → {t_out2:.1f}°C, G6={G6:.2f} т/ч")
    print(f"  ПНД-3: {t_in3:.1f}°C → {t_out3:.1f}°C, G5={G5:.2f} т/ч")
    print(f"  ПНД-4: {t_in4:.1f}°C → {t_out4:.1f}°C, G4={G4:.2f} т/ч")
    print(f"  t_ok = {t_ok:.1f}°C")
    
    return {
        'G4': G4, 'G5': G5, 'G6': G6, 'G7': G7,
        't_out1': t_out1, 't_out2': t_out2, 't_out3': t_out3, 't_out4': t_out4,
        't_ok': t_ok,
        'Q_pnd': (Q1 + Q2 + Q3 + Q4) / 1000  # МВт
    }

# ========== РАСЧЕТ ДЕАЭРАТОРА ==========

def calc_deaerator(G_ok, t_ok, G_drain_pvd5, t_drain_pvd5, G_return, t_return):
    """
    Расчет деаэратора
    
    Parameters:
    G_ok : float - расход основного конденсата из ПНД-4, т/ч
    t_ok : float - температура основного конденсата, °C
    G_drain_pvd5 : float - слив из ПВД-5 (конденсат греющего пара), т/ч
    t_drain_pvd5 : float - температура дренажа ПВД-5, °C
    G_return : float - возврат конденсата от потребителей, т/ч
    t_return : float - температура возвращаемого конденсата, °C
    
    Returns:
    dict - параметры деаэратора
    """
    print("\n--- Расчет деаэратора ---")
    print(f"G_ok = {G_ok:.1f} т/ч, t_ok = {t_ok:.1f}°C")
    print(f"G_drain_pvd5 = {G_drain_pvd5:.1f} т/ч, t_drain = {t_drain_pvd5:.1f}°C")
    print(f"G_return = {G_return:.1f} т/ч, t_return = {t_return:.1f}°C")
    
    # Давление в деаэраторе (постоянное)
    P_d = Pd  # 0.6 МПа
    ts_d = ts(P_d)  # температура насыщения
    
    # Энтальпии потоков
    h_ok = h_water_temp(t_ok)
    h_drain = h_water_temp(t_drain_pvd5)
    h_return = h_water_temp(t_return)
    h_pv = h_water_temp(ts_d)  # энтальпия питательной воды на выходе
    h_steam_d = h_steam_sat(P_d)  # энтальпия греющего пара
    
    # Перевод в кг/с
    G_ok_kg_s = G_ok * 1000 / 3600
    G_drain_kg_s = G_drain_pvd5 * 1000 / 3600
    G_return_kg_s = G_return * 1000 / 3600
    
    # Материальный баланс (сначала без греющего пара)
    G_pv_kg_s = G_ok_kg_s + G_drain_kg_s + G_return_kg_s
    
    # Тепловой баланс для определения расхода греющего пара
    Q_in = (G_ok_kg_s * h_ok + G_drain_kg_s * h_drain + G_return_kg_s * h_return)
    Q_out_needed = G_pv_kg_s * h_pv
    
    if Q_in >= Q_out_needed:
        # Греющий пар не нужен (перегрев)
        G_steam_d_kg_s = 0
        # Корректируем расход питательной воды
        G_pv_kg_s = Q_in / h_pv
    else:
        # Нужен греющий пар
        G_steam_d_kg_s = (Q_out_needed - Q_in) / (h_steam_d - h_pv)
        G_pv_kg_s = G_ok_kg_s + G_drain_kg_s + G_return_kg_s + G_steam_d_kg_s
    
    # Перевод обратно в т/ч
    G_pv = G_pv_kg_s * 3600 / 1000
    G_steam_d = G_steam_d_kg_s * 3600 / 1000
    
    print(f"\nРезультаты расчета деаэратора:")
    print(f"  ts_d = {ts_d:.1f}°C")
    print(f"  G_steam_d = {G_steam_d:.2f} т/ч (пар на деаэратор)")
    print(f"  G_pv = {G_pv:.2f} т/ч (питательная вода)")
    
    return {
        'G_pv': G_pv,
        'G_steam_d': G_steam_d,
        't_pv': ts_d,
        'h_pv': h_pv
    }

# ========== РАСЧЕТ ПВД ==========

def calc_pvd(pressures, G_pv, t_pv_deaerator):
    """
    Расчет подогревателей высокого давления (ПВД-5,6,7)
    
    Parameters:
    pressures : dict - давления в отборах ЦВД (P1, P2, P3)
    G_pv : float - расход питательной воды, т/ч
    t_pv_deaerator : float - температура питательной воды на выходе из деаэратора, °C
    
    Returns:
    dict - расходы пара в ПВД и температура после каждого ПВД
    """
    print("\n--- Расчет ПВД ---")
    print(f"G_pv = {G_pv:.1f} т/ч, t_вх = {t_pv_deaerator:.1f}°C")
    
    # Давления в отборах
    P1 = pressures.get('P1', 4.5)  # ПВД-7
    P2 = pressures.get('P2', 2.6)  # ПВД-6
    P3 = pressures.get('P3', 1.3)  # ПВД-5
    
    ts1 = ts(P1)
    ts2 = ts(P2)
    ts3 = ts(P3)
    
    print(f"P1 (ПВД-7) = {P1:.4f} МПа, ts1 = {ts1:.1f}°C")
    print(f"P2 (ПВД-6) = {P2:.4f} МПа, ts2 = {ts2:.1f}°C")
    print(f"P3 (ПВД-5) = {P3:.4f} МПа, ts3 = {ts3:.1f}°C")
    
    # Перевод расхода в кг/с
    G_pv_kg_s = G_pv * 1000 / 3600
    
    # Расчет ПВД-5
    t_out5 = ts3 - dt_ned_PVD
    t_in5 = t_pv_deaerator
    if t_out5 > t_in5:
        Q5 = G_pv_kg_s * cw * (t_out5 - t_in5)  # кВт
        G3 = Q5 / (h_steam(P3, ts3 + 30) - h_water_temp(t_out5)) * 3600 / 1000  # т/ч
    else:
        Q5 = 0
        G3 = 0
        t_out5 = t_in5
    G3 = max(0, G3)
    
    # Расчет ПВД-6
    t_out6 = ts2 - dt_ned_PVD
    t_in6 = t_out5
    if t_out6 > t_in6:
        Q6 = G_pv_kg_s * cw * (t_out6 - t_in6)
        G2 = Q6 / (h_steam(P2, ts2 + 40) - h_water_temp(t_out6)) * 3600 / 1000
    else:
        Q6 = 0
        G2 = 0
        t_out6 = t_in6
    G2 = max(0, G2)
    
    # Расчет ПВД-7
    t_out7 = ts1 - dt_ned_PVD
    t_in7 = t_out6
    if t_out7 > t_in7:
        Q7 = G_pv_kg_s * cw * (t_out7 - t_in7)
        G1 = Q7 / (h_steam(P1, ts1 + 50) - h_water_temp(t_out7)) * 3600 / 1000
    else:
        Q7 = 0
        G1 = 0
        t_out7 = t_in7
    G1 = max(0, G1)
    
    # Температура питательной воды после ПВД-7
    t_pv = t_out7
    
    print(f"\nРезультаты расчета ПВД:")
    print(f"  ПВД-5: t_in={t_in5:.1f}°C → t_out={t_out5:.1f}°C, G3={G3:.2f} т/ч")
    print(f"  ПВД-6: t_in={t_in6:.1f}°C → t_out={t_out6:.1f}°C, G2={G2:.2f} т/ч")
    print(f"  ПВД-7: t_in={t_in7:.1f}°C → t_out={t_out7:.1f}°C, G1={G1:.2f} т/ч")
    print(f"  t_pv = {t_pv:.1f}°C")
    
    # Суммарный расход на ПВД
    G_pvd_sum = G1 + G2 + G3
    
    return {
        'G1': G1, 'G2': G2, 'G3': G3,
        't_out5': t_out5, 't_out6': t_out6, 't_out7': t_out7,
        't_pv': t_pv,
        'G_pvd_sum': G_pvd_sum,
        'Q_pvd': (Q5 + Q6 + Q7) / 1000  # МВт
    }

# ========== ОСНОВНАЯ ФУНКЦИЯ РАСЧЕТА РЕГЕНЕРАЦИИ ==========

def calc_regeneration(pressures_cvd, pressures_csnd, G_ok, t_k, G_return, t_return):
    """
    Полный расчет регенеративной системы
    
    Parameters:
    pressures_cvd : dict - давления в отборах ЦВД (P1, P2, P3)
    pressures_csnd : dict - давления в отборах ЦСНД (P4, P5, P6, P7)
    G_ok : float - расход основного конденсата, т/ч
    t_k : float - температура конденсата на выходе из конденсатора, °C
    G_return : float - возврат конденсата от потребителей, т/ч
    t_return : float - температура возврата, °C
    
    Returns:
    dict - все параметры регенерации
    """
    print("\n" + "="*60)
    print("РАСЧЕТ РЕГЕНЕРАТИВНОЙ СИСТЕМЫ")
    print("="*60)
    
    # Шаг 1: Расчет ПНД
    pnd_results = calc_pnd(pressures_csnd, G_ok, t_k)
    
    # Шаг 2: Расчет деаэратора (пока без дренажа ПВД-5)
    # На первой итерации принимаем G_drain_pvd5 = 0
    deaerator_results = calc_deaerator(
        G_ok, 
        pnd_results['t_ok'], 
        0,  # G_drain_pvd5 (первое приближение)
        0,  # t_drain_pvd5
        G_return, 
        t_return
    )
    
    # Шаг 3: Расчет ПВД
    pvd_results = calc_pvd(pressures_cvd, deaerator_results['G_pv'], deaerator_results['t_pv'])
    
    # Шаг 4: Уточняем расчет деаэратора с учетом дренажа из ПВД-5
    # Дренаж ПВД-5 имеет температуру t_out5 (из ПВД-5)
    t_drain_pvd5 = pvd_results.get('t_out5', 160)
    
    deaerator_results_final = calc_deaerator(
        G_ok,
        pnd_results['t_ok'],
        pvd_results['G3'],  # G_drain_pvd5 (расход пара в ПВД-5)
        t_drain_pvd5,
        G_return,
        t_return
    )
    
    # Шаг 5: Пересчет ПВД с уточненным расходом питательной воды
    pvd_results_final = calc_pvd(
        pressures_cvd, 
        deaerator_results_final['G_pv'], 
        deaerator_results_final['t_pv']
    )
    
    # Собираем все результаты
    results = {
        'pnd': pnd_results,
        'deaerator': deaerator_results_final,
        'pvd': pvd_results_final,
        'G_ok': G_ok,
        't_k': t_k,
        't_pv': pvd_results_final['t_pv'],
        'G_pv': deaerator_results_final['G_pv'],
        'G_steam_d': deaerator_results_final['G_steam_d'],
        'G1': pvd_results_final['G1'],
        'G2': pvd_results_final['G2'],
        'G3': pvd_results_final['G3'],
        'G4': pnd_results['G4'],
        'G5': pnd_results['G5'],
        'G6': pnd_results['G6'],
        'G7': pnd_results['G7']
    }
    
    print("\n" + "="*60)
    print("ИТОГОВЫЕ ПАРАМЕТРЫ РЕГЕНЕРАЦИИ")
    print("="*60)
    print(f"t_ok = {pnd_results['t_ok']:.1f}°C")
    print(f"t_pv = {pvd_results_final['t_pv']:.1f}°C")
    print(f"G_pv = {deaerator_results_final['G_pv']:.2f} т/ч")
    print(f"G_steam_d = {deaerator_results_final['G_steam_d']:.2f} т/ч")
    print(f"\nРасходы в отборы (т/ч):")
    print(f"  ПВД-7 (G1): {pvd_results_final['G1']:.2f}")
    print(f"  ПВД-6 (G2): {pvd_results_final['G2']:.2f}")
    print(f"  ПВД-5 (G3): {pvd_results_final['G3']:.2f}")
    print(f"  ПНД-4 (G4): {pnd_results['G4']:.2f}")
    print(f"  ПНД-3 (G5): {pnd_results['G5']:.2f}")
    print(f"  ПНД-2 (G6): {pnd_results['G6']:.2f}")
    print(f"  ПНД-1 (G7): {pnd_results['G7']:.2f}")
    
    return results

# ========== ТЕСТИРОВАНИЕ ==========

if __name__ == "__main__":
    print("=" * 70)
    print("ТЕСТИРОВАНИЕ МОДУЛЯ РЕГЕНЕРАЦИИ")
    print("=" * 70)
    
    # Тестовые давления из предыдущих расчетов
    pressures_cvd = {
        'P1': 5.8,  # ПВД-7
        'P2': 4.2,  # ПВД-6
        'P3': 2.8   # ПВД-5
    }
    
    pressures_csnd = {
        'P4': 0.15,  # ПНД-4
        'P5': 0.10,  # ПНД-3
        'P6': 0.06,  # ПНД-2
        'P7': 0.03   # ПНД-1
    }
    
    # Тестовые параметры
    G_ok = 300  # т/ч - расход основного конденсата
    t_k = 30    # °C - температура конденсата
    G_return = 100  # т/ч - возврат конденсата
    t_return = 100  # °C - температура возврата
    
    # Расчет
    results = calc_regeneration(pressures_cvd, pressures_csnd, G_ok, t_k, G_return, t_return)
    
    print("\n" + "="*70)
    print("ТЕСТ ЗАВЕРШЕН УСПЕШНО")
    print("="*70)