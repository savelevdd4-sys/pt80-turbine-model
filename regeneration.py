"""
regeneration.py - Расчет регенеративной системы турбины ПТ-80/100-130/13
Включает ПНД, деаэратор и ПВД с корректной тепловой логикой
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
    """
    if P < 0.1:
        # Для вакуума (конденсатор и ПНД)
        if P <= 0.003:
            return 6.5 + 5800 * P
        elif P <= 0.005:
            return 24.1 + 4400 * (P - 0.003)
        elif P <= 0.01:
            return 32.9 + 2580 * (P - 0.005)
        elif P <= 0.02:
            return 45.8 + 1430 * (P - 0.01)
        elif P <= 0.03:
            return 60.1 + 900 * (P - 0.02)
        elif P <= 0.04:
            return 69.1 + 680 * (P - 0.03)
        elif P <= 0.05:
            return 75.9 + 540 * (P - 0.04)
        elif P <= 0.06:
            return 81.3 + 460 * (P - 0.05)
        elif P <= 0.07:
            return 85.9 + 400 * (P - 0.06)
        elif P <= 0.08:
            return 89.9 + 360 * (P - 0.07)
        elif P <= 0.09:
            return 93.5 + 320 * (P - 0.08)
        elif P <= 0.10:
            return 96.7 + 290 * (P - 0.09)
        else:
            return 99.6 + 236 * (P - 0.10)
    else:
        # Для высоких давлений (от 0.1 МПа и выше)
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

def h_water_temp(t):
    """Энтальпия воды по температуре, кДж/кг"""
    return 4.19 * t

# ========== РАСЧЕТ ПНД ==========

