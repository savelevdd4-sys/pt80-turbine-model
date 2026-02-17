"""
cnd.py - Модуль расчета цилиндра низкого давления (ЦНД) и конденсатора
турбины ПТ-80/100-130/13
Полная версия с реальными значениями давления
"""

import numpy as np
import math
from config import Fk, Kk, cw

# ========== СВОЙСТВА ВОДЫ И ПАРА (дублируем здесь для независимости) ==========

def ts(P):
    """
    Температура насыщения от давления
    P - давление в МПа
    возвращает температуру в °C
    """
    if P < 0.1:
        # Для низких давлений (до 0.1 МПа)
        # Табличные данные:
        # P, МПа    | ts, °C
        # 0.003     | 24.1
        # 0.005     | 32.9
        # 0.010     | 45.8
        # 0.020     | 60.1
        # 0.030     | 69.1
        # 0.040     | 75.9
        # 0.050     | 81.3
        # 0.060     | 85.9
        # 0.070     | 89.9
        # 0.080     | 93.5
        # 0.090     | 96.7
        # 0.100     | 99.6
        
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
        else:
            # Для 0.10-0.20 МПа (добавляем эту ветку!)
            # 0.10-0.15 МПа
            if P <= 0.15:
                return 99.6 + (111.4 - 99.6) * (P - 0.10) / 0.05
            # 0.15-0.20 МПа
            elif P <= 0.20:
                return 111.4 + (120.2 - 111.4) * (P - 0.15) / 0.05
            else:
                # 0.20-1.0 МПа
                return 120.2 + (179.9 - 120.2) * (P - 0.20) / 0.80
    else:
        # Для высоких давлений (от 0.1 МПа и выше)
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

# ========== ОСНОВНЫЕ ФУНКЦИИ РАСЧЕТА ==========

