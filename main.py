"""
main.py - Основной модуль расчета турбины ПТ-80/100-130/13
С использованием скорректированных давлений из correct_pressures.py
"""

import numpy as np
from config import *
from steam_properties import ts, h_steam, h_water, h_steam_sat, h_wet_steam, h_water_temp
from cvad import calc_pressures_cvd, calc_power_cvd
from csnd import calc_pressures_csnd, calc_power_csnd
from cnd import calc_condenser
from regeneration import calc_regeneration

# Импортируем функцию для скорректированных давлений
try:
    from correct_pressures import calc_pressures_cvd_corrected
    USE_CORRECTED_PRESSURES = True
    print("✅ Используются скорректированные давления из correct_pressures.py")
except ImportError:
    USE_CORRECTED_PRESSURES = False
    print("⚠️ Файл correct_pressures.py не найден, используются стандартные формулы")

# ========== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==========

def print_separator(title=""):
    """Печать разделителя с заголовком"""
    print("\n" + "=" * 80)
    if title:
        print(f"{title:^80}")
        print("=" * 80)

def kgs_to_th(kg_s):
    """Перевод кг/с в т/ч"""
    return kg_s * 3600 / 1000

def th_to_kgs(t_h):
    """Перевод т/ч в кг/с"""
    return t_h * 1000 / 3600

# ========== РАСЧЕТ ТЕПЛОФИКАЦИИ ==========

def calc_teplofik(Qtf, shema_tf, P_vto, P_nto):
    """Расчет теплофикационной нагрузки"""
    Qtf_kW = Qtf * 1163
    
    if shema_tf == 1:
        # Одноступенчатый подогрев (только нижний отбор)
        r_nto = h_steam_sat(P_nto) - h_water(P_nto)
        G_nto_kg_s = Qtf_kW / r_nto if r_nto > 0 else 0
        G_nto = kgs_to_th(G_nto_kg_s)
        G_vto = 0
        K = K_odno
        print(f"  Одноступенчатый подогрев: Qtf={Qtf} Гкал/ч, r_nto={r_nto:.1f} кДж/кг")
    else:
        # Двухступенчатый подогрев
        r_nto = h_steam_sat(P_nto) - h_water(P_nto)
        r_vto = h_steam_sat(P_vto) - h_water(P_vto)
        if r_nto > 0 and r_vto > 0:
            G_nto_kg_s = 0.4 * Qtf_kW / r_nto
            G_vto_kg_s = 0.6 * Qtf_kW / r_vto
        else:
            G_nto_kg_s = G_vto_kg_s = 0
        G_nto = kgs_to_th(G_nto_kg_s)
        G_vto = kgs_to_th(G_vto_kg_s)
        K = K_dvuh
        print(f"  Двухступенчатый подогрев: Qtf={Qtf} Гкал/ч")
        print(f"    r_nto={r_nto:.1f} кДж/кг, r_vto={r_vto:.1f} кДж/кг")
    
    dN_tf = K * Qtf
    print(f"  Снижение мощности: ΔN_tf = {dN_tf:.2f} МВт")
    print(f"  G_vto = {G_vto:.2f} т/ч, G_nto = {G_nto:.2f} т/ч")
    
    return {'G_vto': G_vto, 'G_nto': G_nto, 'dN_tf': dN_tf, 'shema': shema_tf}

# ========== РАСЧЕТ НАЧАЛЬНОГО G₀ ==========

