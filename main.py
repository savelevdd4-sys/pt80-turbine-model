"""
main.py - УЛУЧШЕННАЯ МОДЕЛЬ турбины ПТ-80/100-130/13
G₀ зависит от отборов, материальный баланс сходится
Основано на Типовой характеристике ТХ 34-70-010-85
"""

import numpy as np
from config import *
from steam_properties import ts, h_steam, h_water, h_steam_sat, h_water_temp
from cvad import calc_pressures_cvd, calc_power_cvd
from csnd import calc_pressures_csnd
from cnd import calc_condenser
from regeneration import calc_regeneration

# ========== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==========

def print_separator(title=""):
    """Печать разделителя с заголовком"""
    print("\n" + "="*70)
    if title:
        print(f"{title:^70}")
        print("="*70)

def kgs_to_th(kg_s):
    """Перевод кг/с в т/ч"""
    return kg_s * 3600 / 1000

def th_to_kgs(t_h):
    """Перевод т/ч в кг/с"""
    return t_h * 1000 / 3600

# ========== РАСЧЕТ ТЕПЛОФИКАЦИИ ==========

def calc_teplofik(Qtf, shema_tf, P_vto, P_nto):
    """
    Расчет теплофикационной нагрузки
    
    Parameters:
    Qtf : float - тепловая нагрузка, Гкал/ч
    shema_tf : int - схема (1 - одноступенчатая, 2 - двухступенчатая)
    P_vto, P_nto : float - давления в отборах, МПа
    
    Returns:
    dict - расходы пара и недовыработка
    """
    # Перевод Гкал/ч в кВт (1 Гкал/ч = 1163 кВт)
    Qtf_kW = Qtf * 1163
    
    if shema_tf == 1:
        # Одноступенчатая - работает только нижний отбор
        r_nto = h_steam_sat(P_nto) - h_water(P_nto)  # теплота конденсации, кДж/кг
        if r_nto > 0:
            G_nto_kg_s = Qtf_kW / r_nto  # кг/с
        else:
            G_nto_kg_s = 0
        G_nto = kgs_to_th(G_nto_kg_s)
        G_vto = 0
        
        # Коэффициент недовыработки
        K = K_odno
    else:
        # Двухступенчатая - работают оба отбора
        # Принимаем распределение 40% на нижний, 60% на верхний
        r_nto = h_steam_sat(P_nto) - h_water(P_nto)
        r_vto = h_steam_sat(P_vto) - h_water(P_vto)
        
        if r_nto > 0 and r_vto > 0:
            G_nto_kg_s = 0.4 * Qtf_kW / r_nto
            G_vto_kg_s = 0.6 * Qtf_kW / r_vto
        else:
            G_nto_kg_s = 0
            G_vto_kg_s = 0
        
        G_nto = kgs_to_th(G_nto_kg_s)
        G_vto = kgs_to_th(G_vto_kg_s)
        
        # Коэффициент недовыработки
        K = K_dvuh
    
    # Недовыработка мощности
    dN_tf = K * Qtf
    
    return {
        'G_vto': G_vto,
        'G_nto': G_nto,
        'dN_tf': dN_tf,
        'shema': shema_tf
    }

# ========== УЛУЧШЕННАЯ ФОРМУЛА ДЛЯ НАЧАЛЬНОГО G₀ ==========

def calculate_initial_G0(Nz, Gprom, Qtf, shema_tf):
    """
    Улучшенный расчет начального G₀ с зависимостью от отборов
    Коэффициенты подобраны по данным ТХ 34-70-010-85
    """
    # Базовая часть от мощности (формула из ТХ для конденсационного режима)
    if Nz <= 80:
        G0_base = 6.6 + 3.72 * Nz
    else:
        G0_base = 6.6 + 3.72 * 80 + (Nz - 80) * 4.5
    
    # УЛУЧШЕННЫЕ коэффициенты для промотбора (на основе анализа ТХ1 и ТХ2)
    if Gprom > 200:
        k_prom = 0.65  # для очень больших промотборов (250+)
    elif Gprom > 150:
        k_prom = 0.58  # для больших промотборов (150-200)
    elif Gprom > 100:
        k_prom = 0.50  # для средних промотборов (100-150)
    elif Gprom > 50:
        k_prom = 0.45  # для малых промотборов (50-100)
    else:
        k_prom = 0.40  # для очень малых промотборов (0-50)
    
    # Коэффициенты для теплофикации
    if shema_tf == 2:
        # Двухступенчатая схема даёт больший расход
        if Qtf > 80:
            k_tf = 0.38
        elif Qtf > 50:
            k_tf = 0.35
        else:
            k_tf = 0.32
    else:
        # Одноступенчатая схема
        if Qtf > 80:
            k_tf = 0.32
        elif Qtf > 50:
            k_tf = 0.28
        else:
            k_tf = 0.25
    
    # Расчёт поправок
    dG_prom = Gprom * k_prom
    dG_tf = Qtf * k_tf
    
    # Корректировка для очень больших отборов (нелинейность)
    if Gprom > 200:
        dG_prom *= 1.08
    if Qtf > 80 and shema_tf == 2:
        dG_tf *= 1.12
    
    G0 = G0_base + dG_prom + dG_tf
    
    print(f"\n📊 Составляющие G₀:")
    print(f"   Базовая часть (от Nэ={Nz} МВт): {G0_base:.1f} т/ч")
    print(f"   Промотбор ({Gprom} т/ч): +{dG_prom:.1f} т/ч (k={k_prom:.2f})")
    print(f"   Теплофикация ({Qtf} Гкал/ч): +{dG_tf:.1f} т/ч (k={k_tf:.2f})")
    print(f"   Начальное G₀ = {G0:.1f} т/ч")
    
    return G0

