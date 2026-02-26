"""
Transform.py - Capa de transformación: limpieza y normalización de datos.

Replica la lógica documentada en los notebooks de prueba ubicados en
src/Config/Files/Tests/.
"""

import logging
import pandas as pd

from src.Config.Config import (
    COLS_DROP_ACTOR,
    COLS_DROP_SINIESTROS,
    COLS_DROP_VEHICULOS,
    CON_COLS_SINIESTROS,
    CON_COLS_VEHICULOS,
    NO_ID,
    NO_CODE,
    DEFAULT_CON,
)

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────
# Funciones auxiliares
# ──────────────────────────────────────────────

def _fill_con_columns(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Rellena con DEFAULT_CON ("NO") las columnas Con_* indicadas."""
    found = [c for c in columns if c in df.columns]
    nulos_antes = df[found].isna().sum().sum()
    for col in found:
        df[col] = df[col].fillna(DEFAULT_CON)
    logger.info("Columnas Con_* (%d): %d nulos corregidos", len(found), nulos_antes)
    return df


def _fill_mode(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Rellena valores nulos de una columna con su moda."""
    if column not in df.columns:
        logger.warning("Columna '%s' no encontrada, se omite fill_mode", column)
        return df
    nulos = df[column].isna().sum()
    if nulos == 0:
        return df
    mode_values = df[column].mode()
    if len(mode_values) == 0:
        logger.warning("No se pudo calcular moda para '%s'", column)
        return df
    moda = mode_values[0]
    df[column] = df[column].fillna(moda)
    logger.info("'%s': %d nulos rellenados con moda '%s'", column, nulos, moda)
    return df


# ──────────────────────────────────────────────
# Transformaciones por dataset
# ──────────────────────────────────────────────

def transform_actor_vial(df: pd.DataFrame) -> pd.DataFrame:
    """Limpieza del dataset Actor Vial.

    1. Eliminar columnas innecesarias.
    2. Edad/Sexo: NaN → "No Identificado".
    3. Gravedad: fill moda; MUERTO → coherencia.
    4. Columnas Con_* (detección dinámica): NaN/vacío → "NO".
    5. Sexo residual → "No Identificado".
    6. Codigo_Vehiculo → "Sin Código".
    """
    logger.info("--- Transformando Actor Vial ---")
    filas_ini = len(df)

    # 1. Eliminar columnas
    cols_to_drop = [c for c in COLS_DROP_ACTOR if c in df.columns]
    df = df.drop(columns=cols_to_drop, errors="ignore")
    logger.info("Columnas eliminadas: %s", cols_to_drop)

    # 2. Edad y Sexo
    df["Edad"] = df["Edad"].astype("object")
    nulos_edad = df["Edad"].isna().sum()
    df.loc[df["Edad"].isna(), "Edad"] = NO_ID
    df.loc[df["Edad"] == NO_ID, "Sexo"] = NO_ID
    logger.info("Edad/Sexo: %d registros marcados como '%s'", nulos_edad, NO_ID)

    # 3. Gravedad
    df = _fill_mode(df, "Gravedad_Indicador_Tradicional")
    df = _fill_mode(df, "Gravedad_Indicador_30d")

    mask_muerto = df["Gravedad_Indicador_Tradicional"].fillna("").str.upper() == "MUERTO"
    df.loc[mask_muerto, "Gravedad_Indicador_30d"] = "MUERTO"
    logger.info("Coherencia MUERTO aplicada a %d filas", mask_muerto.sum())

    # 4. Columnas Con_* (detección dinámica)
    con_cols = [c for c in df.columns if c.startswith("Con_")]
    nulos_con = 0
    for col in con_cols:
        nulos_con += df[col].isna().sum()
        df[col] = df[col].fillna(DEFAULT_CON)
        df[col] = df[col].replace("", DEFAULT_CON)
        df[col] = df[col].replace(" ", DEFAULT_CON)
    logger.info("Columnas Con_* (%d): %d nulos/vacíos corregidos", len(con_cols), nulos_con)

    # 5. Sexo residual
    nulos_sexo = df["Sexo"].isna().sum()
    df["Sexo"] = df["Sexo"].fillna(NO_ID)
    if nulos_sexo:
        logger.info("Sexo residual: %d nulos → '%s'", nulos_sexo, NO_ID)

    # 6. Codigo_Vehiculo
    nulos_cod = df["Codigo_Vehiculo"].isna().sum()
    df["Codigo_Vehiculo"] = df["Codigo_Vehiculo"].fillna(NO_CODE)
    if nulos_cod:
        logger.info("Codigo_Vehiculo: %d nulos → '%s'", nulos_cod, NO_CODE)

    logger.info(
        "Actor Vial transformado: %d filas, %d columnas, %d nulos restantes",
        len(df), df.shape[1], df.isna().sum().sum(),
    )
    return df


def transform_siniestros(df: pd.DataFrame) -> pd.DataFrame:
    """Limpieza del dataset Siniestros.

    1. Elemento_Choque → moda.
    2. Tipo_Objeto_Fijo → eliminar filas NaN.
    3. Gravedad_indicador_30d → copiar de Tradicional.
    4. Columnas Con_* (lista explícita) → "NO".
    5. Eliminar Longitud, Latitud.
    """
    logger.info("--- Transformando Siniestros ---")
    filas_ini = len(df)

    # 1. Elemento_Choque → moda
    df = _fill_mode(df, "Elemento_Choque")

    # 2. Tipo_Objeto_Fijo → dropna
    nulos_obj = df["Tipo_Objeto_Fijo"].isna().sum()
    df = df.dropna(subset=["Tipo_Objeto_Fijo"])
    logger.info("Tipo_Objeto_Fijo: %d filas eliminadas (NaN)", nulos_obj)

    # 3. Gravedad_indicador_30d → copiar de Tradicional donde sea NaN
    # Nota: en Siniestros la columna usa 'i' minúscula: Gravedad_indicador_30d
    col_30d = "Gravedad_indicador_30d"
    col_trad = "Gravedad_Indicador_Tradicional"
    if col_30d in df.columns and col_trad in df.columns:
        nulos_grav = df[col_30d].isna().sum()
        df[col_30d] = df[col_30d].fillna(df[col_trad])
        logger.info("'%s': %d nulos rellenados desde '%s'", col_30d, nulos_grav, col_trad)

    # 4. Columnas Con_*
    df = _fill_con_columns(df, CON_COLS_SINIESTROS)

    # 5. Eliminar Longitud, Latitud
    cols_to_drop = [c for c in COLS_DROP_SINIESTROS if c in df.columns]
    df = df.drop(columns=cols_to_drop, errors="ignore")
    logger.info("Columnas eliminadas: %s", cols_to_drop)

    logger.info(
        "Siniestros transformado: %d → %d filas, %d columnas, %d nulos restantes",
        filas_ini, len(df), df.shape[1], df.isna().sum().sum(),
    )
    return df


def transform_vehiculos(df: pd.DataFrame) -> pd.DataFrame:
    """Limpieza del dataset Vehiculos.

    1. Eliminar columnas Tipo_SITP, Modalidad.
    2. Columnas Con_* (lista explícita) → "NO".
    """
    logger.info("--- Transformando Vehiculos ---")

    # 1. Eliminar columnas
    cols_to_drop = [c for c in COLS_DROP_VEHICULOS if c in df.columns]
    df = df.drop(columns=cols_to_drop, errors="ignore")
    logger.info("Columnas eliminadas: %s", cols_to_drop)

    # 2. Columnas Con_*
    df = _fill_con_columns(df, CON_COLS_VEHICULOS)

    logger.info(
        "Vehiculos transformado: %d filas, %d columnas, %d nulos restantes",
        len(df), df.shape[1], df.isna().sum().sum(),
    )
    return df
