"""
main.py - Punto de entrada del pipeline ETL.

Ejecuta secuencialmente: Extract → Transform → Load
para los 3 datasets de Siniestralidad Vial Bogotá 2024.

Uso:
    .venv\\Scripts\\activate
    python main.py
"""

import logging
import time
import sys

from src.Config.Config import LOG_FORMAT, LOG_DATE_FORMAT, LOG_LEVEL
from src.Extract.Extract import extract_actor_vial, extract_siniestros, extract_vehiculos
from src.Transform.Transform import transform_actor_vial, transform_siniestros, transform_vehiculos
from src.Load.Load import load_actor_vial, load_siniestros, load_vehiculos


def setup_logging() -> None:
    """Configura el logging del pipeline."""
    logging.basicConfig(
        level=LOG_LEVEL,
        format=LOG_FORMAT,
        datefmt=LOG_DATE_FORMAT,
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def main() -> None:
    setup_logging()
    logger = logging.getLogger(__name__)

    logger.info("=" * 60)
    logger.info("INICIO DEL PIPELINE ETL - Siniestralidad Bogotá 2024")
    logger.info("=" * 60)

    t0 = time.time()

    # ── EXTRACT ──────────────────────────────────────────────
    logger.info(">> FASE 1: EXTRACCIÓN")
    df_actor = extract_actor_vial()
    df_siniestros = extract_siniestros()
    df_vehiculos = extract_vehiculos()

    # ── TRANSFORM ────────────────────────────────────────────
    logger.info(">> FASE 2: TRANSFORMACIÓN")
    df_actor = transform_actor_vial(df_actor)
    df_siniestros = transform_siniestros(df_siniestros)
    df_vehiculos = transform_vehiculos(df_vehiculos)

    # ── LOAD ─────────────────────────────────────────────────
    logger.info(">> FASE 3: CARGA")
    load_actor_vial(df_actor)
    load_siniestros(df_siniestros)
    load_vehiculos(df_vehiculos)

    elapsed = time.time() - t0
    logger.info("=" * 60)
    logger.info("ETL COMPLETADO en %.2f segundos", elapsed)
    logger.info("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logging.getLogger(__name__).critical("Error fatal en el pipeline: %s", e, exc_info=True)
        sys.exit(1)
