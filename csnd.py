import numpy as np
from steam_properties import ts, h_steam, h_wet_steam
from config import k_csnd, eta_oi_csnd  # Импортируем из config

def calc_pressures_csnd(G_in, G_prom, G_vto, G_nto, G4, G5, G6, G7, P_prom):
    """
    Расчет давлений в отборах ЦСНД
    """
    print(f"\n--- Расчет ЦСНД ---")
    
    G_pnd_sum = G4 + G5 + G6 + G7
    
    # ВТО
    G_ots5 = max(10.0, G_in - G_prom - G_pnd_sum)
    under_root = P_prom**2 - k_csnd[0] * G_ots5**2
    P_vto = np.sqrt(max(0.01, under_root))
    P_vto = max(0.1, min(0.25, P_vto))
    
    # НТО
    G_ots6 = max(10.0, G_ots5 - G_vto)
    under_root = P_vto**2 - k_csnd[1] * G_ots6**2
    P_nto = np.sqrt(max(0.005, under_root))
    P_nto = max(0.05, min(0.15, P_nto))
    
    # Конденсатор
    G_ots7 = max(10.0, G_ots6 - G_nto)
    under_root = P_nto**2 - k_csnd[2] * G_ots7**2
    P_k = np.sqrt(max(0.001, under_root))
    P_k = max(0.003, min(0.006, P_k))
    
    print(f"P_vto={P_vto:.3f}, P_nto={P_nto:.3f}, P_k={P_k:.4f}")
    
    return {
        'P_vto': P_vto,
        'P_nto': P_nto,
        'P_k': P_k,
        'G_k': G_ots7
    }

def calc_power_csnd(G_in, G_prom, G_vto, G_nto, G4, G5, G6, G7, pressures, h_prom):
    """
    Расчет мощности ЦСНД
    """
    h_in = h_prom
    h_vto = h_steam(pressures['P_vto'], ts(pressures['P_vto']) + 5)  # уменьшен перегрев
    h_nto = h_steam(pressures['P_nto'], ts(pressures['P_nto']) + 3)  # уменьшен перегрев
    h_k = h_wet_steam(pressures['P_k'], 0.9)
    
    kgs = 1000 / 3600
    G_pnd_sum = G4 + G5 + G6 + G7
    
    G5_ots = max(0, G_in - G_prom - G_pnd_sum)
    G6_ots = max(0, G5_ots - G_vto)
    G7_ots = max(0, G6_ots - G_nto)
    
    N5 = G5_ots * kgs * (h_in - h_vto) * eta_oi_csnd[0] / 1000
    N6 = G6_ots * kgs * (h_vto - h_nto) * eta_oi_csnd[1] / 1000
    N7 = G7_ots * kgs * (h_nto - h_k) * eta_oi_csnd[2] / 1000
    
    return N5 + N6 + N7