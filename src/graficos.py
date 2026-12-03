"""
graficos.py
===========
Geração dos gráficos (um arquivo PNG por gráfico), todos com título,
subtítulo informativo, rótulos de eixos, legenda e nota de fonte.

Biblioteca: matplotlib (+ numpy / scipy para curvas de ajuste)
"""

from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")  # gera imagens sem precisar de janela gráfica
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from scipy import stats

from analise import COLUNAS_QUANT, NOMES_AMIGAVEIS, ORDEM_PRIORIDADE

# --------------------------------------------------------------------------
# Identidade visual
# --------------------------------------------------------------------------
COR_PRINCIPAL = "#2F5D8C"
COR_DESTAQUE = "#D1495B"
COR_NEUTRA = "#7A7A7A"
CORES_PRIORIDADE = {"Baixa": "#3A9E6F", "Média": "#E8A33D", "Alta": "#D1495B"}
CORES_CATEGORIA = {"Login": "#2F5D8C", "Sistema": "#7B4F9E",
                   "Pagamento": "#D1495B", "Relatório": "#3A9E6F"}
FONTE = "Fonte: elaborado pelo autor (2026), com dados do sistema de chamados."

plt.rcParams.update({
    "figure.dpi": 100,
    "savefig.dpi": 200,
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.linestyle": "--",
    "legend.frameon": True,
    "legend.framealpha": 0.9,
    "legend.fontsize": 9,
})


def _finalizar(fig, ax, titulo: str, subtitulo: str, caminho: str) -> str:
    """Aplica título/subtítulo/fonte padronizados e salva a figura."""
    fig.suptitle(titulo, fontsize=13.5, fontweight="bold", x=0.01, ha="left", y=0.985)
    ax.set_title(subtitulo, fontsize=9.5, fontweight="normal", color="#444444",
                 loc="left", pad=10)
    fig.text(0.01, 0.01, FONTE, fontsize=8, color=COR_NEUTRA, ha="left", style="italic")
    fig.tight_layout(rect=(0, 0.035, 1, 0.97))
    fig.savefig(caminho, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return caminho


def _rotular_barras(ax, barras, textos):
    for barra, texto in zip(barras, textos):
        ax.annotate(texto, (barra.get_x() + barra.get_width() / 2, barra.get_height()),
                    ha="center", va="bottom", fontsize=9, xytext=(0, 3),
                    textcoords="offset points", fontweight="bold")


# --------------------------------------------------------------------------
# Q2 – Chamados por categoria
# --------------------------------------------------------------------------
def g_categoria(r: dict, pasta: str) -> str:
    tab = r["q2"]
    fig, ax = plt.subplots(figsize=(8, 5))
    cores = [CORES_CATEGORIA.get(c, COR_PRINCIPAL) for c in tab.index]
    barras = ax.bar(tab.index, tab["Quantidade"], color=cores, edgecolor="white",
                    width=0.6, label="Quantidade de chamados")
    _rotular_barras(ax, barras, [f"{q} ({p:.1f}%)" for q, p in
                                 zip(tab["Quantidade"], tab["Proporção (%)"])])
    ax.set_xlabel("Categoria do chamado")
    ax.set_ylabel("Quantidade de chamados")
    ax.set_ylim(0, tab["Quantidade"].max() * 1.25)
    ax.yaxis.get_major_locator().set_params(integer=True)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=CORES_CATEGORIA[c]) for c in tab.index],
              labels=[f"{c}: {q} chamados" for c, q in tab["Quantidade"].items()],
              title="Categoria", loc="upper right")
    return _finalizar(fig, ax, "Quantidade e proporção de chamados por categoria",
                      f"Total de {tab['Quantidade'].sum()} chamados · rótulos: quantidade (proporção %)",
                      os.path.join(pasta, "01_chamados_por_categoria.png"))


