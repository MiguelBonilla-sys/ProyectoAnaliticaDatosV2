"""
Visualization.py - Generación de gráficos de siniestralidad vial Bogotá.

Produce 13 gráficas a partir de los archivos limpios en CLEANED_DIR
y las guarda en CHARTS_DIR en formato PNG (300 dpi) y SVG.
"""

from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")  # backend sin GUI para scripts

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.axes import Axes
from matplotlib.container import BarContainer
from matplotlib.figure import Figure
import pandas as pd
import seaborn as sns

from src.Config.Config import (
    CHARTS_DIR,
    CLEANED_DIR,
    CON_LABELS,
    DIAS_SEMANA_ORDER,
    EDAD_BINS,
    EDAD_LABELS,
    MESES_ABREV,
    MESES_ES,
    NO_ID,
)

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────
# Estilo global
# ──────────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted", font_scale=1.1)
PALETTE_GRAV = {"Solo Daños": "#3498db", "Con Heridos": "#f39c12", "Con Muertos": "#e74c3c"}
FIGSIZE = (12, 7)
DPI = 300


# ══════════════════════════════════════════════
# Utilidades
# ══════════════════════════════════════════════

def _ensure_charts_dir() -> None:
    """Crea las carpetas de gráficos (PNG/ y SVG/) si no existen."""
    (CHARTS_DIR / "PNG").mkdir(parents=True, exist_ok=True)
    (CHARTS_DIR / "SVG").mkdir(parents=True, exist_ok=True)