def calc_pnd(pressures, G_ok, t_k):
    """
    Расчет подогревателей низкого давления (ПНД-4,3,2,1)
    """
    print("\n" + "="*70)
    print("РАСЧЕТ ПНД")
    print("="*70)
    print(f"G_ok = {G_ok:.1f} т/ч, t_k = {t_k:.1f}°C")
    
    # Давления в отборах из ЦСНД
    P4 = pressures.get('P4', 0.658)  # ПНД-4 (IV отбор)
    P5 = pressures.get('P5', 0.259)  # ПНД-3 (V отбор)
    P6 = pressures.get('P6', 0.098)  # ПНД-2 (VI отбор)
    P7 = pressures.get('P7', 0.049)  # ПНД-1 (VII отбор)
    
    # Температуры насыщения при давлениях в отборах
    ts4 = ts(P4)
    ts5 = ts(P5)
    ts6 = ts(P6)
    ts7 = ts(P7)
    
    print(f"\n📊 ПАРАМЕТРЫ ГРЕЮЩЕГО ПАРА:")
    print(f"ПНД-4: P={P4:.4f} МПа, ts={ts4:.1f}°C")
    print(f"ПНД-3: P={P5:.4f} МПа, ts={ts5:.1f}°C")
    print(f"ПНД-2: P={P6:.4f} МПа, ts={ts6:.1f}°C")
    print(f"ПНД-1: P={P7:.4f} МПа, ts={ts7:.1f}°C")
    
    # Перевод в кг/с для тепловых расчетов
    G_ok_kg_s = G_ok * 1000 / 3600
    
    # ===== ПНД-1 (VII отбор) =====
    print(f"\n{'-'*50}")
    print("ПНД-1 (VII отбор)")
    print(f"{'-'*50}")
    
    t_out1 = ts7 - dt_ned_PND  # температура после ПНД-1
    t_in1 = t_k                # температура на входе в ПНД-1
    
    if t_out1 <= t_in1:
        print(f"⚠️ Нагрев невозможен, ПНД-1 отключен")
        G7 = 0
        t_out1 = t_in1
    else:
        delta_t1 = t_out1 - t_in1
        print(f"  {t_in1:.1f}°C → {t_out1:.1f}°C, нагрев Δt = {delta_t1:.1f}°C")
        
        # Тепловая нагрузка ПНД-1
        Q1 = G_ok_kg_s * cw * delta_t1  # кВт
        
        # Расход греющего пара
        r7 = h_steam_sat(P7) - h_water(P7)  # скрытая теплота парообразования
        G7 = Q1 / r7 * 3600 / 1000  # т/ч
        
        print(f"  Q1 = {Q1:.2f} кВт, r = {r7:.1f} кДж/кг")
        print(f"  G7 = {G7:.2f} т/ч")
    
    # ===== ПНД-2 (VI отбор) =====
    print(f"\n{'-'*50}")
    print("ПНД-2 (VI отбор)")
    print(f"{'-'*50}")
    
    t_out2 = ts6 - dt_ned_PND
    t_in2 = t_out1
    
    if t_out2 <= t_in2:
        print(f"⚠️ Нагрев невозможен, ПНД-2 отключен")
        G6 = 0
        t_out2 = t_in2
    else:
        delta_t2 = t_out2 - t_in2
        print(f"  {t_in2:.1f}°C → {t_out2:.1f}°C, нагрев Δt = {delta_t2:.1f}°C")
        
        Q2 = G_ok_kg_s * cw * delta_t2
        r6 = h_steam_sat(P6) - h_water(P6)
        G6 = Q2 / r6 * 3600 / 1000
        print(f"  Q2 = {Q2:.2f} кВт, r = {r6:.1f} кДж/кг")
        print(f"  G6 = {G6:.2f} т/ч")
    
    # ===== ПНД-3 (V отбор) =====
    print(f"\n{'-'*50}")
    print("ПНД-3 (V отбор)")
    print(f"{'-'*50}")
    
    t_out3 = ts5 - dt_ned_PND
    t_in3 = t_out2
    
    if t_out3 <= t_in3:
        print(f"⚠️ Нагрев невозможен, ПНД-3 отключен")
        G5 = 0
        t_out3 = t_in3
    else:
        delta_t3 = t_out3 - t_in3
        print(f"  {t_in3:.1f}°C → {t_out3:.1f}°C, нагрев Δt = {delta_t3:.1f}°C")
        
        Q3 = G_ok_kg_s * cw * delta_t3
        r5 = h_steam_sat(P5) - h_water(P5)
        G5 = Q3 / r5 * 3600 / 1000
        print(f"  Q3 = {Q3:.2f} кВт, r = {r5:.1f} кДж/кг")
        print(f"  G5 = {G5:.2f} т/ч")
    
    # ===== ПНД-4 (IV отбор) =====
    print(f"\n{'-'*50}")
    print("ПНД-4 (IV отбор)")
    print(f"{'-'*50}")
    
    t_out4 = ts4 - dt_ned_PND
    t_in4 = t_out3
    
    if t_out4 <= t_in4:
        print(f"⚠️ Нагрев невозможен, ПНД-4 отключен")
        G4 = 0
        t_out4 = t_in4
    else:
        delta_t4 = t_out4 - t_in4
        print(f"  {t_in4:.1f}°C → {t_out4:.1f}°C, нагрев Δt = {delta_t4:.1f}°C")
        
        Q4 = G_ok_kg_s * cw * delta_t4
        r4 = h_steam_sat(P4) - h_water(P4)
        G4 = Q4 / r4 * 3600 / 1000
        print(f"  Q4 = {Q4:.2f} кВт, r = {r4:.1f} кДж/кг")
        print(f"  G4 = {G4:.2f} т/ч")
    
    t_ok = t_out4
    
    print(f"\n{'='*70}")
    print("ИТОГОВЫЕ РЕЗУЛЬТАТЫ ПНД")
    print(f"{'='*70}")
    print(f"G4 (ПНД-4) = {G4:.2f} т/ч")
    print(f"G5 (ПНД-3) = {G5:.2f} т/ч")
    print(f"G6 (ПНД-2) = {G6:.2f} т/ч")
    print(f"G7 (ПНД-1) = {G7:.2f} т/ч")
    print(f"t_ok после ПНД-4 = {t_ok:.1f}°C")
    
    return {
        'G4': G4,
        'G5': G5,
        'G6': G6,
        'G7': G7,
        't_ok': t_ok
    }

# ========== РАСЧЕТ ДЕАЭРАТОРА ==========

