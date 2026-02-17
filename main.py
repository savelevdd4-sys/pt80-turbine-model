"""
main.py - ГЛАВНЫЙ МОДУЛЬ
Цифровая модель турбины ПТ-80/100-130/13
Исправленная версия
"""

import numpy as np
import pandas as pd
from datetime import datetime

# Импорт всех модулей
from config import *
from steam_properties import ts, h_steam, h_water, h_steam_sat, h_wet_steam, h_water_temp
from cvad import calc_pressures_cvd, calc_power_cvd
from csnd import calc_pressures_csnd, calc_power_csnd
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

# ========== РАСЧЕТ ОДНОГО РЕЖИМА ==========

def calculate_mode(mode_data):
    """
    Расчет одного режима работы турбины
    
    Parameters:
    mode_data : dict - данные режима
    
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
    if Nz <= 80:
        G0 = 6.6 + 3.72 * Nz  # упрощенная формула из ТХ
    else:
        G0 = 6.6 + 3.72 * 80 + (Nz - 80) * 4.5  # экстраполяция
    
    # Начальные приближения расходов в отборы
    G1 = G2 = G3 = 0
    G4 = G5 = G6 = G7 = 0
    G_vto = G_nto = 0
    
    # Итерационный расчет
    for iteration in range(10):
        print(f"\n--- Итерация {iteration+1} ---")
        print(f"G0 = {G0:.1f} т/ч")
        
        # 1. Расчет теплофикации (с номинальными давлениями)
        tf_results = calc_teplofik(Qtf, shema_tf, 0.12, 0.09)
        G_vto = tf_results['G_vto']
        G_nto = tf_results['G_nto']
        
        # 2. Расчет ЦВД
        cvd_pressures = calc_pressures_cvd(G0, G1, G2, G3)
        N_cvd = calc_power_cvd(G0, G1, G2, G3, cvd_pressures)
        
        # Для упрощения используем приближенную энтальпию промотбора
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
        # Энтальпия на входе в конденсатор (приближенно)
        h_k = 2350  # кДж/кг
        cond_results = calc_condenser(csnd_pressures['G_k'], h_k, W_nom, tw1_nom)
        
        # 5. Расчет регенерации
        G_ok = G0  # упрощение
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
        
        # 6. Расчет мощности (упрощенно)
        # Принимаем, что ЦСНД дает примерно 20-30% от мощности ЦВД
        N_csnd_approx = N_cvd * 0.3
        N_el_calc = (N_cvd + N_csnd_approx) * etam * etag_nom
        
        print(f"  N_cvd = {N_cvd:.2f} МВт")
        print(f"  N_el_calc = {N_el_calc:.2f} МВт")
        print(f"  P_k = {cond_results['P_k']:.4f} МПа")
        print(f"  t_ok = {reg_results.get('t_ok', 0):.1f}°C")
        print(f"  t_pv = {reg_results.get('t_pv', 0):.1f}°C")
        
        # Проверка сходимости
        if abs(N_el_calc - Nz) < 1.0:
            print(f"  ✅ Сходимость достигнута!")
            break
        else:
            # Корректировка G0
            G0 = G0 * (Nz / N_el_calc)
            print(f"  Новая G0 = {G0:.1f} т/ч")
    
    # Расчет полного расхода тепла
    h0 = h_steam(P0, t0)
    h_pv = h_water_temp(reg_results.get('t_pv', 160))
    Q0_kW = th_to_kgs(G0) * (h0 - h_pv)  # кВт
    Q0_Gcal = Q0_kW / 1163  # перевод в Гкал/ч
    
    # Удельный расход тепла
    q_t = Q0_kW / (Nz * 1000) * 3600  # кДж/кВт·ч
    q_t_kcal = q_t / 4.19  # перевод в ккал/кВт·ч
    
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
        'G1': round(reg_results.get('G1', 0), 2),
        'G2': round(reg_results.get('G2', 0), 2),
        'G3': round(reg_results.get('G3', 0), 2),
        'G4': round(reg_results.get('G4', 0), 2),
        'G5': round(reg_results.get('G5', 0), 2),
        'G6': round(reg_results.get('G6', 0), 2),
        'G7': round(reg_results.get('G7', 0), 2),
        'G_steam_d': round(reg_results.get('G_steam_d', 0), 2),
        'N_cvd': round(N_cvd, 2)
    }
    
    return results

# ========== РАСЧЕТ ВСЕХ РЕЖИМОВ ==========

def calculate_all_modes():
    """Расчет всех 8 режимов из кейса"""
    
    # Данные 8 режимов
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
    ]
    
    all_results = []
    
    print_separator("РАСЧЕТ ВСЕХ 8 РЕЖИМОВ ТУРБИНЫ ПТ-80/100-130/13")
    print(f"Дата и время расчета: {datetime.now().strftime('%d.%m.%Y %H:%M')}")
    
    for mode in modes:
        try:
            print(f"\n{'='*70}")
            print(f"РЕЖИМ {mode['mode_id']}")
            print(f"{'='*70}")
            
            results = calculate_mode(mode)
            all_results.append(results)
            
            print(f"\n✅ Режим {mode['mode_id']} рассчитан успешно")
            
        except Exception as e:
            print(f"\n❌ Ошибка в режиме {mode['mode_id']}: {e}")
            import traceback
            traceback.print_exc()
    
    return all_results

# ========== ВЫВОД РЕЗУЛЬТАТОВ ==========

def print_results_table(results):
    """Вывод таблицы результатов"""
    
    if not results:
        print("\n❌ Нет результатов для вывода")
        return
    
    print_separator("ИТОГОВАЯ ТАБЛИЦА РЕЗУЛЬТАТОВ")
    
    # Заголовок таблицы
    print("\n" + "─" * 110)
    print(f"{'Реж':4} {'Nэ':6} {'Gпром':7} {'Qтф':7} {'G0':8} {'Q0':8} {'qт':7} "
          f"{'Pпром':7} {'Pвто':7} {'Pнто':7} {'Pк':7} {'tпв':6} {'tок':6}")
    print("─" * 110)
    
    for r in results:
        print(f"{r['mode_id']:4} {r['Nz']:6.0f} {r['Gprom']:7.0f} {r['Qtf']:7.0f} "
              f"{r['G0']:8.1f} {r['Q0']:8.1f} {r['q_t']:7.0f} "
              f"{r['P_prom']:7.3f} {r['P_vto']:7.3f} {r['P_nto']:7.3f} "
              f"{r['P_k']*1000:7.1f} {r['t_pv']:6.1f} {r['t_ok']:6.1f}")
    
    print("─" * 110)
    print("\nПримечание: Pк в кПа, остальные давления в МПа")
    
    # Дополнительная таблица с расходами в отборы
    print_separator("РАСХОДЫ ПАРА В ОТБОРЫ (т/ч)")
    print("\n" + "─" * 70)
    print(f"{'Реж':4} {'G1(ПВД7)':9} {'G2(ПВД6)':9} {'G3(ПВД5)':9} "
          f"{'G4(ПНД4)':9} {'G5(ПНД3)':9} {'G6(ПНД2)':9} {'G7(ПНД1)':9}")
    print("─" * 70)
    
    for r in results:
        print(f"{r['mode_id']:4} {r['G1']:9.2f} {r['G2']:9.2f} {r['G3']:9.2f} "
              f"{r['G4']:9.2f} {r['G5']:9.2f} {r['G6']:9.2f} {r['G7']:9.2f}")

# ========== СОХРАНЕНИЕ В CSV ==========

def save_to_csv(results, filename="results.csv"):
    """Сохранение результатов в CSV файл"""
    
    if not results:
        print("\n❌ Нет результатов для сохранения")
        return
    
    df = pd.DataFrame(results)
    df.to_csv(filename, index=False, encoding='utf-8')
    print(f"\n✅ Результаты сохранены в файл: {filename}")

# ========== ГЛАВНАЯ ФУНКЦИЯ ==========

def main():
    """Главная функция программы"""
    
    print_separator("ЦИФРОВАЯ МОДЕЛЬ ТУРБИНЫ ПТ-80/100-130/13")
    print("Разработка для кейса по теплоэнергетике")
    print("Основано на Типовой характеристике ТХ 34-70-010-85")
    
    # Расчет всех режимов
    results = calculate_all_modes()
    
    # Вывод результатов
    if results:
        print_results_table(results)
        save_to_csv(results)
        
        print_separator("РАСЧЕТ ЗАВЕРШЕН")
        print(f"✅ Успешно рассчитано {len(results)} режимов")
    else:
        print("\n❌ Не удалось рассчитать ни одного режима")

if __name__ == "__main__":
    main()