# --------------------------------------------------------------------------
# Q3 – Proporção por prioridade
# --------------------------------------------------------------------------
def g_prioridade(r: dict, pasta: str) -> str:
    tab = r["q3"]
    fig, ax = plt.subplots(figsize=(8, 5))
    cores = [CORES_PRIORIDADE[p] for p in tab.index]
    barras = ax.bar(tab.index.astype(str), tab["Proporção (%)"], color=cores,
                    edgecolor="white", width=0.55)
    _rotular_barras(ax, barras, [f"{p:.1f}%\n({q} chamados)" for q, p in
                                 zip(tab["Quantidade"], tab["Proporção (%)"])])
    ax.set_xlabel("Prioridade do chamado")
    ax.set_ylabel("Proporção de chamados (%)")
    ax.set_ylim(0, tab["Proporção (%)"].max() * 1.3)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=CORES_PRIORIDADE[p]) for p in tab.index],
              labels=list(tab.index.astype(str)), title="Prioridade", loc="upper left")
    return _finalizar(fig, ax, "Proporção de chamados por prioridade",
                      "Ordem crescente de criticidade: Baixa → Média → Alta",
                      os.path.join(pasta, "02_proporcao_por_prioridade.png"))


# --------------------------------------------------------------------------
# Q6 – Gráficos de linhas (evolução no período)
# --------------------------------------------------------------------------
def g_linha_diaria(r: dict, pasta: str) -> str:
    d = r["q6_diaria"]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(d.index, d["Chamados"], marker="o", color=COR_PRINCIPAL, lw=2,
            label="Chamados abertos no dia")
    ax.set_ylabel("Chamados abertos por dia", color=COR_PRINCIPAL)
    ax.set_ylim(0, d["Chamados"].max() + 1)
    ax.yaxis.get_major_locator().set_params(integer=True)

    ax2 = ax.twinx()
    ax2.plot(d.index, d["Acumulado"], color=COR_DESTAQUE, lw=2, ls="--",
             marker="s", ms=4, label="Total acumulado")
    ax2.set_ylabel("Chamados acumulados", color=COR_DESTAQUE)
    ax2.spines["right"].set_visible(True)
    ax2.grid(False)

    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=1))
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    ax.set_xlabel("Data de abertura (dias úteis)")
    linhas = ax.get_lines() + ax2.get_lines()
    ax.legend(linhas, [l.get_label() for l in linhas], loc="upper left")
    return _finalizar(fig, ax, "Evolução diária dos chamados abertos",
                      f"Período: {d.index.min():%d/%m/%Y} a {d.index.max():%d/%m/%Y} · "
                      "dias úteis sem chamados aparecem com valor zero",
                      os.path.join(pasta, "03_linha_evolucao_diaria.png"))


def g_linha_semanal(r: dict, pasta: str) -> str:
    s = r["q6_semanal"]
    x = np.arange(len(s))
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(x, s["Chamados"], marker="o", ms=9, lw=2.5, color=COR_PRINCIPAL,
            label="Chamados abertos na semana")
    for xi, v in zip(x, s["Chamados"]):
        ax.annotate(f"{v}", (xi, v), xytext=(0, 9), textcoords="offset points",
                    ha="center", fontweight="bold", color=COR_PRINCIPAL)
    ax.set_ylabel("Chamados por semana", color=COR_PRINCIPAL)
    ax.set_ylim(0, s["Chamados"].max() * 1.4)

    ax2 = ax.twinx()
    ax2.plot(x, s["Tempo médio (min)"], marker="D", ms=7, lw=2, ls="--",
             color=COR_DESTAQUE, label="Tempo médio de atendimento (min)")
    for xi, v in zip(x, s["Tempo médio (min)"]):
        ax2.annotate(f"{v:.0f} min", (xi, v), xytext=(0, -16), textcoords="offset points",
                     ha="center", color=COR_DESTAQUE, fontsize=9)
    ax2.set_ylabel("Tempo médio (min)", color=COR_DESTAQUE)
    ax2.set_ylim(0, s["Tempo médio (min)"].max() * 1.4)
    ax2.spines["right"].set_visible(True)
    ax2.grid(False)

    ax.set_xticks(x, s.index)
    ax.set_xlabel("Semana de abertura")
    linhas = ax.get_lines() + ax2.get_lines()
    ax.legend(linhas, [l.get_label() for l in linhas], loc="upper left")
    return _finalizar(fig, ax, "Evolução semanal: volume de chamados e tempo médio",
                      "Agrupamento semanal (segunda a domingo)",
                      os.path.join(pasta, "04_linha_evolucao_semanal.png"))