def _save(fig: Figure, name: str) -> None:
    """Guarda la figura en Charts/PNG/ y Charts/SVG/, luego la cierra."""
    _ensure_charts_dir()
    fig.savefig(CHARTS_DIR / "PNG" / f"{name}.png", dpi=DPI, bbox_inches="tight", facecolor="white")
    fig.savefig(CHARTS_DIR / "SVG" / f"{name}.svg", dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    logger.info("Gráfico guardado: %s (.png + .svg)", name)


def _mes_num(nombre: str) -> int:
    """Convierte nombre de mes en español a número (1-12)."""
    try:
        return MESES_ES.index(nombre) + 1
    except ValueError:
        return 0


def _add_bar_labels(ax: Axes, fmt: str = "{:.0f}", horizontal: bool = False) -> None:
    """Añade etiquetas de valor sobre cada barra."""
    for container in ax.containers:
        if not isinstance(container, BarContainer):
            continue
        if horizontal:
            ax.bar_label(container, fmt=fmt, padding=4, fontsize=9)
        else:
            ax.bar_label(container, fmt=fmt, padding=3, fontsize=9)


# ══════════════════════════════════════════════
# Lectura de datasets limpios
# ══════════════════════════════════════════════

def load_cleaned_datasets() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Lee los 3 archivos limpios de CLEANED_DIR.

    Returns
    -------
    tuple[DataFrame, DataFrame, DataFrame]
        (df_siniestros, df_actor_vial, df_vehiculos)
    """
    logger.info("Cargando datasets limpios desde %s …", CLEANED_DIR)

    df_siniestros = pd.read_excel(CLEANED_DIR / "Siniestros_limpio.xlsx")
    logger.info("  Siniestros: %d filas × %d cols", *df_siniestros.shape)

    df_actor = pd.read_excel(CLEANED_DIR / "Actor_vial_limpio.xlsx")
    logger.info("  Actor vial: %d filas × %d cols", *df_actor.shape)

    df_vehiculos = pd.read_excel(CLEANED_DIR / "Vehiculos_limpio.xlsx")
    logger.info("  Vehículos:  %d filas × %d cols", *df_vehiculos.shape)

    return df_siniestros, df_actor, df_vehiculos


# ══════════════════════════════════════════════
# 1. Gravedad — Barras
# ══════════════════════════════════════════════

def chart_gravedad_barras(df: pd.DataFrame) -> None:
    """Gráfico de barras: número de siniestros por gravedad."""
    counts = df["Gravedad_Indicador_Tradicional"].value_counts()
    order = ["Solo Daños", "Con Heridos", "Con Muertos"]
    counts = counts.reindex(order, fill_value=0)

    fig, ax = plt.subplots(figsize=FIGSIZE)
    colors = [PALETTE_GRAV[g] for g in order]
    ax.bar(counts.index.tolist(), counts.values.tolist(), color=colors, edgecolor="white", linewidth=0.8)
    _add_bar_labels(ax)

    ax.set_title("Gravedad de Siniestros — Número de Casos", fontsize=16, fontweight="bold")
    ax.set_xlabel("Gravedad", fontsize=13)
    ax.set_ylabel("Número de siniestros", fontsize=13)
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    sns.despine(left=True)

    _save(fig, "gravedad_barras")


# ══════════════════════════════════════════════
# 2. Gravedad — Torta (%)
# ══════════════════════════════════════════════

def chart_gravedad_torta(df: pd.DataFrame) -> None:
    """Gráfico de torta: porcentaje de siniestros por gravedad."""
    counts = df["Gravedad_Indicador_Tradicional"].value_counts()
    order = ["Solo Daños", "Con Heridos", "Con Muertos"]
    counts = counts.reindex(order, fill_value=0)
    colors = [PALETTE_GRAV[g] for g in order]

    fig, ax = plt.subplots(figsize=(9, 9))
    result = ax.pie(
        counts.values.tolist(),
        labels=counts.index.tolist(),
        autopct="%1.1f%%",
        colors=colors,
        startangle=140,
        pctdistance=0.65,
        textprops={"fontsize": 13},
    )
    autotexts = result[2]  # (wedges, texts, autotexts)
    for t in autotexts:
        t.set_fontweight("bold")

    ax.set_title("Gravedad de Siniestros — Distribución Porcentual", fontsize=16, fontweight="bold", pad=20)

    _save(fig, "gravedad_torta")


# ══════════════════════════════════════════════
# 3. Evolución anual de siniestros viales
# ══════════════════════════════════════════════

def chart_evolucion_anual(df: pd.DataFrame) -> None:
    """Gráfico de barras + línea: siniestros por año."""
    yearly = df.groupby("AA_Acc").size().sort_index()

    x_labels = yearly.index.astype(str).tolist()
    y_values = yearly.values.tolist()

    fig, ax = plt.subplots(figsize=FIGSIZE)
    ax.bar(x_labels, y_values, color="#3498db", edgecolor="white", linewidth=0.8, alpha=0.85)
    ax.plot(x_labels, y_values, color="#e74c3c", marker="o", linewidth=2.5, markersize=7, zorder=5)
    _add_bar_labels(ax)

    ax.set_title("Evolución Anual de Siniestros Viales", fontsize=16, fontweight="bold")
    ax.set_xlabel("Año", fontsize=13)
    ax.set_ylabel("Número de siniestros", fontsize=13)
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    plt.xticks(rotation=45)
    sns.despine(left=True)

    _save(fig, "evolucion_anual")


# ══════════════════════════════════════════════
# 4. Promedio mensual (entre todos los años)
# ══════════════════════════════════════════════

def chart_promedio_mensual(df: pd.DataFrame) -> None:
    """Línea: promedio de siniestros por mes (promediado entre todos los años)."""
    df_temp = df.copy()
    df_temp["MM_num"] = df_temp["MM_Acc"].apply(_mes_num)

    monthly_per_year = df_temp.groupby(["AA_Acc", "MM_num"]).size().reset_index(name="count")
    avg_monthly = monthly_per_year.groupby("MM_num")["count"].mean()

    x_vals = avg_monthly.index.tolist()
    y_vals = avg_monthly.values.tolist()

    fig, ax = plt.subplots(figsize=FIGSIZE)
    ax.plot(x_vals, y_vals, color="#2980b9", marker="o", linewidth=2.5, markersize=8)
    ax.fill_between(x_vals, y_vals, alpha=0.15, color="#2980b9")

    for x, y in zip(x_vals, y_vals):
        ax.annotate(f"{y:.1f}", (x, y), textcoords="offset points", xytext=(0, 10), ha="center", fontsize=9)

    ax.set_title("Promedio Mensual de Siniestros Viales\n(Promedio entre todos los años)", fontsize=16, fontweight="bold")
    ax.set_xlabel("Mes", fontsize=13)
    ax.set_ylabel("Promedio de siniestros", fontsize=13)
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(MESES_ABREV)
    sns.despine(left=True)

    _save(fig, "promedio_mensual")


# ══════════════════════════════════════════════
# 5. Distribución por tipo de accidente (Tipo_Objeto_Fijo)
# ══════════════════════════════════════════════

def chart_tipo_accidente(df: pd.DataFrame) -> None:
    """Barras horizontales: distribución de siniestros por Tipo de Objeto Fijo."""
    counts = df["Tipo_Objeto_Fijo"].value_counts().sort_values(ascending=True)

    fig, ax = plt.subplots(figsize=FIGSIZE)
    colors = sns.color_palette("viridis", len(counts))
    ax.barh(counts.index.tolist(), counts.values.tolist(), color=colors, edgecolor="white", linewidth=0.5)
    _add_bar_labels(ax, horizontal=True)

    ax.set_title("Distribución de Siniestros por Tipo de Objeto Fijo", fontsize=16, fontweight="bold")
    ax.set_xlabel("Número de siniestros", fontsize=13)
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    sns.despine(bottom=True)

    _save(fig, "tipo_accidente")


# ══════════════════════════════════════════════
# 6. Distribución horaria
# ══════════════════════════════════════════════

def chart_distribucion_horaria(df: pd.DataFrame) -> None:
    """Barras: siniestros por hora del día (0-23, horario militar)."""
    hourly = df["Hora_Acc"].value_counts().reindex(range(24), fill_value=0).sort_index()

    fig, ax = plt.subplots(figsize=FIGSIZE)
    colors = sns.color_palette("coolwarm", 24)
    ax.bar(hourly.index.tolist(), hourly.values.tolist(), color=colors, edgecolor="white", linewidth=0.5)
    _add_bar_labels(ax)

    ax.set_title("Distribución Horaria de Siniestros Viales", fontsize=16, fontweight="bold")
    ax.set_xlabel("Hora del día (0-23)", fontsize=13)
    ax.set_ylabel("Número de siniestros", fontsize=13)
    ax.set_xticks(range(24))
    ax.set_xticklabels([f"{h:02d}:00" for h in range(24)], rotation=45, ha="right")
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    sns.despine(left=True)

    _save(fig, "distribucion_horaria")


# ══════════════════════════════════════════════
# 7. Top 10 localidades
# ══════════════════════════════════════════════

def chart_top10_localidades(df: pd.DataFrame) -> None:
    """Barras horizontales: top 10 localidades con más siniestros."""
    top = df["Localidad"].value_counts().head(10).sort_values(ascending=True)

    fig, ax = plt.subplots(figsize=FIGSIZE)
    colors = sns.color_palette("Blues_d", len(top))
    ax.barh(top.index.tolist(), top.values.tolist(), color=colors, edgecolor="white", linewidth=0.5)
    _add_bar_labels(ax, horizontal=True)

    ax.set_title("Top 10 Localidades con Más Siniestros Viales", fontsize=16, fontweight="bold")
    ax.set_xlabel("Número de siniestros", fontsize=13)
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    sns.despine(bottom=True)

    _save(fig, "top10_localidades")


# ══════════════════════════════════════════════
# 8. Distribución por sexo y grupo de edad
# ══════════════════════════════════════════════

def chart_distribucion_sexo(df: pd.DataFrame) -> None:
    """Barras + torta: distribución de actores viales por sexo."""
    counts = df["Sexo"].value_counts()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

    # Barras
    palette = {"MASCULINO": "#3498db", "FEMENINO": "#e74c3c", NO_ID: "#95a5a6"}
    colors_bar = [palette.get(s, "#7f8c8d") for s in counts.index]
    ax1.bar(counts.index.tolist(), counts.values.tolist(), color=colors_bar, edgecolor="white", linewidth=0.8)
    for container in ax1.containers:
        ax1.bar_label(container, fmt="{:,.0f}", padding=3, fontsize=9)
    ax1.set_title("Distribución por Sexo (Absoluto)", fontsize=14, fontweight="bold")
    ax1.set_ylabel("Número de actores viales", fontsize=12)
    ax1.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    sns.despine(ax=ax1, left=True)

    # Torta
    colors_pie = [palette.get(s, "#7f8c8d") for s in counts.index]
    ax2.pie(
        counts.values.tolist(),
        labels=counts.index.tolist(),
        autopct="%1.1f%%",
        colors=colors_pie,
        startangle=140,
        textprops={"fontsize": 12},
    )
    ax2.set_title("Distribución por Sexo (%)", fontsize=14, fontweight="bold")

    fig.suptitle("Distribución de Actores Viales por Sexo", fontsize=16, fontweight="bold", y=1.02)
    fig.tight_layout()

    _save(fig, "distribucion_sexo")


def chart_grupos_edad(df: pd.DataFrame) -> None:
    """Barras: distribución de actores viales por grupo etario."""
    df_temp = df.copy()
    df_temp["Edad_num"] = pd.to_numeric(df_temp["Edad"], errors="coerce")
    df_valid = df_temp.dropna(subset=["Edad_num"])

    df_valid = df_valid.copy()
    df_valid["Grupo_Edad"] = pd.cut(
        df_valid["Edad_num"],
        bins=EDAD_BINS,
        labels=EDAD_LABELS,
        right=True,
        include_lowest=True,
    )

    counts = df_valid["Grupo_Edad"].value_counts().reindex(EDAD_LABELS, fill_value=0)

    fig, ax = plt.subplots(figsize=FIGSIZE)
    colors = sns.color_palette("Set2", len(EDAD_LABELS))
    ax.bar(range(len(counts)), counts.values.tolist(), color=colors, edgecolor="white", linewidth=0.8)
    _add_bar_labels(ax)

    ax.set_title("Distribución de Actores Viales por Grupo de Edad", fontsize=16, fontweight="bold")
    ax.set_xlabel("Grupo de edad", fontsize=13)
    ax.set_ylabel("Número de actores viales", fontsize=13)
    ax.set_xticks(range(len(EDAD_LABELS)))
    ax.set_xticklabels(EDAD_LABELS, rotation=30, ha="right", fontsize=10)
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    sns.despine(left=True)

    _save(fig, "grupos_edad")


# ══════════════════════════════════════════════
# 9. Tipos de vehículos involucrados
# ══════════════════════════════════════════════

def chart_tipos_vehiculo(df: pd.DataFrame) -> None:
    """Barras horizontales: tipos de vehículos involucrados en siniestros."""
    counts = df["Clase"].value_counts().head(15).sort_values(ascending=True)

    fig, ax = plt.subplots(figsize=FIGSIZE)
    colors = sns.color_palette("rocket", len(counts))
    ax.barh(counts.index.tolist(), counts.values.tolist(), color=colors, edgecolor="white", linewidth=0.5)
    _add_bar_labels(ax, horizontal=True)

    ax.set_title("Tipos de Vehículos Involucrados en Siniestros", fontsize=16, fontweight="bold")
    ax.set_xlabel("Número de vehículos", fontsize=13)
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    sns.despine(bottom=True)

    _save(fig, "tipos_vehiculo")


# ══════════════════════════════════════════════
# 10. Mapa de calor — Intensidad por día y hora
# ══════════════════════════════════════════════

def chart_heatmap_dia_hora(df: pd.DataFrame) -> None:
    """Heatmap: intensidad de siniestros por día de la semana y hora."""
    df_temp = df.copy()
    df_temp["Dia_Semana_Acc"] = pd.Categorical(
        df_temp["Dia_Semana_Acc"],
        categories=DIAS_SEMANA_ORDER,
        ordered=True,
    )

    pivot = pd.crosstab(df_temp["Dia_Semana_Acc"], df_temp["Hora_Acc"])
    # Asegurar todas las horas 0-23
    for h in range(24):
        if h not in pivot.columns:
            pivot[h] = 0
    pivot = pivot[sorted(pivot.columns)]

    fig, ax = plt.subplots(figsize=(16, 7))
    sns.heatmap(
        pivot,
        cmap="YlOrRd",
        annot=True,
        fmt="d",
        linewidths=0.5,
        linecolor="white",
        cbar_kws={"label": "Número de siniestros"},
        ax=ax,
    )

    ax.set_title("Mapa de Calor — Intensidad de Siniestros por Día y Hora", fontsize=16, fontweight="bold")
    ax.set_xlabel("Hora del día", fontsize=13)
    ax.set_ylabel("Día de la semana", fontsize=13)
    ax.set_xticklabels([f"{h:02d}" for h in range(24)], rotation=0)
    # Capitalizar nombres de días
    ax.set_yticklabels([d.capitalize() for d in DIAS_SEMANA_ORDER], rotation=0)

    _save(fig, "heatmap_dia_hora")


# ══════════════════════════════════════════════
# 11. Top 10 factores contribuyentes (Con_*)
# ══════════════════════════════════════════════

def chart_top10_factores(df: pd.DataFrame) -> None:
    """Barras horizontales: top 10 factores contribuyentes a siniestros (columnas Con_*)."""
    con_cols = [c for c in df.columns if c.startswith("Con_")]
    factor_counts: dict[str, int] = {}
    for col in con_cols:
        label = CON_LABELS.get(col, col.replace("Con_", ""))
        factor_counts[label] = int((df[col] == "SI").sum())

    series = pd.Series(factor_counts).sort_values(ascending=False).head(10).sort_values(ascending=True)

    fig, ax = plt.subplots(figsize=FIGSIZE)
    colors = sns.color_palette("flare", len(series))
    ax.barh(series.index.tolist(), series.values.tolist(), color=colors, edgecolor="white", linewidth=0.5)
    _add_bar_labels(ax, horizontal=True)

    ax.set_title("Top 10 Factores Contribuyentes en Siniestros Viales", fontsize=16, fontweight="bold")
    ax.set_xlabel("Número de siniestros con este factor", fontsize=13)
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    sns.despine(bottom=True)

    _save(fig, "top10_factores")


# ══════════════════════════════════════════════
# 12. Top 10 elementos de choque
# ══════════════════════════════════════════════

def chart_top10_elementos_choque(df: pd.DataFrame) -> None:
    """Barras horizontales: top 10 tipos de objeto fijo involucrados."""
    counts = df["Tipo_Objeto_Fijo"].value_counts().head(10).sort_values(ascending=True)

    fig, ax = plt.subplots(figsize=FIGSIZE)
    colors = sns.color_palette("crest", len(counts))
    ax.barh(counts.index.tolist(), counts.values.tolist(), color=colors, edgecolor="white", linewidth=0.5)
    _add_bar_labels(ax, horizontal=True)

    ax.set_title("Top 10 Tipos de Objeto Fijo en Colisiones", fontsize=16, fontweight="bold")
    ax.set_xlabel("Número de siniestros", fontsize=13)
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    sns.despine(bottom=True)

    _save(fig, "top10_elementos_choque")


# ══════════════════════════════════════════════
# Orquestador principal
# ══════════════════════════════════════════════

def generate_all_charts() -> None:
    """
    Genera todos los gráficos de siniestralidad vial.

    Lee los datasets limpios y produce 13 gráficas (PNG + SVG)
    en la carpeta CHARTS_DIR.
    """
    df_siniestros, df_actor, df_vehiculos = load_cleaned_datasets()

    total = 13
    logger.info("=" * 60)
    logger.info("GENERANDO %d GRÁFICOS EN %s", total, CHARTS_DIR)
    logger.info("=" * 60)

    # ── Desde Siniestros ─────────────────────────────────────
    logger.info("[1/%d] Gravedad — Barras", total)
    chart_gravedad_barras(df_siniestros)

    logger.info("[2/%d] Gravedad — Torta", total)
    chart_gravedad_torta(df_siniestros)

    logger.info("[3/%d] Evolución anual", total)
    chart_evolucion_anual(df_siniestros)

    logger.info("[4/%d] Promedio mensual", total)
    chart_promedio_mensual(df_siniestros)

    logger.info("[5/%d] Distribución por tipo de accidente", total)
    chart_tipo_accidente(df_siniestros)

    logger.info("[6/%d] Distribución horaria", total)
    chart_distribucion_horaria(df_siniestros)

    logger.info("[7/%d] Top 10 localidades", total)
    chart_top10_localidades(df_siniestros)

    logger.info("[8/%d] Mapa de calor día×hora", total)
    chart_heatmap_dia_hora(df_siniestros)

    logger.info("[9/%d] Top 10 factores contribuyentes", total)
    chart_top10_factores(df_siniestros)

    logger.info("[10/%d] Top 10 elementos de choque", total)
    chart_top10_elementos_choque(df_siniestros)

    # ── Desde Actor vial ─────────────────────────────────────
    logger.info("[11/%d] Distribución por sexo", total)
    chart_distribucion_sexo(df_actor)

    logger.info("[12/%d] Distribución por grupo de edad", total)
    chart_grupos_edad(df_actor)

    # ── Desde Vehículos ──────────────────────────────────────
    logger.info("[13/%d] Tipos de vehículos", total)
    chart_tipos_vehiculo(df_vehiculos)

    logger.info("=" * 60)
    logger.info("COMPLETADO: %d gráficos generados (%d archivos)", total, total * 2)
    logger.info("Ubicación: %s", CHARTS_DIR)
    logger.info("=" * 60)
