from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Patch

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Diretorio padrao onde os graficos gerados (.png) serao salvos
DEFAULT_CHARTS_DIR = Path("data/charts")


@dataclass
class ChartStyle:
    """Parametros visuais configuraveis pelo usuario para gerar o grafico."""

    # Tipo do grafico: barras verticais, horizontais, linha ou pizza
    chart_type: Literal["bar", "barh", "line", "pie"] = "bar"

    # Textos customizaveis pelo usuario
    title: str = "Grafico de Dados"
    xlabel: str = ""
    ylabel: str = ""

    # Cores (aceita nomes CSS ou hexadecimais como '#38bdf8')
    primary_color: str = "#38bdf8"
    bg_color: str = "#0f172a"
    panel_color: str = "#1e293b"
    text_color: str = "#f8fafc"
    grid_color: str = "#94a3b8"

    # Tipografia e tamanho da figura em polegadas (largura, altura)
    font_family: str = "DejaVu Sans"
    font_size: int = 10
    figsize: tuple[float, float] = (8.5, 4.5)
    dpi: int = 150
    show_grid: bool = True


def _resolve_font_family(requested_font: str) -> str:
    """Verifica se a fonte pedida existe no ambiente; se nao, usa DejaVu Sans."""
    available = {f.name.lower(): f.name for f in font_manager.fontManager.ttflist}
    return available.get(requested_font.lower(), "DejaVu Sans")


def generate_calibration_chart(
    labels: list[str],
    scores: list[float],
    threshold: float = 0.90,
    output_path: Path | None = None,
) -> Path:
    """Gera um grafico horizontal de distancias vetoriais e salva como PNG."""
    # Define o caminho final de saida e garante que a pasta exista
    target_path = output_path or (DEFAULT_CHARTS_DIR / "calibration_chart.png")
    target_path.parent.mkdir(parents=True, exist_ok=True)

    # Colore cada barra conforme o limiar calibrado (menor distancia = mais proximo)
    colors = ["#22c55e" if s <= threshold else "#ef4444" for s in scores]

    plt.style.use("dark_background")
    fig, ax = plt.subplots(figsize=(8.5, 4.5), dpi=150)
    fig.patch.set_facecolor("#0f172a")
    ax.set_facecolor("#1e293b")

    bars = ax.barh(labels, scores, color=colors, height=0.55)
    ax.axvline(threshold, color="#38bdf8", linestyle="--", linewidth=1.8)

    ax.invert_yaxis()
    max_val = max(scores + [threshold]) if scores else threshold
    ax.set_xlim(0, max(1.25, max_val * 1.2))
    ax.set_xlabel("Distância vetorial no ChromaDB (menor = mais próximo)", color="#cbd5e1")
    ax.set_title(
        f"Enterprise RAG Hub — Calibração de Distância (Corte: {threshold:.2f})",
        color="#f8fafc",
        pad=12,
    )

    # Adiciona o valor numerico ao lado de cada barra
    for bar, val in zip(bars, scores):
        ax.text(
            val + 0.025,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.3f}",
            va="center",
            ha="left",
            color="#f1f5f9",
            fontsize=9,
            fontweight="bold",
        )

    legend_items = [
        Patch(facecolor="#22c55e", label="Dentro do contexto (responde)"),
        Patch(facecolor="#ef4444", label="Fora do contexto (recusa)"),
        plt.Line2D(
            [0],
            [0],
            color="#38bdf8",
            linestyle="--",
            linewidth=1.8,
            label=f"max_distance = {threshold:.2f}",
        ),
    ]
    ax.legend(
        handles=legend_items,
        loc="lower right",
        facecolor="#0f172a",
        edgecolor="#334155",
        fontsize=8.5,
    )
    ax.grid(axis="x", linestyle=":", alpha=0.3, color="#94a3b8")

    plt.tight_layout()
    plt.savefig(target_path, dpi=150)
    plt.close(fig)
    return target_path