def g_linha_tempo_chamados(r: dict, pasta: str) -> str:
    df = r["df"].sort_values(["Data_Abertura", "Chamado"])
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(df["Chamado"].astype(str), df["Tempo_min"], color=COR_NEUTRA, lw=1.5,
            alpha=0.7, label="Tempo de atendimento")
    for prio in ORDEM_PRIORIDADE:
        m = df["Prioridade"] == prio
        ax.scatter(df.loc[m, "Chamado"].astype(str), df.loc[m, "Tempo_min"], s=70,
                   color=CORES_PRIORIDADE[prio], zorder=3, edgecolor="white",
                   label=f"Prioridade {prio}")
    media = df["Tempo_min"].mean()
    ax.axhline(media, color=COR_PRINCIPAL, ls="--", lw=1.5,
               label=f"Média geral = {media:.1f} min")
    ax.axhline(r["limite_tempo"], color=COR_DESTAQUE, ls=":", lw=1.5,
               label=f"Limite de referência (SLA) = {r['limite_tempo']:g} min")
    ax.set_xlabel("Chamado (em ordem cronológica de abertura)")
    ax.set_ylabel("Tempo de atendimento (min)")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    ax.legend(loc="upper left", ncol=2)
    ax.set_ylim(0, df["Tempo_min"].max() * 1.35)
    return _finalizar(fig, ax, "Tempo de atendimento ao longo do período",
                      "Cada ponto é um chamado, colorido pela prioridade",
                      os.path.join(pasta, "05_linha_tempo_por_chamado.png"))


# --------------------------------------------------------------------------
# Q7 – Histograma
# --------------------------------------------------------------------------
def g_histograma(r: dict, pasta: str) -> str:
    x = r["df"]["Tempo_min"].astype(float)
    m = r["q4"]
    k = r["q5"]["classes_sturges"]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    contagens, bordas, _ = ax.hist(x, bins=k, color=COR_PRINCIPAL, alpha=0.8,
                                   edgecolor="white", linewidth=1.5,
                                   label=f"Frequência ({k} classes – Sturges)")
    for c, e0, e1 in zip(contagens, bordas[:-1], bordas[1:]):
        if c:
            ax.annotate(f"{int(c)}", ((e0 + e1) / 2, c), ha="center", va="bottom",
                        xytext=(0, 2), textcoords="offset points", fontweight="bold")
    # Curva normal teórica escalada para a frequência
    xs = np.linspace(x.min() - 40, x.max() + 40, 300)
    larg = bordas[1] - bordas[0]
    ax.plot(xs, stats.norm.pdf(xs, m["Média"], m["Desvio-padrão (amostral)"]) * len(x) * larg,
            color=COR_NEUTRA, lw=2, label="Curva normal de referência")
    ax.axvline(m["Média"], color=COR_DESTAQUE, lw=2, ls="--",
               label=f"Média = {m['Média']:.1f} min")
    ax.axvline(m["Mediana"], color="#3A9E6F", lw=2, ls="-.",
               label=f"Mediana = {m['Mediana']:.1f} min")
    ax.set_xticks(np.round(bordas, 0))
    ax.set_xlabel("Tempo de atendimento (min)")
    ax.set_ylabel("Frequência (nº de chamados)")
    ax.set_ylim(0, contagens.max() * 1.35)
    ax.yaxis.get_major_locator().set_params(integer=True)
    ax.legend(loc="upper right")
    q5 = r["q5"]
    return _finalizar(fig, ax, "Histograma do tempo de atendimento",
                      f"n = {len(x)} · desvio-padrão = {m['Desvio-padrão (amostral)']:.1f} min · "
                      f"assimetria = {q5['assimetria']:.2f} · Shapiro-Wilk p = {q5['shapiro_p']:.3f}",
                      os.path.join(pasta, "06_histograma_tempo.png"))