def calculate_initial_G0(Nz, Gprom, Qtf, shema_tf):
    """
    Улучшенный расчет начального G₀ на основе типовой характеристики
    """
    # Базовая формула для конденсационного режима (из ТХ)
    if Nz <= 80:
        G0_base = 6.6 + 3.72 * Nz
    else:
        G0_base = 6.6 + 3.72 * 80 + (Nz - 80) * 4.5
    
    # Поправка на производственный отбор
    if Gprom > 200:
        k_prom = 0.65
    elif Gprom > 150:
        k_prom = 0.58
    elif Gprom > 100:
        k_prom = 0.50
    elif Gprom > 50:
        k_prom = 0.45
    else:
        k_prom = 0.40
    
    # Поправка на теплофикацию
    if shema_tf == 2:
        k_tf = 0.38 if Qtf > 80 else 0.35 if Qtf > 50 else 0.32
    else:
        k_tf = 0.32 if Qtf > 80 else 0.28 if Qtf > 50 else 0.25
    
    dG_prom = Gprom * k_prom
    dG_tf = Qtf * k_tf
    G0 = G0_base + dG_prom + dG_tf
    
    print(f"\n📊 Составляющие G₀: баз={G0_base:.1f}, пром=+{dG_prom:.1f}, тф=+{dG_tf:.1f} → {G0:.1f}")
    return G0

# ========== ОСНОВНАЯ ФУНКЦИЯ РАСЧЕТА ==========