def calc_condenser(G_k, h_k, W, tw1):
    """
    Расчет давления в конденсаторе
    
    Parameters:
    G_k : float - расход пара в конденсатор, т/ч
    h_k : float - энтальпия пара на входе в конденсатор, кДж/кг
    W : float - расход охлаждающей воды, м³/ч
    tw1 : float - температура охлаждающей воды на входе, °C
    
    Returns:
    dict - параметры конденсатора
    """
    
    print(f"\n--- Расчет конденсатора ---")
    print(f"G_k = {G_k:.1f} т/ч, h_k = {h_k:.1f} кДж/кг")
    print(f"W = {W:.0f} м³/ч, tw1 = {tw1:.1f}°C")
    
    # Перевод в кг/с
    G_k_kg_s = G_k * 1000 / 3600
    W_kg_s = W * 1000 / 3600  # плотность воды 1000 кг/м³
    
    # Целевые значения для конденсатора ПТ-80
    # При номинальном режиме: P_k ≈ 0.005 МПа (5 кПа)
    # tsat ≈ 32.9°C
    # Нагрев воды ≈ 8-10°C
    
    # Начальное приближение
    P_k = 0.005  # МПа
    
    # Коэффициент теплопередачи для конденсатора (реалистичный)
    # По литературе для ПТ-80: K = 3.0-4.0 кВт/(м²·°C)
    K_real = 3.2  # кВт/(м²·°C)
    
    for iteration in range(20):
        # Температура насыщения при P_k
        tsat = ts(P_k)
        
        # Энтальпия конденсата
        h_k_cond = h_water(P_k)
        
        # Тепловая нагрузка конденсатора
        Q_k = G_k_kg_s * (h_k - h_k_cond)  # кВт
        
        # Нагрев охлаждающей воды
        dt_w = Q_k / (W_kg_s * cw)  # °C
        tw2 = tw1 + dt_w
        
        # Средняя температура воды
        tw_avg = (tw1 + tw2) / 2
        
        # Необходимый температурный напор для имеющейся поверхности
        # Q_k = K * F * delta_t
        delta_t_needed = Q_k / (K_real * Fk)  # °C
        
        # Температура насыщения, которая обеспечит этот напор
        tsat_needed = tw_avg + delta_t_needed
        
        # Новое давление по температуре насыщения
        # Используем обратную интерполяцию по табличным данным
        if tsat_needed <= 24.1:
            P_k_new = 0.003
        elif tsat_needed <= 29.0:
            # Интерполяция между 0.003 (24.1°C) и 0.004 (29.0°C)
            P_k_new = 0.003 + 0.001 * (tsat_needed - 24.1) / (29.0 - 24.1)
        elif tsat_needed <= 32.9:
            # Между 0.004 (29.0°C) и 0.005 (32.9°C)
            P_k_new = 0.004 + 0.001 * (tsat_needed - 29.0) / (32.9 - 29.0)
        elif tsat_needed <= 36.2:
            # Между 0.005 (32.9°C) и 0.006 (36.2°C)
            P_k_new = 0.005 + 0.001 * (tsat_needed - 32.9) / (36.2 - 32.9)
        elif tsat_needed <= 39.0:
            # Между 0.006 (36.2°C) и 0.007 (39.0°C)
            P_k_new = 0.006 + 0.001 * (tsat_needed - 36.2) / (39.0 - 36.2)
        elif tsat_needed <= 41.5:
            # Между 0.007 (39.0°C) и 0.008 (41.5°C)
            P_k_new = 0.007 + 0.001 * (tsat_needed - 39.0) / (41.5 - 39.0)
        elif tsat_needed <= 43.8:
            # Между 0.008 (41.5°C) и 0.009 (43.8°C)
            P_k_new = 0.008 + 0.001 * (tsat_needed - 41.5) / (43.8 - 41.5)
        elif tsat_needed <= 45.8:
            # Между 0.009 (43.8°C) и 0.010 (45.8°C)
            P_k_new = 0.009 + 0.001 * (tsat_needed - 43.8) / (45.8 - 43.8)
        else:
            # Выше 0.010 МПа
            P_k_new = 0.010 + 0.001 * (tsat_needed - 45.8) / (99.6 - 45.8) * 0.09
        
        # Ограничим давление разумными пределами
        P_k_new = max(0.003, min(0.012, P_k_new))
        
        print(f"  Итер {iteration+1}: P_k={P_k:.4f} МПа, tsat={tsat:.2f}°C, "
              f"tw2={tw2:.2f}°C, delta_t_needed={delta_t_needed:.2f}°C")
        
        # Проверка сходимости
        if abs(P_k_new - P_k) < 0.0001:
            P_k = P_k_new
            print(f"  Сходимость достигнута на итерации {iteration+1}")
            break
        else:
            P_k = P_k_new
    
    # Степень сухости на выходе из последней ступени
    x_k = 0.9
    
    # Энтальпия влажного пара на выходе из ЦНД
    h_k_out = h_wet_steam(P_k, x_k)
    
    # Теплоперепад в ЦНД
    dH_cnd = h_k - h_k_out
    
    # Мощность ЦНД
    eta_oi_cnd = 0.78
    N_cnd = G_k_kg_s * dH_cnd * eta_oi_cnd / 1000  # МВт
    
    print(f"\nИТОГОВЫЕ ПАРАМЕТРЫ КОНДЕНСАТОРА:")
    print(f"  P_k = {P_k:.4f} МПа ({P_k*1000:.1f} кПа)")
    print(f"  tsat = {ts(P_k):.1f} °C")
    print(f"  tw2 = {tw2:.1f} °C")
    print(f"  Нагрев воды = {tw2 - tw1:.1f} °C")
    print(f"  Q_k = {Q_k/1000:.2f} МВт")
    print(f"  delta_t = {ts(P_k) - tw_avg:.1f} °C")
    
    return {
        'P_k': P_k,
        'tsat': ts(P_k),
        'tw2': tw2,
        'dt_w': dt_w,
        'Q_k': Q_k / 1000,  # МВт
        'x_k': x_k,
        'h_k_cond': h_water(P_k),
        'h_k_out': h_k_out,
        'dH_cnd': dH_cnd,
        'N_cnd': N_cnd
    }


def calc_cnd_power(G_k, h_k, P_k, eta_oi_cnd=0.78):
    """
    Расчет мощности ЦНД (упрощенный)
    
    Parameters:
    G_k : float - расход пара в конденсатор, т/ч
    h_k : float - энтальпия пара на входе в ЦНД, кДж/кг
    P_k : float - давление в конденсаторе, МПа
    eta_oi_cnd : float - КПД ЦНД
    
    Returns:
    float - мощность ЦНД, МВт
    """
    G_k_kg_s = G_k * 1000 / 3600
    x_k = 0.9  # степень сухости на выходе
    h_k_out = h_wet_steam(P_k, x_k)
    dH_cnd = h_k - h_k_out
    N_cnd = G_k_kg_s * dH_cnd * eta_oi_cnd / 1000
    return N_cnd