# --------------------------------------------------------------------------
# Q8 – Boxplot por prioridade
# --------------------------------------------------------------------------
def g_boxplot(r: dict, pasta: str) -> str:
    df = r["df"]
    dados = [df.loc[df["Prioridade"] == p, "Tempo_min"].values for p in ORDEM_PRIORIDADE]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    bp = ax.boxplot(dados, tick_labels=ORDEM_PRIORIDADE, patch_artist=True, widths=0.5,
                    showmeans=True,
                    meanprops=dict(marker="D", markerfacecolor="white",
                                   markeredgecolor="black", markersize=7),
                    medianprops=dict(color="black", lw=2),
                    flierprops=dict(marker="o", markerfacecolor=COR_DESTAQUE, markersize=8))
    for caixa, p in zip(bp["boxes"], ORDEM_PRIORIDADE):
        caixa.set_facecolor(CORES_PRIORIDADE[p])
        caixa.set_alpha(0.55)
    rng = np.random.default_rng(1)
    for i, (vals, p) in enumerate(zip(dados, ORDEM_PRIORIDADE), start=1):
        ax.scatter(i + rng.uniform(-0.08, 0.08, len(vals)), vals, color=CORES_PRIORIDADE[p],
                   edgecolor="black", s=35, zorder=3, alpha=0.9)
        ax.annotate(f"n = {len(vals)}\nmédia = {np.mean(vals):.0f}\nmediana = {np.median(vals):.0f}",
                    (i + 0.3, np.median(vals)), fontsize=8.5, va="center",
                    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#CCCCCC"))
    ax.set_xlim(0.5, 3.9)
    ax.set_xlabel("Prioridade")
    ax.set_ylabel("Tempo de atendimento (min)")
    legenda = [
        Line2D([0], [0], color="black", lw=2, label="Mediana"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor="white",
               markeredgecolor="black", markersize=7, label="Média"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=COR_NEUTRA,
               markeredgecolor="black", markersize=6, label="Chamados individuais"),
        plt.Rectangle((0, 0), 1, 1, fc="#BBBBBB", alpha=0.6, label="Caixa: Q1 a Q3 (IQR)"),
    ]
    ax.legend(handles=legenda, loc="upper left")
    teste = r["testes"].iloc[0]
    return _finalizar(fig, ax, "Boxplot do tempo de atendimento por prioridade",
                      f"Kruskal-Wallis: H = {teste['Estatística']:.2f}, p = {teste['p-valor']:.4f} "
                      "· bigodes até 1,5 × IQR",
                      os.path.join(pasta, "07_boxplot_tempo_prioridade.png"))


# --------------------------------------------------------------------------
# Q9 / Q10 – Gráficos de dispersão
# --------------------------------------------------------------------------
def _dispersao(df, xcol, ycol, reg, xlab, ylab, deslocar=False):
    """Dispersão colorida por prioridade + reta de regressão.
    deslocar=True afasta levemente as prioridades no eixo X para que
    pontos com valores iguais (variáveis discretas) não se escondam."""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    # Conta pontos idênticos (mesmo x, y e prioridade) para o tamanho do marcador
    contagem = df.groupby([xcol, ycol, "Prioridade"], observed=True).size()
    desloc = {"Baixa": -0.07, "Média": 0.0, "Alta": 0.07} if deslocar else {}
    for prio in ORDEM_PRIORIDADE:
        sub = df[df["Prioridade"] == prio]
        tam = [70 + 70 * (contagem[(a, b, prio)] - 1) for a, b in zip(sub[xcol], sub[ycol])]
        ax.scatter(sub[xcol] + desloc.get(prio, 0), sub[ycol], s=tam,
                   color=CORES_PRIORIDADE[prio], alpha=0.85,
                   edgecolor="black", label=f"Prioridade {prio}", zorder=3)
        for a, b in set(zip(sub[xcol], sub[ycol])):
            k = contagem[(a, b, prio)]
            if k > 1:
                ax.annotate(f"×{k}", (a + desloc.get(prio, 0), b), xytext=(9, 6),
                            textcoords="offset points", fontsize=8.5, fontweight="bold")
    xs = np.linspace(df[xcol].min(), df[xcol].max(), 100)
    sinal = "+" if reg["intercepto"] >= 0 else "−"
    ax.plot(xs, reg["intercepto"] + reg["inclinacao"] * xs, color=COR_NEUTRA, lw=2, ls="--",
            label=f"Reta: y = {reg['inclinacao']:.2f}x {sinal} {abs(reg['intercepto']):.2f}")
    ax.text(0.98, 0.04 if reg["r"] > 0 else 0.96,
            f"r de Pearson = {reg['r']:.3f}\nR² = {reg['r2']:.3f} ({reg['r2']*100:.1f}%)\n"
            f"p-valor = {reg['p']:.2e}",
            transform=ax.transAxes, ha="right", va="bottom" if reg["r"] > 0 else "top",
            fontsize=9.5, bbox=dict(boxstyle="round", fc="white", ec=COR_PRINCIPAL))
    ax.set_xlabel(xlab)
    ax.set_ylabel(ylab)
    ax.legend(loc="upper left" if reg["r"] > 0 else "lower left",
              title="Ponto maior / ×k = k chamados iguais", title_fontsize=8)
    return fig, ax


def g_dispersao_interacoes_tempo(r: dict, pasta: str) -> str:
    reg = r["reg_interacoes_tempo"]
    fig, ax = _dispersao(r["df"], "Interacoes", "Tempo_min", reg, "Número de interações",
                         "Tempo de atendimento (min)")
    ax.xaxis.get_major_locator().set_params(integer=True)
    return _finalizar(fig, ax, "Dispersão: número de interações × tempo de atendimento",
                      f"Cada interação adicional acrescenta, em média, {reg['inclinacao']:.1f} min ao atendimento",
                      os.path.join(pasta, "08_dispersao_interacoes_tempo.png"))


def g_dispersao_reaberturas_satisfacao(r: dict, pasta: str) -> str:
    reg = r["reg_reaberturas_satisf"]
    fig, ax = _dispersao(r["df"], "Reaberturas", "Satisfacao", reg, "Número de reaberturas",
                         "Satisfação do usuário (1 a 5)", deslocar=True)
    ax.set_xticks(range(0, int(r["df"]["Reaberturas"].max()) + 1))
    ax.set_yticks(range(1, 6))
    ax.set_ylim(0.5, 5.6)
    return _finalizar(fig, ax, "Dispersão: reaberturas × satisfação do usuário",
                      f"Cada reabertura reduz, em média, {abs(reg['inclinacao']):.2f} ponto na satisfação",
                      os.path.join(pasta, "09_dispersao_reaberturas_satisfacao.png"))


# --------------------------------------------------------------------------
# Q11 – Matriz de correlação
# --------------------------------------------------------------------------
def g_correlacao(r: dict, pasta: str) -> str:
    mat = r["q11"]["pearson"]
    fig, ax = plt.subplots(figsize=(7.5, 6))
    im = ax.imshow(mat.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(mat)), mat.columns, rotation=20)
    ax.set_yticks(range(len(mat)), mat.index)
    ax.grid(False)
    for i in range(len(mat)):
        for j in range(len(mat)):
            v = mat.values[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=11,
                    fontweight="bold", color="white" if abs(v) > 0.6 else "black")
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Coeficiente de Pearson (r)\n−1 = negativa perfeita · +1 = positiva perfeita")
    return _finalizar(fig, ax, "Matriz de correlação entre variáveis quantitativas",
                      "Azul = correlação negativa · vermelho = correlação positiva",
                      os.path.join(pasta, "10_matriz_correlacao.png"))