def calculate_mode(mode_data):
    """
    Основная функция расчета режима турбины
    
    Parameters:
    mode_data : dict - параметры режима (mode_id, Nz, Gprom, Qtf, shema_tf)
    
    Returns:
    dict - результаты расчета
    """
    mode_id = mode_data['mode_id']
    Nz = mode_data['Nz']
    Gprom = mode_data['Gprom']
    Qtf = mode_data['Qtf']
    shema_tf = mode_data['shema_tf']
    
    print_separator(f"РЕЖИМ {mode_id}: Nz={Nz} МВт, Gprom={Gprom} т/ч, Qtf={Qtf} Гкал/ч")
    
    # Начальное приближение G0
    G0 = calculate_initial_G0(Nz, Gprom, Qtf, shema_tf)
    
    # Начальные приближения расходов в отборы (из типовой характеристики)
    G1, G2, G3 = 15.2, 12.8, 20.3
    G4, G5, G6, G7 = 8.4, 9.6, 11.7, 9.1
    G_vto, G_nto = 0, 0
    
    history = []
    
    print(f"\n🔄 Начало итерационного расчета (макс. 10 итераций)")
    
    for iteration in range(10):
        print(f"\n{'='*80}")
        print(f"ИТЕРАЦИЯ {iteration+1}")
        print(f"{'='*80}")
        print(f"G0 = {G0:.1f} т/ч")
        
        # ===== РАСЧЕТ ЦВД =====
        if USE_CORRECTED_PRESSURES:
            # Используем скорректированные давления
            cvd_pressures = calc_pressures_cvd_corrected(G0, G1, G2, G3)
        else:
            # Используем стандартный расчет
            cvd_pressures = calc_pressures_cvd(G0, G1, G2, G3)
        
        # Сохраняем давления для регенерации
        cvd_pressures_result = cvd_pressures.copy()
        
        # Мощность ЦВД
        N_cvd = calc_power_cvd(G0, G1, G2, G3, cvd_pressures)
        
        # Энтальпия в промотборе (для ЦСНД)
        h_prom = h_steam(cvd_pressures['P_prom'], ts(cvd_pressures['P_prom']) + 10)
        
        # ===== РАСЧЕТ ТЕПЛОФИКАЦИИ =====
        if Qtf > 0:
            # Давления в теплофикационных отборах (из ТХ)
            P_vto_nom, P_nto_nom = 0.12, 0.09
            tf_results = calc_teplofik(Qtf, shema_tf, P_vto_nom, P_nto_nom)
            G_vto, G_nto = tf_results['G_vto'], tf_results['G_nto']
            dN_tf = tf_results['dN_tf']
        else:
            G_vto, G_nto = 0, 0
            dN_tf = 0
        
        # ===== РАСЧЕТ ЦСНД =====
        csnd_pressures = calc_pressures_csnd(
            cvd_pressures['G_cvd_out'], 
            Gprom, 
            G_vto, 
            G_nto,
            G4, G5, G6, G7, 
            cvd_pressures['P_prom']
        )
        
        # Добавляем давления ПНД (из типовой характеристики)
        csnd_pressures['P4'] = 0.658  # ПНД-4
        csnd_pressures['P5'] = 0.259  # ПНД-3
        csnd_pressures['P6'] = 0.098  # ПНД-2
        csnd_pressures['P7'] = 0.049  # ПНД-1
        
        # Мощность ЦСНД
        N_csnd = calc_power_csnd(
            cvd_pressures['G_cvd_out'], 
            Gprom, 
            G_vto, 
            G_nto,
            G4, G5, G6, G7, 
            csnd_pressures, 
            h_prom
        )
        
        # ===== РАСЧЕТ КОНДЕНСАТОРА =====
        # Энтальпия на входе в конденсатор
        h_k = h_wet_steam(csnd_pressures['P_k'], 0.9)
        cond_results = calc_condenser(csnd_pressures['G_k'], h_k, W_nom, tw1_nom)
        
        # ===== РАСЧЕТ РЕГЕНЕРАЦИИ =====
        # Расход основного конденсата (начальное приближение)
        G_ok = max(50, G0 - G1 - G2 - G3 - G4 - G5 - G6 - G7 - Gprom - G_vto - G_nto)
        
        # Температура конденсата (приближенно)
        t_k = cond_results['tsat'] + 5
        
        # Возврат конденсата от потребителей
        G_return = Gprom * beta_vozvrat
        
        # Расчет регенерации
        reg_results = calc_regeneration(
            cvd_pressures, 
            csnd_pressures, 
            G_ok, 
            t_k,
            G_return, 
            t_vozvrat
        )
        
        # Обновляем расходы из регенерации
        G1 = reg_results.get('G1', G1)
        G2 = reg_results.get('G2', G2)
        G3 = reg_results.get('G3', G3)
        G4 = reg_results.get('G4', G4)
        G5 = reg_results.get('G5', G5)
        G6 = reg_results.get('G6', G6)
        G7 = reg_results.get('G7', G7)
        
        # ===== МОЩНОСТЬ И БАЛАНС =====
        N_el_calc = (N_cvd + N_csnd) * etam * etag_nom
        
        # Сумма отборов
        G_otbory = G1 + G2 + G3 + G4 + G5 + G6 + G7 + Gprom + G_vto + G_nto
        G_cond = csnd_pressures.get('G_k', G0 - G_otbory)
        delta_balance = G0 - (G_otbory + G_cond)
        
        # Сохраняем историю
        history.append({
            'iter': iteration + 1,
            'G0': G0,
            'N_el': N_el_calc,
            'delta': delta_balance,
            'P_k': cond_results['P_k'] * 1000
        })
        
        print(f"\n📊 РЕЗУЛЬТАТЫ ИТЕРАЦИИ {iteration+1}:")
        print(f"  N_cvd = {N_cvd:.2f} МВт")
        print(f"  N_csnd = {N_csnd:.2f} МВт")
        print(f"  N_el = {N_el_calc:.2f} МВт (цель {Nz} МВт)")
        print(f"  G_cond = {G_cond:.1f} т/ч")
        print(f"  P_k = {cond_results['P_k']*1000:.1f} кПа")
        print(f"  Сумма отборов = {G_otbory:.1f} т/ч")
        print(f"  Невязка баланса = {delta_balance:.4f} т/ч")
        
        # Проверка сходимости
        power_error = abs(N_el_calc - Nz)
        balance_error = abs(delta_balance)
        
        if power_error < 0.5 and balance_error < 1.0:
            print(f"\n✅ СХОДИМОСТЬ ДОСТИГНУТА на итерации {iteration+1}!")
            print(f"   Погрешность по мощности: {power_error:.2f} МВт")
            print(f"   Невязка баланса: {balance_error:.3f} т/ч")
            break
        else:
            # Коррекция G0 для следующей итерации
            if power_error > 0.5:
                G0_new = G0 * (Nz / N_el_calc)
                # Ограничиваем изменение
                G0 = max(G0 * 0.8, min(G0 * 1.2, G0_new))
                print(f"  Коррекция G0: {G0:.1f} → {G0:.1f} т/ч")
    
    # ===== ИТОГОВЫЙ РАСЧЕТ =====
    print(f"\n{'='*80}")
    print("ИТОГОВЫЕ ПАРАМЕТРЫ РЕЖИМА")
    print(f"{'='*80}")
    
    # Энергетические показатели
    h0 = h_steam(P0, t0)
    h_pv = h_water_temp(reg_results.get('t_pv', 249))
    Q0_kW = th_to_kgs(G0) * (h0 - h_pv)
    Q0_Gcal = Q0_kW / 1163
    q_t = Q0_kW / (Nz * 1000) * 3600 / 4.19
    
    # КПД брутто
    eta_brut = Nz * 1000 / Q0_kW * 100 if Q0_kW > 0 else 0
    
    # Формирование результатов
    results = {
        # Идентификация режима
        'mode_id': mode_id,
        'Nz': Nz,
        'Gprom': Gprom,
        'Qtf': Qtf,
        'shema_tf': shema_tf,
        
        # Основные показатели
        'G0': round(G0, 1),
        'Q0': round(Q0_Gcal, 1),
        'q_t': round(q_t, 0),
        'eta_brut': round(eta_brut, 1),
        
        # Давления в отборах
        'P1': round(cvd_pressures_result.get('P1', 4.12), 3),
        'P2': round(cvd_pressures_result.get('P2', 2.72), 3),
        'P3': round(cvd_pressures_result.get('P3', 1.30), 3),
        'P_prom': round(cvd_pressures_result.get('P_prom', 1.30), 3),
        'P_vto': round(csnd_pressures.get('P_vto', 0.12), 3),
        'P_nto': round(csnd_pressures.get('P_nto', 0.09), 3),
        'P_k': round(cond_results['P_k'], 4),
        'P4': 0.658,
        'P5': 0.259,
        'P6': 0.098,
        'P7': 0.049,
        
        # Температуры
        't_pv': round(reg_results.get('t_pv', 249), 1),
        't_ok': round(reg_results.get('t_ok', 31), 1),
        
        # Расходы в отборы
        'G1': round(G1, 2),
        'G2': round(G2, 2),
        'G3': round(G3, 2),
        'G4': round(G4, 2),
        'G5': round(G5, 2),
        'G6': round(G6, 2),
        'G7': round(G7, 2),
        'G_steam_d': round(reg_results.get('G_steam_d', 0), 2),
        'G_vto': round(G_vto, 2),
        'G_nto': round(G_nto, 2),
        'G_cond': round(G_cond, 1),
        'G_pv': round(reg_results.get('G_pv', G0), 1),
        
        # Мощности
        'N_cvd': round(N_cvd, 2),
        'N_csnd': round(N_csnd, 2),
        'N_el_calc': round(N_el_calc, 2),
        
        # Баланс и сходимость
        'delta_balance': round(delta_balance, 3),
        'iterations': len(history),
        'history': history
    }
    
    # Вывод итоговой таблицы
    print(f"\n📋 СВОДКА РЕЗУЛЬТАТОВ:")
    print(f"  G₀ = {results['G0']} т/ч")
    print(f"  Q₀ = {results['Q0']} Гкал/ч")
    print(f"  qₜ = {results['q_t']} ккал/кВт·ч")
    print(f"  КПД брутто = {results['eta_brut']:.1f}%")
    print(f"  Pк = {results['P_k']*1000:.1f} кПа")
    print(f"  tпв = {results['t_pv']}°C")
    print(f"  tок = {results['t_ok']}°C")
    
    return results