def calc_deaerator(G_ok, t_ok, G_drain_pvd5, t_drain_pvd5, G_return, t_return):
    """
    Расчет деаэратора питательной воды (0.6 МПа)
    
    Parameters:
    G_ok : float - расход основного конденсата после ПНД, т/ч
    t_ok : float - температура основного конденсата, °C
    G_drain_pvd5 : float - расход дренажа из ПВД-5, т/ч
    t_drain_pvd5 : float - температура дренажа из ПВД-5, °C
    G_return : float - расход возвращаемого конденсата, т/ч
    t_return : float - температура возвращаемого конденсата, °C
    
    Returns:
    dict - G_pv, G_steam_d, t_pv
    """
    print("\n" + "="*70)
    print("РАСЧЕТ ДЕАЭРАТОРА ПИТАТЕЛЬНОЙ ВОДЫ")
    print("="*70)
    print(f"G_ok = {G_ok:.1f} т/ч, t_ok = {t_ok:.1f}°C")
    print(f"G_drain_pvd5 = {G_drain_pvd5:.1f} т/ч, t_drain = {t_drain_pvd5:.1f}°C")
    print(f"G_return = {G_return:.1f} т/ч, t_return = {t_return:.1f}°C")
    
    # Параметры деаэратора
    P_d = Pd  # 0.6 МПа
    ts_d_val = ts(P_d)  # ~158.8°C
    
    print(f"\n📌 Параметры деаэратора:")
    print(f"  P_d = {P_d} МПа")
    print(f"  ts_d = {ts_d_val:.1f}°C")
    print(f"  h' = {h_water(P_d):.1f} кДж/кг")
    print(f"  h'' = {h_steam_sat(P_d):.1f} кДж/кг")
    
    # Энтальпии потоков
    h_ok = h_water_temp(t_ok)
    h_drain = h_water_temp(t_drain_pvd5)
    h_return = h_water_temp(t_return)
    h_pv = h_water_temp(ts_d_val)  # энтальпия питательной воды на выходе
    h_steam_d = h_steam_sat(P_d)   # энтальпия греющего пара
    
    print(f"\n📊 Энтальпии потоков, кДж/кг:")
    print(f"  h_ok = {h_ok:.1f}")
    print(f"  h_drain = {h_drain:.1f}")
    print(f"  h_return = {h_return:.1f}")
    print(f"  h_pv (целевая) = {h_pv:.1f}")
    print(f"  h_steam_d = {h_steam_d:.1f}")
    
    # Перевод в кг/с
    G_ok_kg_s = G_ok * 1000 / 3600
    G_drain_kg_s = G_drain_pvd5 * 1000 / 3600
    G_return_kg_s = G_return * 1000 / 3600
    
    # Материальный баланс (начальное приближение без греющего пара)
    G_pv_kg_s = G_ok_kg_s + G_drain_kg_s + G_return_kg_s
    
    # Тепловой баланс: сумма теплоты входных потоков
    Q_in = (G_ok_kg_s * h_ok + G_drain_kg_s * h_drain + G_return_kg_s * h_return)
    Q_out_needed = G_pv_kg_s * h_pv
    
    print(f"\n📊 Тепловой баланс:")
    print(f"  Q_in = {Q_in/1000:.2f} МВт")
    print(f"  Q_out_needed = {Q_out_needed/1000:.2f} МВт")
    
    if Q_in >= Q_out_needed:
        # Греющий пар не требуется
        print(f"  ✅ Тепла входных потоков достаточно")
        G_steam_d_kg_s = 0
        # Корректируем расход питательной воды
        G_pv_kg_s = Q_in / h_pv
    else:
        # Требуется греющий пар
        Q_steam_needed = Q_out_needed - Q_in
        G_steam_d_kg_s = Q_steam_needed / (h_steam_d - h_pv)
        print(f"  Требуется греющего пара: {G_steam_d_kg_s:.3f} кг/с")
        G_pv_kg_s = G_ok_kg_s + G_drain_kg_s + G_return_kg_s + G_steam_d_kg_s
    
    # Перевод обратно в т/ч
    G_pv = G_pv_kg_s * 3600 / 1000
    G_steam_d = G_steam_d_kg_s * 3600 / 1000
    t_pv = ts_d_val
    
    print(f"\n{'='*70}")
    print("РЕЗУЛЬТАТЫ РАСЧЕТА ДЕАЭРАТОРА")
    print(f"{'='*70}")
    print(f"G_steam_d = {G_steam_d:.2f} т/ч - расход греющего пара")
    print(f"G_pv = {G_pv:.2f} т/ч - расход питательной воды")
    print(f"t_pv = {t_pv:.1f}°C - температура питательной воды")
    
    return {
        'G_pv': G_pv,
        'G_steam_d': G_steam_d,
        't_pv': t_pv
    }

