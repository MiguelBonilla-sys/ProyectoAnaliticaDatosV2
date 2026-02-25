# Proyecto Analítica de Datos – Siniestralidad Bogotá 2024

Documento base para el ETL y visualización del Anuario de Siniestralidad Vial 2024 de Bogotá.

## Datos de origen
- Fuente: https://datosabiertos.bogota.gov.co/dataset/anuario-siniestralidad
- Descarga manual: busca el recurso **“Base Anuario de Siniestralidad 2024.xlsx”**.
- Guarda el archivo en la carpeta [src/Config/Files](src/Config/Files). El repo ignora los .xlsx en esa ruta para evitar sobrecargar Git.

## Entorno y dependencias (uv)
Requisitos: Python ≥ 3.13 y `uv` instalado.

```bash
uv venv .venv
uv sync
# activar (PowerShell): .venv\Scripts\activate
```

Dependencias principales definidas en [pyproject.toml](pyproject.toml): pandas, openpyxl, matplotlib.

Comandos útiles:
- Instalar nuevas deps: `uv add <paquete>`
- Regenerar lock: `uv lock`
- Exportar requirements.txt (si lo necesitas): `uv pip freeze > requirements.txt`

## Ejecución
El entrypoint previsto es [main.py](main.py). Mientras se completa la implementación, puedes probar la lectura del Excel así:

```bash
uv run python -c "import pandas as pd; print(pd.read_excel('src/Config/Files/Base Anuario de Siniestralidad 2024.xlsx').head())"
```

Cuando el pipeline esté listo: `uv run python main.py`

## Flujo ETL esperado
- **Extract**: cargar la hoja principal del Excel descargado; validar columnas clave (fecha, hora, ubicación, severidad, tipo de vehículo/persona).
- **Transform**: limpiar nombres de columnas; tipificar fechas y horas; normalizar categorías; deduplicar; derivar campos (día/mes/año, tramo horario, severidad numérica); generar métricas agregadas (por localidad, tipo de actor, franja horaria).
- **Load**: escribir dataset limpio en `data/processed/` (CSV o Parquet) y tablas auxiliares para visualización.

## Estructura del repo
- [pyproject.toml](pyproject.toml): dependencias y metadatos del proyecto.
- [main.py](main.py): punto de entrada del pipeline (en construcción).
- [src/Visualization/Visualization.py](src/Visualization/Visualization.py): capa de visualización (en construcción).
- [src/Config/Files](src/Config/Files): almacén local de insumos (no se versionan .xlsx).

## Buenas prácticas
- No subas archivos de datos grandes; ya se ignoran los .xlsx en la ruta de insumos.
- Versiona solo código y resultados procesados ligeros (CSV/Parquet compactos).
- Documenta supuestos y transformaciones al ampliar el ETL.
