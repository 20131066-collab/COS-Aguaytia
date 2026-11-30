"""
Armonización temporal del COS (0-30 cm) al año 2013 con RothC
(método 1 del tutorial TEE/SoilR: arcilla + aportes de C + clima mensual).

Entradas : ROTHLISTO-1.csv (suelos, aportes anuales)  y  ROTHLISTO-2.csv (clima)
Salida   : COS_armonizado_2013.csv
"""
import numpy as np
import pandas as pd
from scipy.linalg import expm

# ------------------------- PARÁMETROS -------------------------
RUTA_SUELO = "ROTHLISTO-1.csv"
RUTA_CLIMA = "ROTHLISTO-2.csv"
TARGET     = 2013
PE         = 0.75   # factor Epan -> ET potencial (RothC usa 0.75 para evaporación de tanque).
                    # Pon 1.0 si tu Epan ya es ET potencial.
COVER      = 0.6    # factor de cobertura vegetal RothC (suelo cubierto). 1.0 si suelo desnudo.
DR         = 1.44   # DPM/RPM para cultivos/pastos (el tutorial también usa 1.44 en el ej. 2)
K_RATES    = np.array([10.0, 0.3, 0.66, 0.02])   # DPM, RPM, BIO, HUM (1/año)

# ------------------------- FUNCIONES -------------------------
def f_T(temp):
    t = np.asarray(temp, float)
    return np.where(t >= -5, 47.91 / (1 + np.exp(106.06 / (t + 18.27))), 0.0)

def f_W(P, E, clay, thick, pE=PE, bare=False, cover=COVER):
    M = np.asarray(P, float) - np.asarray(E, float) * pE
    smax = -(20 + 1.3 * clay - 0.01 * clay**2) * (thick / 23)
    if bare:
        smax /= 1.8
    smin = 0.444 * smax
    acc, out = 0.0, np.zeros(12)
    for rep in range(3):                      # estabiliza el ciclo anual
        for i in range(12):
            acc = acc + M[i]
            acc = 0.0 if acc > 0 else max(acc, smax)
            if rep == 2:
                out[i] = 1.0 if acc > smin else 0.2 + 0.8 * (smax - acc) / (smax - smin)
    return out * (1.0 if bare else cover)

def aug_month(xi_m, clay, Cin, dt):
    """Matriz aumentada [A b; 0 0] -> expm(M*dt)."""
    x = 1.67 * (1.85 + 1.60 * np.exp(-0.0786 * clay))
    Tm = np.zeros((4, 4)); Tm[2, :] = 0.46 / (x + 1); Tm[3, :] = 0.54 / (x + 1)
    A = (Tm - np.eye(4)) @ np.diag(K_RATES * xi_m)
    b = Cin * np.array([DR / (1 + DR), 1 / (1 + DR), 0, 0])
    M = np.zeros((5, 5)); M[:4, :4] = A; M[:4, 4] = b
    return expm(M * dt)

def year_map(xi, clay, Cin):
    P = np.eye(5)
    for m in range(12):
        P = aug_month(xi[m], clay, Cin, 1/12) @ P
    return P

def harmonize_site(soc, year_meas, clay, thick, cin_by_year, clim, target=TARGET):
    """
    soc          : COS medido (Mg C/ha, 0-30 cm)
    cin_by_year  : dict {año: aportes de C Mg/ha/año}
    clim         : dict con arrays de 12 meses: P, T, E
    """
    xi = f_T(clim["T"]) * f_W(clim["P"], clim["E"], clay, thick)

    # Estado estacionario con el aporte medio (equivale al spin-up de 500 años)
    cin_mean = float(np.mean(list(cin_by_year.values())))
    P0 = year_map(xi, clay, cin_mean)
    Css = np.linalg.solve(P0[:4, :4] - np.eye(4), -P0[:4, 4])

    iom = 0.049 * soc**1.139                  # Falloon et al. 1998
    labile = soc - iom
    if labile <= 0:
        return dict(SOC_target=np.nan, IOM=iom)
    C = Css / Css.sum() * labile              # pools iniciales (DPM,RPM,BIO,HUM)

    # Años sin dato de aporte (p. ej. antes de la fecha de medición) -> aporte medio
    cin = lambda y: cin_by_year.get(y, cin_mean)

    pools_ini = np.append(C, 1.0)

    def simular(y_ini, y_fin):
        """Simula hacia adelante (aportes de y_ini+1 .. y_fin) y devuelve pools."""
        v = pools_ini.copy()
        for y in range(y_ini + 1, y_fin + 1):
            v = year_map(xi, clay, cin(y)) @ v
        return v[:4]

    if target == year_meas:
        pools = C
    elif target > year_meas:
        # Medición ANTERIOR al target: se simula hacia adelante desde la medición.
        pools = simular(year_meas, target)
    else:
        # Medición POSTERIOR al target: integrar hacia atrás es inestable (los pools
        # rápidos explotan). Se simula hacia adelante desde el target y se resta el
        # cambio modelado:  SOC_target = SOC_medido - (SOC_sim(medición) - SOC_sim(target))
        sim = simular(target, year_meas)
        delta = (sim.sum() + iom) - soc
        soc_target = soc - delta
        pools = C * (soc_target - iom) / labile   # pools escalados (aprox.)
    return dict(SOC_target=pools.sum() + iom, IOM=iom,
                DPM=pools[0], RPM=pools[1], BIO=pools[2], HUM=pools[3])

# ------------------------- DATOS -------------------------
suelo = pd.read_csv(RUTA_SUELO, sep=";", encoding="utf-8-sig")
clima = pd.read_csv(RUTA_CLIMA, sep=";", encoding="utf-8-sig")
clima = clima.drop_duplicates("id").set_index("id")

filas = []
for sid, g in suelo.groupby("id", sort=False):
    g = g.sort_values("year_model")
    r = g.iloc[0]
    c = clima.loc[sid]
    clim = dict(
        P=c[[f"P_{m:02d}" for m in range(1, 13)]].astype(float).values,
        T=c[[f"T_{m:02d}" for m in range(1, 13)]].astype(float).values,
        E=c[[f"Epan_{m:02d}" for m in range(1, 13)]].astype(float).values,
    )
    cin = dict(zip(g["year_model"].astype(int), g["Cinputs_MgC_ha_yr"].astype(float)))
    res = harmonize_site(r["Stock_0_30_MgC_ha"], int(r["date"]),
                         r["clay_0_30_percent"], r["soil_depth_cm"], cin, clim)
    filas.append(dict(id=sid, año_medicion=int(r["date"]),
                      SOC_medido=r["Stock_0_30_MgC_ha"], **res))

out = pd.DataFrame(filas)
out = out.rename(columns={"SOC_target": f"SOC_{TARGET}"})
out["dSOC"] = out[f"SOC_{TARGET}"] - out["SOC_medido"]
out["dSOC_pct"] = 100 * out["dSOC"] / out["SOC_medido"]
out.to_csv("COS_armonizado_2013.csv", index=False)
print(out[["id", "año_medicion", "SOC_medido", f"SOC_{TARGET}", "dSOC", "dSOC_pct"]]
      .round(2).to_string(index=False))