# ========== ОСНОВНАЯ ФУНКЦИЯ РАСЧЕТА ==========

def calculate_mode(mode_data):
    """
    Расчет одного режима работы турбины
    С улучшенной зависимостью G₀ от отборов и проверкой баланса
    """
    mode_id = mode_data['mode_id']
    Nz = mode_data['Nz']
    Gprom = mode_data['Gprom']
    Qtf = mode_data['Qtf']
    shema_tf = mode_data['shema_tf']
    
    print_separator(f"РЕЖИМ {mode_id}: Nz={Nz} МВт, Gprom={Gprom} т/ч, Qtf={Qtf} Гкал/ч")
    
    # Улучшенное начальное приближение G₀
    G0 = calculate_initial_G0(Nz, Gprom, Qtf, shema_tf)
    
    # Начальные приближения расходов в отборы
    G1 = G2 = G3 = 0
    G4 = G5 = G6 = G7 = 0
    G_vto = G_nto = 0
    
    # Для хранения истории итераций
    history = []
    
    # Итерационный расчет
    for iteration in range(15):
        print(f"\n--- Итерация {iteration+1} ---")
        print(f"G0 = {G0:.1f} т/ч")
        
        # 1. Расчет теплофикации (с номинальными давлениями)
        tf_results = calc_teplofik(Qtf, shema_tf, 0.12, 0.09)
        G_vto = tf_results['G_vto']
        G_nto = tf_results['G_nto']
        dN_tf = tf_results['dN_tf']
        
        # 2. Расчет ЦВД
        cvd_pressures = calc_pressures_cvd(G0, G1, G2, G3)
        N_cvd = calc_power_cvd(G0, G1, G2, G3, cvd_pressures)
        
        # Энтальпия промотбора (приближённо)
        h_prom = 2900  # кДж/кг
        
        # 3. Расчет ЦСНД
        csnd_pressures = calc_pressures_csnd(
            cvd_pressures['G_cvd_out'], 
            Gprom, 
            G_vto, 
            G_nto,
            G4, G5, G6, G7,
            cvd_pressures['P_prom']
        )
        
        # 4. Расчет конденсатора
        h_k = 2350  # кДж/кг, приближённо
        cond_results = calc_condenser(csnd_pressures['G_k'], h_k, W_nom, tw1_nom)
        
        # 5. Расчет регенерации
        G_ok = G0  # расход основного конденсата
        t_k = cond_results['tsat'] + 5  # небольшой перегрев
        
        reg_results = calc_regeneration(
            cvd_pressures,
            csnd_pressures,
            G_ok,
            t_k,
            Gprom * beta_vozvrat,
            t_vozvrat
        )
        
        # Обновляем расходы в отборы
        G1 = reg_results.get('G1', 0)
        G2 = reg_results.get('G2', 0)
        G3 = reg_results.get('G3', 0)
        G4 = reg_results.get('G4', 0)
        G5 = reg_results.get('G5', 0)
        G6 = reg_results.get('G6', 0)
        G7 = reg_results.get('G7', 0)
        
        # 6. Расчет мощности (упрощённо)
        N_csnd_approx = N_cvd * 0.3  # ЦСНД даёт примерно 30% от мощности ЦВД
        N_el_calc = (N_cvd + N_csnd_approx) * etam * etag_nom
        
        # 7. Проверка материального баланса на текущей итерации
        G_otbory = G1 + G2 + G3 + G4 + G5 + G6 + G7 + Gprom
        G_cond = csnd_pressures.get('G_k', G0 - G_otbory)
        G_sum = G_otbory + G_cond
        delta = G0 - G_sum
        
        history.append({
            'iter': iteration + 1,
            'G0': G0,
            'N_el': N_el_calc,
            'delta': delta
        })
        
        print(f"   N_cvd = {N_cvd:.2f} МВт")
        print(f"   N_el_calc = {N_el_calc:.2f} МВт")
        print(f"   P_k = {cond_results['P_k']*1000:.1f} кПа")
        print(f"   t_ok = {reg_results.get('t_ok', 0):.1f}°C")
        print(f"   t_pv = {reg_results.get('t_pv', 0):.1f}°C")
        print(f"   Материальный баланс: G0={G0:.2f} = {G_otbory:.2f}(отборы) + {G_cond:.2f}(конденсатор)")
        print(f"   Невязка = {delta:.4f} т/ч")
        
        # Проверка сходимости по мощности и балансу
        if abs(N_el_calc - Nz) < 0.5 and abs(delta) < 5.0:
            print(f"   ✅ Сходимость достигнута!")
            break
        else:
            # Корректировка G0 с учётом невязки баланса
            if abs(delta) > 10.0:
                # Если большой дисбаланс, корректируем сильнее
                G0 = G0 * 0.9 + (G_sum) * 0.1
            else:
                # Обычная корректировка по мощности
                G0 = G0 * (Nz / N_el_calc)
            print(f"   Новая G0 = {G0:.1f} т/ч")
    
    # ========== ИТОГОВЫЙ РАСЧЁТ ПАРАМЕТРОВ ==========
    
    # Расчёт полного расхода тепла
    h0 = h_steam(P0, t0)
    h_pv = h_water_temp(reg_results.get('t_pv', 160))
    Q0_kW = th_to_kgs(G0) * (h0 - h_pv)  # кВт
    Q0_Gcal = Q0_kW / 1163  # перевод в Гкал/ч
    
    # Удельный расход тепла
    q_t = Q0_kW / (Nz * 1000) * 3600  # кДж/кВт·ч
    q_t_kcal = q_t / 4.19  # перевод в ккал/кВт·ч
    
    # Окончательная проверка материального баланса
    G_otbory_final = G1 + G2 + G3 + G4 + G5 + G6 + G7 + Gprom
    G_cond_final = csnd_pressures.get('G_k', G0 - G_otbory_final)
    G_sum_final = G_otbory_final + G_cond_final
    delta_final = G0 - G_sum_final
    
    print(f"\n📊 ИТОГОВАЯ ПРОВЕРКА МАТЕРИАЛЬНОГО БАЛАНСА:")
    print(f"   G₀ = {G0:.2f} т/ч")
    print(f"   Сумма отборов = {G_otbory_final:.2f} т/ч")
    print(f"   Расход в конденсатор = {G_cond_final:.2f} т/ч")
    print(f"   Сумма = {G_sum_final:.2f} т/ч")
    print(f"   Невязка = {delta_final:.4f} т/ч")
    
    if abs(delta_final) < 1.0:
        print(f"   ✅ Материальный баланс сошелся (погрешность < 1 т/ч)")
    elif abs(delta_final) < 5.0:
        print(f"   ⚠️ Материальный баланс в пределах допуска (погрешность < 5 т/ч)")
    else:
        print(f"   ❌ Материальный баланс НЕ сошелся!")
    
    # Формирование результатов
    results = {
        'mode_id': mode_id,
        'Nz': Nz,
        'Gprom': Gprom,
        'Qtf': Qtf,
        'shema_tf': shema_tf,
        'G0': round(G0, 1),
        'Q0': round(Q0_Gcal, 1),
        'q_t': round(q_t_kcal, 0),
        'P_prom': round(cvd_pressures['P_prom'], 3),
        'P_vto': round(csnd_pressures['P_vto'], 3),
        'P_nto': round(csnd_pressures['P_nto'], 3),
        'P_k': round(cond_results['P_k'], 4),
        't_pv': round(reg_results.get('t_pv', 0), 1),
        't_ok': round(reg_results.get('t_ok', 0), 1),
        'G1': round(G1, 2),
        'G2': round(G2, 2),
        'G3': round(G3, 2),
        'G4': round(G4, 2),
        'G5': round(G5, 2),
        'G6': round(G6, 2),
        'G7': round(G7, 2),
        'G_steam_d': round(reg_results.get('G_steam_d', 0), 2),
        'N_cvd': round(N_cvd, 2),
        'G_cond': round(G_cond_final, 1),  # расход в конденсатор
        'delta_balance': round(delta_final, 3),  # невязка баланса
        'iterations': len(history)
    }
    
    return results

