"""
main_visualization.py - Genera todos los gráficos de siniestralidad vial.

Lee los archivos limpios de Cleaned/ (sin ejecutar el pipeline ETL)
y produce 13 gráficas en src/Visualization/Charts/ (PNG + SVG).

Uso:
    .venv\\Scripts\\activate
    python main_visualization.py
"""

import logging
import sys
import time

from src.Config.Config import LOG_FORMAT, LOG_DATE_FORMAT, LOG_LEVEL
from src.Visualization.Visualization import generate_all_charts


def setup_logging() -> None:
    """Configura el logging."""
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
    logger.info("GENERACIÓN DE GRÁFICOS — Siniestralidad Vial Bogotá")
    logger.info("=" * 60)

    t0 = time.time()
    generate_all_charts()
    elapsed = time.time() - t0

    logger.info("Tiempo total: %.1f segundos", elapsed)


if __name__ == "__main__":
    main()
