"""Análisis de verificación de limpieza ETL."""
import pandas as pd
from pathlib import Path

CLEANED = Path("src/Config/Files/Cleaned")
SEP = "=" * 65

print("Cargando archivos limpios...")
actor = pd.read_excel(CLEANED / "Actor_vial_limpio.xlsx")
print("  Actor Vial cargado")
sini = pd.read_excel(CLEANED / "Siniestros_limpio.xlsx")
print("  Siniestros cargado")
vehi = pd.read_excel(CLEANED / "Vehiculos_limpio.xlsx")
print("  Vehiculos cargado")

datasets = {"Actor Vial": actor, "Siniestros": sini, "Vehiculos": vehi}

# ── 1. Dimensiones y nulos globales ──
print(f"\n{SEP}")
print("1. DIMENSIONES Y NULOS GLOBALES")
print(SEP)
for name, df in datasets.items():
    total_nulos = df.isna().sum().sum()
    print(f"  {name:15s}: {df.shape[0]:>8,} filas x {df.shape[1]:>3} cols | Nulos totales: {total_nulos:,}")

# ── 2. Verificar columnas eliminadas ──
print(f"\n{SEP}")
print("2. COLUMNAS QUE NO DEBEN EXISTIR")
print(SEP)
checks = {
    "Actor Vial": (["Muerte_Posterior", "Fecha_CambioGravedad", "Tipo_SITP"], actor),
    "Siniestros": (["Longitud", "Latitud"], sini),
    "Vehiculos":  (["Tipo_SITP", "Modalidad"], vehi),
}
all_ok = True
for name, (cols, df) in checks.items():
    found = [c for c in cols if c in df.columns]
    if found:
        print(f"  FALLO {name}: columnas presentes que deberian haberse eliminado: {found}")
        all_ok = False
    else:
        print(f"  OK    {name}: {cols} eliminadas correctamente")
if all_ok:
    print("  >>> Todas las columnas innecesarias fueron eliminadas")

# ── 3. Verificar columnas Con_* sin nulos ──
print(f"\n{SEP}")
print("3. COLUMNAS Con_* (deben tener valor, sin nulos ni vacios)")
print(SEP)
for name, df in datasets.items():
    con_cols = [c for c in df.columns if c.startswith("Con_")]
    if not con_cols:
        print(f"  {name}: sin columnas Con_*")
        continue
    nulos = df[con_cols].isna().sum()
    nulos_total = nulos.sum()
    vacios = 0
    for c in con_cols:
        if df[c].dtype == object:
            vacios += ((df[c] == "") | (df[c] == " ")).sum()
    print(f"  {name}: {len(con_cols)} cols Con_* | Nulos: {nulos_total} | Vacios/espacios: {vacios}")
    if nulos_total == 0 and vacios == 0:
        print("           >>> OK - todas limpias")
    else:
        for c in con_cols:
            n = nulos[c]
            if n > 0:
                print(f"           FALLO {c}: {n} nulos")

# ── 4. Actor Vial: Edad, Sexo, Codigo_Vehiculo ──
print(f"\n{SEP}")
print("4. ACTOR VIAL - Edad, Sexo, Codigo_Vehiculo")
print(SEP)
edad_nulos = actor["Edad"].isna().sum()
sexo_nulos = actor["Sexo"].isna().sum()
cod_nulos = actor["Codigo_Vehiculo"].isna().sum()
edad_noid = (actor["Edad"] == "No Identificado").sum()
sexo_noid = (actor["Sexo"] == "No Identificado").sum()
cod_sinc = (actor["Codigo_Vehiculo"] == "Sin Código").sum()
print(f"  Edad nulos:              {edad_nulos}")
print(f"  Sexo nulos:              {sexo_nulos}")
print(f"  Codigo_Vehiculo nulos:   {cod_nulos}")
print(f"  Edad 'No Identificado':  {edad_noid}")
print(f"  Sexo 'No Identificado':  {sexo_noid}")
print(f"  Cod. 'Sin Codigo':       {cod_sinc}")
if edad_nulos == 0 and sexo_nulos == 0 and cod_nulos == 0:
    print("  >>> OK - sin nulos en Edad, Sexo, Codigo_Vehiculo")

# ── 5. Actor Vial: Gravedad coherencia MUERTO ──
print(f"\n{SEP}")
print("5. ACTOR VIAL - Gravedad (coherencia MUERTO)")
print(SEP)
grav_trad_nulos = actor["Gravedad_Indicador_Tradicional"].isna().sum()
grav_30d_nulos = actor["Gravedad_Indicador_30d"].isna().sum()
print(f"  Gravedad_Indicador_Tradicional nulos: {grav_trad_nulos}")
print(f"  Gravedad_Indicador_30d nulos:         {grav_30d_nulos}")
mask = actor["Gravedad_Indicador_Tradicional"].fillna("").str.upper() == "MUERTO"
if mask.sum() > 0:
    incoherentes = actor.loc[mask, "Gravedad_Indicador_30d"].fillna("").str.upper() != "MUERTO"
    print(f"  Filas con Tradicional=MUERTO: {mask.sum()}")
    print(f"  De esas, 30d != MUERTO:       {incoherentes.sum()}")
    if incoherentes.sum() == 0:
        print("  >>> OK - coherencia MUERTO correcta")
    else:
        print("  >>> FALLO - hay incoherencias")
else:
    print("  No hay casos MUERTO en Tradicional")

# ── 6. Siniestros: Elemento_Choque, Tipo_Objeto_Fijo, Gravedad ──
print(f"\n{SEP}")
print("6. SINIESTROS - Campos criticos")
print(SEP)
elem_nulos = sini["Elemento_Choque"].isna().sum()
tipo_nulos = sini["Tipo_Objeto_Fijo"].isna().sum()
print(f"  Elemento_Choque nulos:    {elem_nulos}")
print(f"  Tipo_Objeto_Fijo nulos:   {tipo_nulos}")
grav_col = "Gravedad_indicador_30d" if "Gravedad_indicador_30d" in sini.columns else "Gravedad_Indicador_30d"
grav_nulos = sini[grav_col].isna().sum()
print(f"  {grav_col} nulos: {grav_nulos}")
if elem_nulos == 0 and tipo_nulos == 0 and grav_nulos == 0:
    print("  >>> OK - campos criticos limpios")

# ── 7. Nulos restantes detallados ──
print(f"\n{SEP}")
print("7. NULOS RESTANTES POR COLUMNA (si hay)")
print(SEP)
for name, df in datasets.items():
    nuls = df.isna().sum()
    nuls = nuls[nuls > 0].sort_values(ascending=False)
    if len(nuls) == 0:
        print(f"  {name}: SIN NULOS - Limpieza perfecta")
    else:
        print(f"  {name}: {len(nuls)} columnas con nulos:")
        for c, n in nuls.items():
            pct = n / len(df) * 100
            print(f"    {c:40s} {n:>8,} ({pct:.1f}%)")

print(f"\n{SEP}")
print("ANALISIS COMPLETADO")
print(SEP)