# --------------------------------------------------------------------------
# Padrões – perfil por categoria e reabertos
# --------------------------------------------------------------------------
def g_perfil_categoria(r: dict, pasta: str) -> str:
    p = r["perfil_categoria"].sort_values("Tempo (min)", ascending=False)
    x = np.arange(len(p))
    fig, ax = plt.subplots(figsize=(9, 5.2))
    barras = ax.bar(x, p["Tempo (min)"], color=[CORES_CATEGORIA[c] for c in p.index],
                    alpha=0.85, width=0.55, label="Tempo médio (min)")
    _rotular_barras(ax, barras, [f"{v:.0f} min" for v in p["Tempo (min)"]])
    ax.set_ylabel("Tempo médio de atendimento (min)")
    ax.set_ylim(0, p["Tempo (min)"].max() * 1.25)
    ax2 = ax.twinx()
    ax2.plot(x, p["Satisfação"], color="black", marker="o", ms=9, lw=2,
             label="Satisfação média (1–5)")
    for xi, v in zip(x, p["Satisfação"]):
        ax2.annotate(f"{v:.2f}", (xi, v), xytext=(12, 0), textcoords="offset points",
                     va="center", fontweight="bold")
    ax2.set_ylim(0, 5.5)
    ax2.set_ylabel("Satisfação média (1 a 5)")
    ax2.spines["right"].set_visible(True)
    ax2.grid(False)
    ax.set_xticks(x, p.index)
    ax.set_xlabel("Categoria")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper right")
    return _finalizar(fig, ax, "Tempo médio e satisfação média por categoria",
                      "Categorias ordenadas do maior para o menor tempo médio",
                      os.path.join(pasta, "11_perfil_por_categoria.png"))


