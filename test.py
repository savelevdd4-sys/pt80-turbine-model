from steam_properties import ts

test_pressures = [4.12, 2.72, 1.30, 0.658, 0.259, 0.098, 0.049]
print("P (МПа) | ts (°C)")
print("-" * 20)
for P in test_pressures:
    print(f"{P:.3f}  | {ts(P):.1f}")