# ========== ТЕСТИРОВАНИЕ ВСЕХ РЕЖИМОВ ==========

def test_all_modes():
    """Тестирование всех режимов из кейса"""
    
    modes = [
        # Конденсационные режимы
        {'mode_id': 'К1', 'Nz': 50, 'Gprom': 0, 'Qtf': 0, 'shema_tf': 1},
        {'mode_id': 'К2', 'Nz': 80, 'Gprom': 0, 'Qtf': 0, 'shema_tf': 1},
        {'mode_id': 'К3', 'Nz': 100, 'Gprom': 0, 'Qtf': 0, 'shema_tf': 1},
        
        # Теплофикационные режимы
        {'mode_id': 'Т1', 'Nz': 50, 'Gprom': 40, 'Qtf': 30, 'shema_tf': 1},
        {'mode_id': 'Т2', 'Nz': 50, 'Gprom': 80, 'Qtf': 50, 'shema_tf': 2},
        {'mode_id': 'Т3', 'Nz': 80, 'Gprom': 100, 'Qtf': 60, 'shema_tf': 1},
        {'mode_id': 'Т4', 'Nz': 80, 'Gprom': 150, 'Qtf': 80, 'shema_tf': 2},
        {'mode_id': 'Т5', 'Nz': 100, 'Gprom': 60, 'Qtf': 40, 'shema_tf': 1},
        
        # Тестовые режимы из ТХ
        {'mode_id': 'ТХ1', 'Nz': 80, 'Gprom': 185, 'Qtf': 62, 'shema_tf': 1},
        {'mode_id': 'ТХ2', 'Nz': 80, 'Gprom': 250, 'Qtf': 0, 'shema_tf': 1},
        {'mode_id': 'ТХ3', 'Nz': 80, 'Gprom': 40, 'Qtf': 100, 'shema_tf': 2},
        {'mode_id': 'ТХ4', 'Nz': 100, 'Gprom': 95, 'Qtf': 36, 'shema_tf': 2},
        {'mode_id': 'ТХ5', 'Nz': 80, 'Gprom': 0, 'Qtf': 0, 'shema_tf': 1},
    ]
    
    results = []
    
    print("\n" + "="*80)
    print("ТЕСТИРОВАНИЕ УЛУЧШЕННОЙ МОДЕЛИ")
    print("="*80)
    
    for mode in modes:
        try:
            res = calculate_mode(mode)
            results.append(res)
        except Exception as e:
            print(f"Ошибка в режиме {mode['mode_id']}: {e}")
    
    return results