def g_reabertos(r: dict, pasta: str) -> str:
    df = r["df"]
    grupo = np.where(df["Reaberturas"] > 0, "Reaberto (≥ 1)", "Não reaberto")
    medias = df.groupby(grupo)[["Tempo_min", "Satisfacao"]].mean().reindex(
        ["Não reaberto", "Reaberto (≥ 1)"])
    n = df.groupby(grupo).size().reindex(medias.index)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.8))
    cores = ["#3A9E6F", COR_DESTAQUE]
    for ax, col, rot in zip(axes, ["Tempo_min", "Satisfacao"],
                            ["Tempo médio (min)", "Satisfação média (1–5)"]):
        b = ax.bar(medias.index, medias[col], color=cores, width=0.55)
        _rotular_barras(ax, b, [f"{v:.1f}" for v in medias[col]])
        ax.set_ylabel(rot)
        ax.set_ylim(0, medias[col].max() * 1.25)
    axes[0].set_title("Tempo de atendimento", fontsize=10.5, loc="left")
    axes[0].legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in cores],
                   labels=[f"{g} (n = {k})" for g, k in n.items()], loc="upper left")
    axes[1].set_title("Satisfação do usuário", fontsize=10.5, loc="left")
    fig.suptitle("Chamados reabertos × não reabertos", fontsize=13.5, fontweight="bold",
                 x=0.01, ha="left")
    fig.text(0.01, 0.01, FONTE, fontsize=8, color=COR_NEUTRA, style="italic")
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    caminho = os.path.join(pasta, "12_reabertos_vs_nao_reabertos.png")
    fig.savefig(caminho, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return caminho


# --------------------------------------------------------------------------
# Dashboard (painel-resumo)
# --------------------------------------------------------------------------
def g_dashboard(r: dict, pasta: str) -> str:
    df = r["df"]
    m = r["q4"]
    fig = plt.figure(figsize=(16, 10))
    gs = fig.add_gridspec(3, 4, height_ratios=[0.32, 1, 1], hspace=0.45, wspace=0.35,
                          top=0.92, bottom=0.1)

    # KPIs
    prop = r["q12"].set_index("Indicador")["Proporção (%)"]
    kpis = [
        ("Total de chamados", f"{len(df)}"),
        ("Tempo médio", f"{m['Média']:.0f} min"),
        ("Satisfação média", f"{df['Satisfacao'].mean():.2f} / 5"),
        ("Chamados reabertos", f"{prop.iloc[1]:.0f}%"),
    ]
    for i, (rot, val) in enumerate(kpis):
        ax = fig.add_subplot(gs[0, i])
        ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, fc="#EEF3F8",
                                   ec=COR_PRINCIPAL, lw=1.5))
        ax.text(0.5, 0.62, val, ha="center", va="center", fontsize=22, fontweight="bold",
                color=COR_PRINCIPAL, transform=ax.transAxes)
        ax.text(0.5, 0.22, rot, ha="center", va="center", fontsize=11, transform=ax.transAxes)

    # Categoria
    ax = fig.add_subplot(gs[1, 0])
    t = r["q2"]
    ax.bar(t.index, t["Quantidade"], color=[CORES_CATEGORIA[c] for c in t.index])
    ax.set_title("Chamados por categoria", fontsize=11)
    ax.tick_params(axis="x", labelsize=8)

    # Prioridade
    ax = fig.add_subplot(gs[1, 1])
    t = r["q3"]
    ax.pie(t["Quantidade"], labels=t.index.astype(str), autopct="%1.0f%%",
           colors=[CORES_PRIORIDADE[p] for p in t.index], startangle=90,
           wedgeprops=dict(width=0.45, edgecolor="white"))
    ax.set_title("Proporção por prioridade", fontsize=11)

    # Linha semanal
    ax = fig.add_subplot(gs[1, 2])
    s = r["q6_semanal"]
    ax.plot(range(len(s)), s["Chamados"], marker="o", color=COR_PRINCIPAL, lw=2)
    ax.set_xticks(range(len(s)), [f"S{i+1}" for i in range(len(s))])
    ax.set_ylim(0, s["Chamados"].max() + 2)
    ax.set_title("Chamados por semana", fontsize=11)

    # Histograma
    ax = fig.add_subplot(gs[1, 3])
    ax.hist(df["Tempo_min"], bins=r["q5"]["classes_sturges"], color=COR_PRINCIPAL,
            edgecolor="white")
    ax.axvline(m["Média"], color=COR_DESTAQUE, ls="--", label="Média")
    ax.axvline(m["Mediana"], color="#3A9E6F", ls="-.", label="Mediana")
    ax.legend(fontsize=8)
    ax.set_title("Histograma do tempo (min)", fontsize=11)

    # Boxplot
    ax = fig.add_subplot(gs[2, 0])
    bp = ax.boxplot([df.loc[df["Prioridade"] == p, "Tempo_min"] for p in ORDEM_PRIORIDADE],
                    tick_labels=ORDEM_PRIORIDADE, patch_artist=True,
                    medianprops=dict(color="black", lw=1.5))
    for c, p in zip(bp["boxes"], ORDEM_PRIORIDADE):
        c.set_facecolor(CORES_PRIORIDADE[p])
    ax.set_title("Tempo (min) por prioridade", fontsize=11)

    # Dispersões
    for pos, (xc, yc, tit) in zip([gs[2, 1], gs[2, 2]],
                                  [("Interacoes", "Tempo_min", "Interações × Tempo"),
                                   ("Reaberturas", "Satisfacao", "Reaberturas × Satisfação")]):
        ax = fig.add_subplot(pos)
        ax.scatter(df[xc], df[yc], c=[CORES_PRIORIDADE[p] for p in df["Prioridade"]],
                   edgecolor="black", s=45)
        rr = stats.linregress(df[xc], df[yc])
        xs = np.linspace(df[xc].min(), df[xc].max(), 50)
        ax.plot(xs, rr.intercept + rr.slope * xs, "--", color=COR_NEUTRA)
        ax.set_title(f"{tit} (r = {rr.rvalue:.2f})", fontsize=11)

    # Correlação
    ax = fig.add_subplot(gs[2, 3])
    mat = r["q11"]["pearson"]
    ax.imshow(mat.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(4), ["Int.", "Reab.", "Tempo", "Satisf."], fontsize=8)
    ax.set_yticks(range(4), ["Int.", "Reab.", "Tempo", "Satisf."], fontsize=8)
    ax.grid(False)
    for i in range(4):
        for j in range(4):
            ax.text(j, i, f"{mat.values[i, j]:.2f}", ha="center", va="center", fontsize=8,
                    color="white" if abs(mat.values[i, j]) > 0.6 else "black")
    ax.set_title("Correlação (Pearson)", fontsize=11)

    fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=CORES_PRIORIDADE[p]) for p in ORDEM_PRIORIDADE],
               labels=[f"Prioridade {p}" for p in ORDEM_PRIORIDADE], loc="lower center", ncol=3,
               bbox_to_anchor=(0.5, 0.015))
    fig.suptitle("Dashboard – Sistema de Chamados de Suporte", fontsize=17, fontweight="bold",
                 y=0.98)
    fig.text(0.01, 0.005, FONTE, fontsize=8, color=COR_NEUTRA, style="italic")
    caminho = os.path.join(pasta, "00_dashboard.png")
    fig.savefig(caminho, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return caminho


# --------------------------------------------------------------------------
# Catálogo de figuras (ordem, título e legenda usados no relatório)
# --------------------------------------------------------------------------
FIGURAS = [
    ("categoria", g_categoria, "Quantidade e proporção de chamados por categoria", "Q2"),
    ("prioridade", g_prioridade, "Proporção de chamados por prioridade", "Q3"),
    ("linha_diaria", g_linha_diaria, "Evolução diária dos chamados abertos (gráfico de linhas)", "Q6"),
    ("linha_semanal", g_linha_semanal, "Evolução semanal do volume de chamados e do tempo médio", "Q6"),
    ("linha_tempo", g_linha_tempo_chamados, "Tempo de atendimento ao longo do período", "Q6"),
    ("histograma", g_histograma, "Histograma do tempo de atendimento", "Q5/Q7"),
    ("boxplot", g_boxplot, "Boxplot do tempo de atendimento por prioridade", "Q8"),
    ("disp_int_tempo", g_dispersao_interacoes_tempo, "Dispersão entre número de interações e tempo de atendimento", "Q9"),
    ("disp_reab_sat", g_dispersao_reaberturas_satisfacao, "Dispersão entre reaberturas e satisfação", "Q10"),
    ("correlacao", g_correlacao, "Matriz de correlação de Pearson", "Q11"),
    ("perfil_categoria", g_perfil_categoria, "Tempo médio e satisfação média por categoria", "Padrões"),
    ("reabertos", g_reabertos, "Comparação entre chamados reabertos e não reabertos", "Q12"),
    ("dashboard", g_dashboard, "Dashboard-resumo do sistema de chamados", "Entregável"),
]


def gerar_todos(r: dict, pasta: str) -> dict:
    """Gera todos os gráficos e devolve {chave: caminho_png}."""
    os.makedirs(pasta, exist_ok=True)
    return {chave: func(r, pasta) for chave, func, _, _ in FIGURAS}
