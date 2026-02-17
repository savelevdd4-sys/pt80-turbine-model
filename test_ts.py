from regeneration import ts

print("="*50)
print("ТЕСТИРОВАНИЕ ФУНКЦИИ ts")
print("="*50)

test_pressures = [0.003, 0.005, 0.01, 0.03, 0.06, 0.10, 0.15, 0.20, 0.50, 1.0, 2.0, 5.0, 13.0]

print(f"{'P, МПа':<10} {'ts, °C':<10}")
print("-"*20)

for P in test_pressures:
    t = ts(P)
    print(f"{P:<10.4f} {t:<10.1f}")