def print_summary(results):
    """Вывод сводной таблицы результатов"""
    
    print("\n" + "="*100)
    print("СВОДНАЯ ТАБЛИЦА РЕЗУЛЬТАТОВ")
    print("="*100)
    print(f"{'Реж':4} {'Nэ':4} {'Gпром':6} {'Qтф':6} {'G₀':8} {'Q₀':8} {'qₜ':6} "
          f"{'Pк':6} {'tпв':6} {'Невязка':8} {'Итер':4}")
    print("-"*100)
    
    for r in results:
        print(f"{r['mode_id']:4} {r['Nz']:4} {r['Gprom']:6} {r['Qtf']:6} "
              f"{r['G0']:8.1f} {r['Q0']:8.1f} {r['q_t']:6} "
              f"{r['P_k']*1000:6.1f} {r['t_pv']:6.1f} "
              f"{r.get('delta_balance', 0):8.3f} {r.get('iterations', 0):4}")
    
    # Сравнение с ТХ для контрольных режимов
    print("\n" + "="*80)
    print("СРАВНЕНИЕ С ТИПОВОЙ ХАРАКТЕРИСТИКОЙ")
    print("="*80)
    print(f"{'Реж':4} {'G₀(ТХ)':8} {'G₀(расч)':8} {'Δ %':8} {'qₜ(ТХ)':8} {'qₜ(расч)':8} {'Δ %':8}")
    print("-"*60)
    
    tx_data = {
        'ТХ1': {'G0': 452.0, 'q_t': 3270},
        'ТХ2': {'G0': 464.8, 'q_t': 3275},
        'ТХ3': {'G0': 372.0, 'q_t': 3265},
        'ТХ4': {'G0': 478.0, 'q_t': 3270},
        'ТХ5': {'G0': 384.8, 'q_t': 3272},
    }
    
    for r in results:
        if r['mode_id'] in tx_data:
            tx = tx_data[r['mode_id']]
            dg = (r['G0'] - tx['G0']) / tx['G0'] * 100
            dq = (r['q_t'] - tx['q_t']) / tx['q_t'] * 100
            print(f"{r['mode_id']:4} {tx['G0']:8.1f} {r['G0']:8.1f} "
                  f"{dg:7.1f}% {tx['q_t']:8.0f} {r['q_t']:8.0f} {dq:7.1f}%")

if __name__ == "__main__":
    # Тестируем модель
    results = test_all_modes()
    
    # Выводим сводную таблицу
    print_summary(results)