def generate_dataframe_bar_chart(
    csv_or_xlsx_path: str,
    category_col: str,
    value_col: str,
    title: str = "Resumo de Dados",
    output_name: str = "data_chart.png",
) -> Path:
    """Le uma planilha CSV/XLSX, agrupa por categoria e gera um grafico de barras."""
    import pandas as pd  # type: ignore

    src = Path(csv_or_xlsx_path)
    if src.suffix.lower() == ".csv":
        df = pd.read_csv(src)
    elif src.suffix.lower() == ".xlsx":
        df = pd.read_excel(src)
    else:
        raise ValueError(f"Formato de planilha nao suportado para grafico: {src.suffix}")

    if category_col not in df.columns or value_col not in df.columns:
        raise ValueError(
            f"Colunas '{category_col}' ou '{value_col}' nao encontradas em {src.name}."
        )

    # Agrupa e soma os valores numericos por categoria
    grouped = df.groupby(category_col, dropna=False)[value_col].sum().sort_values(ascending=False)

    DEFAULT_CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    target_path = DEFAULT_CHARTS_DIR / output_name

    plt.style.use("dark_background")
    fig, ax = plt.subplots(figsize=(8.5, 4.5), dpi=150)
    fig.patch.set_facecolor("#0f172a")
    ax.set_facecolor("#1e293b")

    ax.bar(grouped.index.astype(str), grouped.values, color="#38bdf8", width=0.55)
    ax.set_ylabel(value_col, color="#cbd5e1")
    ax.set_title(title, color="#f8fafc", pad=12)
    ax.tick_params(axis="x", rotation=25)
    ax.grid(axis="y", linestyle=":", alpha=0.3, color="#94a3b8")

    plt.tight_layout()
    plt.savefig(target_path, dpi=150)
    plt.close(fig)
    return target_path


def generate_styled_chart(
    labels: list[str],
    values: list[float],
    style: ChartStyle | None = None,
    output_name: str = "custom_chart.png",
) -> Path:
    """Gera um grafico em PNG aplicando cores, textos, fontes e tamanho definidos."""
    if len(labels) != len(values):
        raise ValueError("As listas 'labels' e 'values' devem ter o mesmo tamanho.")

    cfg = style or ChartStyle()
    resolved_font = _resolve_font_family(cfg.font_family)

    # Aplica configuracoes globais de fonte e tamanho antes de criar a figura
    plt.rcParams["font.family"] = resolved_font
    plt.rcParams["font.size"] = cfg.font_size

    fig, ax = plt.subplots(figsize=cfg.figsize, dpi=cfg.dpi)
    fig.patch.set_facecolor(cfg.bg_color)
    ax.set_facecolor(cfg.panel_color)

    # Seleciona o formato/estilo de plotagem pedido pelo usuario
    if cfg.chart_type == "bar":
        ax.bar(labels, values, color=cfg.primary_color, width=0.55)
        ax.tick_params(axis="x", colors=cfg.text_color, rotation=20)
        ax.tick_params(axis="y", colors=cfg.text_color)
    elif cfg.chart_type == "barh":
        ax.barh(labels, values, color=cfg.primary_color, height=0.55)
        ax.invert_yaxis()
        ax.tick_params(axis="x", colors=cfg.text_color)
        ax.tick_params(axis="y", colors=cfg.text_color)
    elif cfg.chart_type == "line":
        ax.plot(
            labels,
            values,
            color=cfg.primary_color,
            marker="o",
            linewidth=2.0,
        )
        ax.tick_params(axis="x", colors=cfg.text_color, rotation=20)
        ax.tick_params(axis="y", colors=cfg.text_color)
    elif cfg.chart_type == "pie":
        ax.pie(
            values,
            labels=labels,
            autopct="%1.1f%%",
            textprops={"color": cfg.text_color, "fontsize": cfg.font_size},
        )

    # Aplica textos e rotulos definidos pelo usuario
    ax.set_title(
        cfg.title,
        color=cfg.text_color,
        fontsize=cfg.font_size + 2,
        fontweight="bold",
        pad=12,
    )
    if cfg.chart_type != "pie":
        if cfg.xlabel:
            ax.set_xlabel(cfg.xlabel, color=cfg.text_color, fontsize=cfg.font_size)
        if cfg.ylabel:
            ax.set_ylabel(cfg.ylabel, color=cfg.text_color, fontsize=cfg.font_size)
        if cfg.show_grid:
            ax.grid(True, linestyle=":", alpha=0.3, color=cfg.grid_color)

    DEFAULT_CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DEFAULT_CHARTS_DIR / output_name

    plt.tight_layout()
    plt.savefig(out_path, dpi=cfg.dpi, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path