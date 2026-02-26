"""
Config.py - Variables centralizadas del pipeline ETL.
Fuente: Anuario de Siniestralidad Vial 2024 de Bogotá.
https://datosabiertos.bogota.gov.co/dataset/anuario-siniestralidad
"""

import logging
from pathlib import Path

# ──────────────────────────────────────────────
# Rutas
# ──────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parents[2]           # raíz del proyecto
FILES_DIR = BASE_DIR / "src" / "Config" / "Files"
CLEANED_DIR = FILES_DIR / "Cleaned"
CHARTS_DIR = BASE_DIR / "src" / "Visualization" / "Charts"

# ──────────────────────────────────────────────
# Archivos de entrada
# ──────────────────────────────────────────────
ACTOR_VIAL_FILE = "Actor_vial.xlsx"
SINIESTROS_FILE = "Siniestros.xlsx"
VEHICULOS_FILE = "Vehiculos.xlsx"
VEHICULOS_SHEET = 0           # Hoja única (índice 0)

# ──────────────────────────────────────────────
# Archivos de salida (Cleaned/)
# ──────────────────────────────────────────────
ACTOR_OUTPUT = "Actor_vial_limpio.xlsx"
SINIESTROS_OUTPUT = "Siniestros_limpio.xlsx"
VEHICULOS_OUTPUT = "Vehiculos_limpio.xlsx"

# ──────────────────────────────────────────────
# Columnas a eliminar por dataset
# ──────────────────────────────────────────────
COLS_DROP_ACTOR = ["Muerte_Posterior", "Fecha_CambioGravedad", "Tipo_SITP"]
COLS_DROP_SINIESTROS = ["Longitud", "Latitud"]
COLS_DROP_VEHICULOS = ["Tipo_SITP", "Modalidad"]

# ──────────────────────────────────────────────
# Columnas Con_* explícitas (Siniestros - 21 cols)
# ──────────────────────────────────────────────
CON_COLS_SINIESTROS = [
    "Con_Bicicleta", "Con_Carga", "Con_Embriaguez", "Con_Huecos",
    "Con_Menores", "Con_Moto", "Con_Peaton", "Con_Persona_Mayor",
    "Con_Rutas", "Con_Tpi", "Con_Tpp", "Con_Velocidad", "Con_Sitp",
    "Con_Troncal", "Con_Alimentador", "Con_Zonal", "Con_Provisional",
    "Con_Articulado", "Con_Biarticulado", "Con_Padron_Dual",
    "Con_Servicio_Especial", "Con_Taxi",
]

# ──────────────────────────────────────────────
# Columnas Con_* explícitas (Vehiculos - 10 cols)
# ──────────────────────────────────────────────
CON_COLS_VEHICULOS = [
    "Con_Sitp", "Con_Troncal", "Con_Alimentador", "Con_Zonal",
    "Con_Provisional", "Con_Articulado", "Con_Biarticulado",
    "Con_Padron_Dual", "Con_Servicio_Especial", "Con_Taxi",
]

# ──────────────────────────────────────────────
# Etiquetas de relleno
# ──────────────────────────────────────────────
NO_ID = "No Identificado"
NO_CODE = "Sin Código"
DEFAULT_CON = "NO"

# ──────────────────────────────────────────────
# Logging
# ──────────────────────────────────────────────
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
LOG_LEVEL = logging.INFO

DATA_SOURCE_URL = "https://datosabiertos.bogota.gov.co/dataset/anuario-siniestralidad"