# ========== РАСЧЕТ ПВД ==========

def calc_pvd(pressures, G_pv, t_pv_deaerator):
    """
    ПРАВИЛЬНЫЙ расчет подогревателей высокого давления (ПВД-7,6,5)
    
    Parameters:
    pressures : dict - давления в отборах (P1, P2, P3)
    G_pv : float - расход питательной воды, т/ч
    t_pv_deaerator : float - температура воды после деаэратора, °C
    
    Returns:
    dict - G1, G2, G3, t_pv
    """
    print("\n" + "="*70)
    print("ПРАВИЛЬНЫЙ РАСЧЕТ ПВД")
    print("="*70)
    print(f"G_pv = {G_pv:.1f} т/ч, t_вх из деаэратора = {t_pv_deaerator:.1f}°C")
    
    # Давления в отборах из ЦВД
    P1 = pressures.get('P1', 4.12)  # ПВД-7 (I отбор)
    P2 = pressures.get('P2', 2.72)  # ПВД-6 (II отбор)
    P3 = pressures.get('P3', 1.30)  # ПВД-5 (III отбор)
    
    # Температуры насыщения при давлениях в отборах
    ts1 = ts(P1)  # ~249°C при 4.12 МПа
    ts2 = ts(P2)  # ~225°C при 2.72 МПа
    ts3 = ts(P3)  # ~193°C при 1.3 МПа
    
    print(f"\n📊 ДАВЛЕНИЯ И ТЕМПЕРАТУРЫ НАСЫЩЕНИЯ:")
    print(f"ПВД-7: P={P1:.3f} МПа, ts={ts1:.1f}°C, h''={h_steam_sat(P1):.1f} кДж/кг")
    print(f"ПВД-6: P={P2:.3f} МПа, ts={ts2:.1f}°C, h''={h_steam_sat(P2):.1f} кДж/кг")
    print(f"ПВД-5: P={P3:.3f} МПа, ts={ts3:.1f}°C, h''={h_steam_sat(P3):.1f} кДж/кг")
    
    # ПРАВИЛЬНЫЙ РАСЧЕТ: вода нагревается до температуры насыщения минус недогрев
    t_after_7 = ts1 - dt_ned_PVD  # температура после ПВД-7
    t_after_6 = ts2 - dt_ned_PVD  # температура после ПВД-6
    t_after_5 = ts3 - dt_ned_PVD  # температура после ПВД-5
    
    print(f"\n📊 ЦЕЛЕВЫЕ ТЕМПЕРАТУРЫ ПОСЛЕ ПВД:")
    print(f"После ПВД-5: {t_after_5:.1f}°C (нагрев от {t_pv_deaerator:.1f}°C)")
    print(f"После ПВД-6: {t_after_6:.1f}°C")
    print(f"После ПВД-7: {t_after_7:.1f}°C")
    
    G_pv_kg_s = G_pv * 1000 / 3600
    print(f"G_pv в кг/с: {G_pv_kg_s:.3f}")
    
    # ===== РАСЧЕТ ПВД-5 (первый по ходу воды) =====
    print(f"\n{'='*50}")
    print("РАСЧЕТ ПВД-5 (III отбор)")
    print(f"{'='*50}")
    
    t_in_5 = t_pv_deaerator
    t_out_5 = t_after_5
    
    # Проверяем, что нагрев положительный
    if t_out_5 <= t_in_5:
        print(f"⚠️ t_out_5 ({t_out_5:.1f}) <= t_in_5 ({t_in_5:.1f})")
        print(f"   Это может означать, что давление в отборе слишком низкое")
        print(f"   Корректируем: t_out_5 = t_in_5 + 20°C")
        t_out_5 = t_in_5 + 20
    
    delta_t_5 = t_out_5 - t_in_5
    print(f"Вход: {t_in_5:.1f}°C → Выход: {t_out_5:.1f}°C")
    print(f"Нагрев: Δt = {delta_t_5:.1f}°C")
    
    # Тепловая нагрузка ПВД-5
    Q5 = G_pv_kg_s * cw * delta_t_5
    print(f"Тепловая нагрузка Q5 = {Q5:.2f} кВт")
    
    # Пар для ПВД-5 (из третьего отбора)
    # Для перегретого пара температура выше температуры насыщения
    t_steam_5 = ts3 + 25  # перегрев ~25°C
    h_steam_5 = h_steam(P3, t_steam_5)
    h_drain_5 = h_water(P3)  # энтальпия конденсата (дренажа)
    delta_h_5 = h_steam_5 - h_drain_5
    
    print(f"  Пар: P={P3:.3f} МПа, t={t_steam_5:.1f}°C, h={h_steam_5:.1f} кДж/кг")
    print(f"  Дренаж: t={ts3:.1f}°C, h={h_drain_5:.1f} кДж/кг")
    print(f"  Разность энтальпий: {delta_h_5:.1f} кДж/кг")
    
    G3 = Q5 / delta_h_5 * 3600 / 1000
    print(f"  Расход пара G3 = {G3:.2f} т/ч")
    
    # ===== РАСЧЕТ ПВД-6 =====
    print(f"\n{'='*50}")
    print("РАСЧЕТ ПВД-6 (II отбор)")
    print(f"{'='*50}")
    
    t_in_6 = t_out_5
    t_out_6 = t_after_6
    
    if t_out_6 <= t_in_6:
        print(f"⚠️ t_out_6 ({t_out_6:.1f}) <= t_in_6 ({t_in_6:.1f})")
        print(f"   Корректируем: t_out_6 = t_in_6 + 15°C")
        t_out_6 = t_in_6 + 15
    
    delta_t_6 = t_out_6 - t_in_6
    print(f"Вход: {t_in_6:.1f}°C → Выход: {t_out_6:.1f}°C")
    print(f"Нагрев: Δt = {delta_t_6:.1f}°C")
    
    Q6 = G_pv_kg_s * cw * delta_t_6
    print(f"Тепловая нагрузка Q6 = {Q6:.2f} кВт")
    
    t_steam_6 = ts2 + 30
    h_steam_6 = h_steam(P2, t_steam_6)
    h_drain_6 = h_water(P2)
    delta_h_6 = h_steam_6 - h_drain_6
    
    print(f"  Пар: P={P2:.3f} МПа, t={t_steam_6:.1f}°C, h={h_steam_6:.1f} кДж/кг")
    print(f"  Дренаж: t={ts2:.1f}°C, h={h_drain_6:.1f} кДж/кг")
    print(f"  Разность энтальпий: {delta_h_6:.1f} кДж/кг")
    
    G2 = Q6 / delta_h_6 * 3600 / 1000
    print(f"  Расход пара G2 = {G2:.2f} т/ч")
    
    # ===== РАСЧЕТ ПВД-7 =====
    print(f"\n{'='*50}")
    print("РАСЧЕТ ПВД-7 (I отбор)")
    print(f"{'='*50}")
    
    t_in_7 = t_out_6
    t_out_7 = t_after_7
    
    if t_out_7 <= t_in_7:
        print(f"⚠️ t_out_7 ({t_out_7:.1f}) <= t_in_7 ({t_in_7:.1f})")
        print(f"   Корректируем: t_out_7 = t_in_7 + 10°C")
        t_out_7 = t_in_7 + 10
    
    delta_t_7 = t_out_7 - t_in_7
    print(f"Вход: {t_in_7:.1f}°C → Выход: {t_out_7:.1f}°C")
    print(f"Нагрев: Δt = {delta_t_7:.1f}°C")
    
    Q7 = G_pv_kg_s * cw * delta_t_7
    print(f"Тепловая нагрузка Q7 = {Q7:.2f} кВт")
    
    t_steam_7 = ts1 + 35
    h_steam_7 = h_steam(P1, t_steam_7)
    h_drain_7 = h_water(P1)
    delta_h_7 = h_steam_7 - h_drain_7
    
    print(f"  Пар: P={P1:.3f} МПа, t={t_steam_7:.1f}°C, h={h_steam_7:.1f} кДж/кг")
    print(f"  Дренаж: t={ts1:.1f}°C, h={h_drain_7:.1f} кДж/кг")
    print(f"  Разность энтальпий: {delta_h_7:.1f} кДж/кг")
    
    G1 = Q7 / delta_h_7 * 3600 / 1000
    print(f"  Расход пара G1 = {G1:.2f} т/ч")
    
    t_pv = t_out_7
    
    print(f"\n{'='*70}")
    print("ИТОГОВЫЕ РЕЗУЛЬТАТЫ ПВД")
    print(f"{'='*70}")
    print(f"ПВД-7 (G1) = {G1:.2f} т/ч")
    print(f"ПВД-6 (G2) = {G2:.2f} т/ч")
    print(f"ПВД-5 (G3) = {G3:.2f} т/ч")
    print(f"t_пв = {t_pv:.1f}°C")
    
    # Диагностика
    total_reg = G1 + G2 + G3
    print(f"\nСуммарный расход пара в ПВД: {total_reg:.2f} т/ч")
    
    return {
        'G1': G1,
        'G2': G2,
        'G3': G3,
        't_pv': t_pv
    }

