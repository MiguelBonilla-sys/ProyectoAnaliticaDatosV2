"""
Load.py - Capa de carga: guarda los DataFrames limpios como Excel en Cleaned/.
"""

import logging
import pandas as pd

from src.Config.Config import (
    CLEANED_DIR,
    ACTOR_OUTPUT,
    SINIESTROS_OUTPUT,
    VEHICULOS_OUTPUT,
)

logger = logging.getLogger(__name__)


def _ensure_dir() -> None:
    """Crea el directorio Cleaned/ si no existe."""
    CLEANED_DIR.mkdir(parents=True, exist_ok=True)


def load_dataframe(df: pd.DataFrame, filename: str) -> None:
    """Guarda un DataFrame como .xlsx en el directorio Cleaned/."""
    _ensure_dir()
    path = CLEANED_DIR / filename
    df.to_excel(path, index=False, engine="openpyxl")
    size_kb = path.stat().st_size / 1024
    logger.info("Guardado: %s  (%d filas, %.1f KB)", path, len(df), size_kb)


def load_actor_vial(df: pd.DataFrame) -> None:
    """Guarda el dataset limpio de Actor Vial."""
    load_dataframe(df, ACTOR_OUTPUT)


def load_siniestros(df: pd.DataFrame) -> None:
    """Guarda el dataset limpio de Siniestros."""
    load_dataframe(df, SINIESTROS_OUTPUT)


def load_vehiculos(df: pd.DataFrame) -> None:
    """Guarda el dataset limpio de Vehiculos."""
    load_dataframe(df, VEHICULOS_OUTPUT)
