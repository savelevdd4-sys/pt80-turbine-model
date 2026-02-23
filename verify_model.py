"""
verify_model.py - Проверка математической модели ПТ-80
"""

import pandas as pd
from main import calculate_mode

# Тестовые режимы из типовой характеристики
test_modes = [
    # Режим 1: 80 МВт, промотбор 185 т/ч, теплофикация 62 Гкал/ч
    {'mode_id': 'ТХ1', 'Nz': 80, 'Gprom': 185, 'Qtf': 62, 'shema_tf': 1},
    # Режим 2: 80 МВт, промотбор 250 т/ч, без теплофикации
    {'mode_id': 'ТХ2', 'Nz': 80, 'Gprom': 250, 'Qtf': 0, 'shema_tf': 1},
    # Режим 3: 80 МВт, промотбор 40 т/ч, теплофикация 100 Гкал/ч
    {'mode_id': 'ТХ3', 'Nz': 80, 'Gprom': 40, 'Qtf': 100, 'shema_tf': 2},
    # Режим 4: 100 МВт, промотбор 95 т/ч, теплофикация 36 Гкал/ч
    {'mode_id': 'ТХ4', 'Nz': 100, 'Gprom': 95, 'Qtf': 36, 'shema_tf': 2},
    # Режим 5: 80 МВт, конденсационный
    {'mode_id': 'ТХ5', 'Nz': 80, 'Gprom': 0, 'Qtf': 0, 'shema_tf': 1},
]

print("="*60)
print("ПРОВЕРКА МОДЕЛИ ПО ТИПОВОЙ ХАРАКТЕРИСТИКЕ")
print("="*60)

for mode in test_modes:
    print(f"\n--- Режим {mode['mode_id']} ---")
    print(f"Nэ = {mode['Nz']} МВт, Gпром = {mode['Gprom']} т/ч, Qтф = {mode['Qtf']} Гкал/ч")
    
    try:
        res = calculate_mode(mode)
        
        print(f"\nРезультаты расчёта:")
        print(f"G₀ = {res['G0']:.1f} т/ч")
        print(f"Q₀ = {res['Q0']:.1f} Гкал/ч")
        print(f"qₜ = {res['q_t']:.0f} ккал/кВт·ч")
        print(f"Pпром = {res['P_prom']:.3f} МПа")
        print(f"Pк = {res['P_k']*1000:.1f} кПа")
        
    except Exception as e:
        print(f"Ошибка: {e}")

print("\n" + "="*60)
print("ПРОВЕРКА ЗАВЕРШЕНА")
print("="*60)
