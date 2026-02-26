"""
Extract.py - Capa de extracción: carga los archivos Excel fuente.
"""

import logging
import pandas as pd

from src.Config.Config import (
    FILES_DIR,
    ACTOR_VIAL_FILE,
    SINIESTROS_FILE,
    VEHICULOS_FILE,
    VEHICULOS_SHEET,
    DATA_SOURCE_URL,
)

logger = logging.getLogger(__name__)


def extract_actor_vial() -> pd.DataFrame:
    """Carga el dataset de Actor Vial desde el archivo Excel."""
    path = FILES_DIR / ACTOR_VIAL_FILE
    logger.info("Extrayendo Actor Vial desde %s", path)
    try:
        df = pd.read_excel(path)
    except FileNotFoundError:
        logger.error(
            "Archivo no encontrado: %s. Descárgalo desde %s y colócalo en %s",
            path, DATA_SOURCE_URL, FILES_DIR,
        )
        raise
    logger.info("Actor Vial cargado: %d filas × %d columnas", *df.shape)
    return df


def extract_siniestros() -> pd.DataFrame:
    """Carga el dataset de Siniestros desde el archivo Excel."""
    path = FILES_DIR / SINIESTROS_FILE
    logger.info("Extrayendo Siniestros desde %s", path)
    try:
        df = pd.read_excel(path)
    except FileNotFoundError:
        logger.error(
            "Archivo no encontrado: %s. Descárgalo desde %s y colócalo en %s",
            path, DATA_SOURCE_URL, FILES_DIR,
        )
        raise
    logger.info("Siniestros cargado: %d filas × %d columnas", *df.shape)
    return df


def extract_vehiculos() -> pd.DataFrame:
    """Carga el dataset de Vehiculos desde la hoja 2 del archivo Excel."""
    path = FILES_DIR / VEHICULOS_FILE
    logger.info("Extrayendo Vehiculos desde %s (sheet=%s)", path, VEHICULOS_SHEET)
    try:
        df = pd.read_excel(path, sheet_name=VEHICULOS_SHEET)
    except FileNotFoundError:
        logger.error(
            "Archivo no encontrado: %s. Descárgalo desde %s y colócalo en %s",
            path, DATA_SOURCE_URL, FILES_DIR,
        )
        raise
    logger.info("Vehiculos cargado: %d filas × %d columnas", *df.shape)
    return df