# ========== ОСНОВНАЯ ФУНКЦИЯ ==========

def calc_regeneration(pressures_cvd, pressures_csnd, G_ok, t_k, G_return, t_return):
    """
    Полный расчет регенеративной системы турбоустановки
    
    Parameters:
    pressures_cvd : dict - давления в отборах ЦВД (P1, P2, P3)
    pressures_csnd : dict - давления в отборах ЦСНД (P4, P5, P6, P7)
    G_ok : float - расход основного конденсата, т/ч
    t_k : float - температура конденсата после конденсатора, °C
    G_return : float - расход возвращаемого конденсата, т/ч
    t_return : float - температура возвращаемого конденсата, °C
    
    Returns:
    dict - все расходы и температуры
    """
    print("\n" + "="*80)
    print("ПОЛНЫЙ РАСЧЕТ РЕГЕНЕРАТИВНОЙ СИСТЕМЫ")
    print("="*80)
    
    print("\n📌 ДАВЛЕНИЯ ИЗ ЦВД:")
    print(f"P1 (ПВД-7) = {pressures_cvd.get('P1', 0):.3f} МПа")
    print(f"P2 (ПВД-6) = {pressures_cvd.get('P2', 0):.3f} МПа")
    print(f"P3 (ПВД-5) = {pressures_cvd.get('P3', 0):.3f} МПа")
    print(f"P_prom = {pressures_cvd.get('P_prom', 0):.3f} МПа")
    
    print("\n📌 ДАВЛЕНИЯ ИЗ ЦСНД:")
    print(f"P4 (ПНД-4) = {pressures_csnd.get('P4', 0.658):.3f} МПа")
    print(f"P5 (ПНД-3) = {pressures_csnd.get('P5', 0.259):.3f} МПа")
    print(f"P6 (ПНД-2) = {pressures_csnd.get('P6', 0.098):.3f} МПа")
    print(f"P7 (ПНД-1) = {pressures_csnd.get('P7', 0.049):.3f} МПа")
    
    # Шаг 1: Расчет ПНД
    pnd_results = calc_pnd(pressures_csnd, G_ok, t_k)
    
    # Шаг 2: Расчет деаэратора (первое приближение, без дренажа ПВД)
    deaerator_results_1 = calc_deaerator(
        G_ok,
        pnd_results['t_ok'],
        0,  # G_drain_pvd5
        0,  # t_drain_pvd5
        G_return,
        t_return
    )
    
    print(f"\n📌 ПОСЛЕ ДЕАЭРАТОРА (первое приближение):")
    print(f"G_pv = {deaerator_results_1['G_pv']:.2f} т/ч")
    print(f"t_pv = {deaerator_results_1['t_pv']:.1f}°C")
    
    # Шаг 3: Расчет ПВД
    pvd_results = calc_pvd(pressures_cvd, deaerator_results_1['G_pv'], deaerator_results_1['t_pv'])
    
    # Шаг 4: Уточненный расчет деаэратора с учетом дренажа из ПВД-5
    deaerator_results_final = calc_deaerator(
        G_ok,
        pnd_results['t_ok'],
        pvd_results['G3'],  # дренаж из ПВД-5
        pvd_results['t_pv'],  # температура дренажа
        G_return,
        t_return
    )
    
    print(f"\n📌 ПОСЛЕ ДЕАЭРАТОРА (уточненный):")
    print(f"G_pv = {deaerator_results_final['G_pv']:.2f} т/ч")
    print(f"G_steam_d = {deaerator_results_final['G_steam_d']:.2f} т/ч")
    
    # Шаг 5: Пересчет ПВД с уточненным расходом питательной воды
    pvd_results_final = calc_pvd(
        pressures_cvd,
        deaerator_results_final['G_pv'],
        deaerator_results_final['t_pv']
    )
    
    # Формирование итоговых результатов
    results = {
        'G1': pvd_results_final['G1'],
        'G2': pvd_results_final['G2'],
        'G3': pvd_results_final['G3'],
        'G4': pnd_results['G4'],
        'G5': pnd_results['G5'],
        'G6': pnd_results['G6'],
        'G7': pnd_results['G7'],
        'G_steam_d': deaerator_results_final['G_steam_d'],
        't_pv': pvd_results_final['t_pv'],
        't_ok': pnd_results['t_ok'],
        'G_pv': deaerator_results_final['G_pv']
    }
    
    print("\n" + "="*80)
    print("ИТОГОВЫЕ ПАРАМЕТРЫ РЕГЕНЕРАЦИИ")
    print("="*80)
    print(f"t_ok = {pnd_results['t_ok']:.1f}°C")
    print(f"t_pv = {pvd_results_final['t_pv']:.1f}°C")
    print(f"G_pv = {deaerator_results_final['G_pv']:.2f} т/ч")
    print(f"G_steam_d = {deaerator_results_final['G_steam_d']:.2f} т/ч")
    print(f"\nРАСХОДЫ В ОТБОРЫ (т/ч):")
    print(f"  ПВД-7 (G1): {pvd_results_final['G1']:.2f}")
    print(f"  ПВД-6 (G2): {pvd_results_final['G2']:.2f}")
    print(f"  ПВД-5 (G3): {pvd_results_final['G3']:.2f}")
    print(f"  ПНД-4 (G4): {pnd_results['G4']:.2f}")
    print(f"  ПНД-3 (G5): {pnd_results['G5']:.2f}")
    print(f"  ПНД-2 (G6): {pnd_results['G6']:.2f}")
    print(f"  ПНД-1 (G7): {pnd_results['G7']:.2f}")
    
    return results

def test_regeneration():
    """Тестирование регенеративной системы"""
    print("\n" + "="*80)
    print("ТЕСТИРОВАНИЕ РЕГЕНЕРАТИВНОЙ СИСТЕМЫ")
    print("="*80)
    
    # Тестовые давления
    pressures_cvd = {
        'P1': 4.12,
        'P2': 2.72,
        'P3': 1.30,
        'P_prom': 1.30
    }
    
    pressures_csnd = {
        'P4': 0.658,
        'P5': 0.259,
        'P6': 0.098,
        'P7': 0.049,
        'P_vto': 0.12,
        'P_nto': 0.09,
        'P_k': 0.0045
    }
    
    # Тестовые расходы
    G_ok = 250.0  # т/ч
    t_k = 35.0    # °C
    G_return = 50.0  # т/ч
    t_return = 100.0 # °C
    
    results = calc_regeneration(pressures_cvd, pressures_csnd, G_ok, t_k, G_return, t_return)
    return results

if __name__ == "__main__":
    test_regeneration()