# ========== ТЕСТИРОВАНИЕ ==========

def test_all_modes():
    """Тестирование всех режимов из типовой характеристики"""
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
        
        # Режимы из ТХ
        {'mode_id': 'ТХ1', 'Nz': 80, 'Gprom': 185, 'Qtf': 62, 'shema_tf': 1},
        {'mode_id': 'ТХ2', 'Nz': 80, 'Gprom': 250, 'Qtf': 0, 'shema_tf': 1},
        {'mode_id': 'ТХ3', 'Nz': 80, 'Gprom': 40, 'Qtf': 100, 'shema_tf': 2},
        {'mode_id': 'ТХ4', 'Nz': 100, 'Gprom': 95, 'Qtf': 36, 'shema_tf': 2},
        {'mode_id': 'ТХ5', 'Nz': 80, 'Gprom': 0, 'Qtf': 0, 'shema_tf': 1},
    ]
    
    results = []
    print("\n" + "="*100)
    print("ТЕСТИРОВАНИЕ МОДЕЛИ НА ВСЕХ РЕЖИМАХ")
    print("="*100)
    
    for mode in modes:
        try:
            print(f"\n{'-'*80}")
            res = calculate_mode(mode)
            results.append(res)
        except Exception as e:
            print(f"❌ Ошибка в режиме {mode['mode_id']}: {e}")
            import traceback
            traceback.print_exc()
    
    return results