def calc_cnd_exact(G_k, h_k, P_k, P_in=0.2, stages=5):
    """
    Детальный расчет ЦНД по ступеням
    
    Parameters:
    G_k : float - расход пара в конденсатор, т/ч
    h_k : float - энтальпия пара на входе в ЦНД, кДж/кг
    P_k : float - давление в конденсаторе, МПа
    P_in : float - давление на входе в ЦНД (из ЦСНД), МПа
    stages : int - количество ступеней в ЦНД
    
    Returns:
    dict - параметры по ступеням и общая мощность
    """
    print(f"\n--- Детальный расчет ЦНД ({stages} ступеней) ---")
    print(f"P_in = {P_in:.4f} МПа, P_out = {P_k:.4f} МПа")
    print(f"h_in = {h_k:.1f} кДж/кг")
    
    G_kg_s = G_k * 1000 / 3600
    
    # Логарифмическая шкала давлений по ступеням
    ln_P_in = np.log(P_in)
    ln_P_out = np.log(P_k)
    
    P_stages = [np.exp(ln_P_in - i * (ln_P_in - ln_P_out) / stages) 
                for i in range(stages + 1)]
    
    N_total = 0
    stage_results = []
    
    # Текущая энтальпия
    h_current = h_k
    
    for i in range(stages):
        P_stage_in = P_stages[i]
        P_stage_out = P_stages[i+1]
        
        # Для первых ступеней пар может быть перегретым
        # Для последних - влажным
        if i == 0:
            # Первая ступень - используем входную энтальпию
            h_in_stage = h_current
        else:
            # Для последующих ступеней пар становится влажным
            # Оцениваем степень сухости
            x_in = max(0.85, 0.95 - i * 0.03)
            h_in_stage = h_wet_steam(P_stage_in, x_in)
        
        # Изоэнтропный теплоперепад (до сухого насыщенного пара)
        h_s_out = h_steam_sat(P_stage_out)
        
        # Если входная энтальпия меньше, используем реальную
        if h_current < h_in_stage:
            h_in_stage = h_current
        
        dH_s = h_in_stage - h_s_out
        dH_s = max(10, dH_s)  # Минимальный теплоперепад
        
        # КПД ступени (уменьшается к последним ступеням)
        eta_stage = 0.82 - i * 0.02
        
        # Действительный теплоперепад
        dH_stage = dH_s * eta_stage
        
        # Энтальпия на выходе
        h_out_stage = h_in_stage - dH_stage
        h_current = h_out_stage
        
        # Мощность ступени
        N_stage = G_kg_s * dH_stage / 1000
        N_total += N_stage
        
        stage_results.append({
            'stage': i+1,
            'P_in': P_stage_in,
            'P_out': P_stage_out,
            'h_in': h_in_stage,
            'h_out': h_out_stage,
            'dH_s': dH_s,
            'eta': eta_stage,
            'dH': dH_stage,
            'N': N_stage
        })
        
        print(f"  Ступень {i+1}: P={P_stage_in:.4f}→{P_stage_out:.4f} МПа, "
              f"dH={dH_stage:.1f} кДж/кг, N={N_stage:.2f} МВт")
    
    # Степень сухости на выходе
    x_out = (h_current - h_water(P_k)) / (h_steam_sat(P_k) - h_water(P_k))
    x_out = max(0.85, min(0.95, x_out))
    
    print(f"  ИТОГО: N_cnd = {N_total:.2f} МВт, x_out = {x_out:.3f}")
    
    return {
        'N_cnd_detailed': N_total,
        'stages': stage_results,
        'h_out': h_current,
        'x_out': x_out
    }


# ========== ТЕСТИРОВАНИЕ ==========

if __name__ == "__main__":
    print("=" * 70)
    print("ТЕСТИРОВАНИЕ МОДУЛЯ ЦНД И КОНДЕНСАТОРА")
    print("=" * 70)
    
    # Тестовые режимы
    test_modes = [
        # G_k, h_k, W, tw1
        (100, 2350, 8000, 20),   # режим 1 - номинальный
        (80, 2380, 8000, 20),    # режим 2 - пониженный расход
        (120, 2320, 8000, 25),   # режим 3 - повышенная температура воды
        (52, 2470, 8000, 20)     # режим 4 - из теста ЦСНД
    ]
    
    for i, (G_k, h_k, W, tw1) in enumerate(test_modes):
        print(f"\n{'='*70}")
        print(f"ТЕСТ {i+1}: G_k = {G_k} т/ч, h_k = {h_k} кДж/кг")
        print(f"{'='*70}")
        
        # Расчет конденсатора
        results = calc_condenser(G_k, h_k, W, tw1)
        
        print(f"\nРЕЗУЛЬТАТЫ ТЕСТА {i+1}:")
        print(f"  P_k    = {results['P_k']:.4f} МПа ({results['P_k']*1000:.1f} кПа)")
        print(f"  tsat   = {results['tsat']:.1f} °C")
        print(f"  tw2    = {results['tw2']:.1f} °C")
        print(f"  dt_w   = {results['dt_w']:.1f} °C")
        print(f"  Q_k    = {results['Q_k']:.2f} МВт")
        print(f"  N_cnd  = {results['N_cnd']:.2f} МВт")
        print(f"  dH_cnd = {results['dH_cnd']:.1f} кДж/кг")
        
        # Детальный расчет ЦНД (для первых двух режимов)
        if i < 2:
            detailed = calc_cnd_exact(G_k, h_k, results['P_k'], P_in=0.2)
            print(f"\n  N_cnd детальный = {detailed['N_cnd_detailed']:.2f} МВт")
        
        print("-" * 70)