def print_summary(results):
    """Печать сводной таблицы результатов"""
    print("\n" + "="*120)
    print("СВОДНАЯ ТАБЛИЦА РЕЗУЛЬТАТОВ")
    print("="*120)
    print(f"{'Реж':4} {'Nэ':4} {'Gпром':6} {'Qтф':6} {'G₀':8} {'Q₀':8} {'qₜ':6} "
          f"{'P1':6} {'P2':6} {'P3':6} {'Pк':6} {'tпв':6} {'Невязка':8} {'Итер':4}")
    print("-"*120)
    
    for r in results:
        print(f"{r['mode_id']:4} {r['Nz']:4} {r['Gprom']:6} {r['Qtf']:6} "
              f"{r['G0']:8.1f} {r['Q0']:8.1f} {r['q_t']:6} "
              f"{r['P1']:6.2f} {r['P2']:6.2f} {r['P3']:6.2f} "
              f"{r['P_k']*1000:6.1f} {r['t_pv']:6.1f} "
              f"{r.get('delta_balance', 0):8.3f} {r.get('iterations', 0):4}")

def quick_test():
    """Быстрый тест для одного режима"""
    print("\n" + "="*80)
    print("БЫСТРЫЙ ТЕСТ - КОНДЕНСАЦИОННЫЙ РЕЖИМ 80 МВт")
    print("="*80)
    
    mode = {'mode_id': 'ТЕСТ', 'Nz': 80, 'Gprom': 0, 'Qtf': 0, 'shema_tf': 1}
    results = calculate_mode(mode)
    
    print("\n" + "="*80)
    print("РЕЗУЛЬТАТЫ ТЕСТА")
    print("="*80)
    print(f"G0 = {results['G0']:.1f} т/ч")
    print(f"P1 = {results['P1']:.3f} МПа")
    print(f"P2 = {results['P2']:.3f} МПа")
    print(f"P3 = {results['P3']:.3f} МПа")
    print(f"P_prom = {results['P_prom']:.3f} МПа")
    print(f"P_k = {results['P_k']*1000:.1f} кПа")
    print(f"t_pv = {results['t_pv']:.1f} °C")
    print(f"N_cvd = {results['N_cvd']:.2f} МВт")
    print(f"N_csnd = {results['N_csnd']:.2f} МВт")
    print(f"N_el = {results['N_el_calc']:.2f} МВт")
    
    return results

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '--test-all':
        # Тестирование всех режимов
        results = test_all_modes()
        print_summary(results)
    else:
        # Быстрый тест
        quick_test()