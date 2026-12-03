"""
analise.py
==========
Cálculos estatísticos da Atividade Integradora II – Sistema de Chamados de Suporte.

Cada função responde a uma (ou mais) questões do enunciado e devolve
resultados em estruturas simples (dict / DataFrame), para que possam ser
impressos no terminal, usados nos gráficos e inseridos no relatório.

Bibliotecas: math, statistics, numpy, pandas, scipy.stats
"""

from __future__ import annotations

import math
import statistics

import numpy as np
import pandas as pd
from scipy import stats

# --------------------------------------------------------------------------
# Configurações gerais
# --------------------------------------------------------------------------
ORDEM_PRIORIDADE = ["Baixa", "Média", "Alta"]

VARIAVEIS_CATEGORICAS = {
    "Categoria": "Nominal",
    "Prioridade": "Ordinal (Baixa < Média < Alta)",
    "Canal": "Nominal",
}
VARIAVEIS_QUANTITATIVAS = {
    "Interacoes": "Discreta (contagem)",
    "Reaberturas": "Discreta (contagem)",
    "Tempo_min": "Contínua (razão, em minutos)",
    "Satisfacao": "Discreta ordinal (escala 1 a 5) – tratada como quantitativa",
}
# Chamado é apenas um identificador; Data_Abertura é variável temporal.
VARIAVEIS_IDENTIFICACAO = {
    "Chamado": "Identificador (sem valor analítico)",
    "Data_Abertura": "Temporal (data) – usada na série temporal",
}

COLUNAS_QUANT = list(VARIAVEIS_QUANTITATIVAS.keys())

NOMES_AMIGAVEIS = {
    "Interacoes": "Interações",
    "Reaberturas": "Reaberturas",
    "Tempo_min": "Tempo (min)",
    "Satisfacao": "Satisfação",
}


# --------------------------------------------------------------------------
# Carga dos dados
# --------------------------------------------------------------------------
def carregar_dados(caminho_csv: str) -> pd.DataFrame:
    """Lê o CSV e ajusta os tipos (data, categoria ordenada)."""
    df = pd.read_csv(caminho_csv, encoding="utf-8")
    df["Data_Abertura"] = pd.to_datetime(df["Data_Abertura"])
    df["Prioridade"] = pd.Categorical(
        df["Prioridade"], categories=ORDEM_PRIORIDADE, ordered=True
    )
    return df


# --------------------------------------------------------------------------
# Q1 – Tipos de variáveis
# --------------------------------------------------------------------------
def q1_tipos_variaveis() -> pd.DataFrame:
    linhas = []
    for nome, escala in VARIAVEIS_IDENTIFICACAO.items():
        linhas.append((nome, "Identificação/Temporal", escala))
    for nome, escala in VARIAVEIS_CATEGORICAS.items():
        linhas.append((nome, "Categórica (qualitativa)", escala))
    for nome, escala in VARIAVEIS_QUANTITATIVAS.items():
        linhas.append((nome, "Quantitativa", escala))
    return pd.DataFrame(linhas, columns=["Variável", "Tipo", "Escala de medição"])


# --------------------------------------------------------------------------
# Q2 / Q3 – Frequências e proporções
# --------------------------------------------------------------------------
def tabela_frequencia(df: pd.DataFrame, coluna: str) -> pd.DataFrame:
    """Frequência absoluta, relativa (%) e acumulada de uma variável categórica."""
    freq = df[coluna].value_counts(sort=False)
    if coluna != "Prioridade":
        freq = freq.sort_values(ascending=False)
    tabela = pd.DataFrame({"Quantidade": freq})
    proporcao = tabela["Quantidade"] / len(df) * 100
    tabela["Proporção (%)"] = proporcao.round(2)
    tabela["% Acumulada"] = proporcao.cumsum().round(2)
    tabela.index.name = coluna
    return tabela


# --------------------------------------------------------------------------
# Q4 – Medidas de tendência central e dispersão
# --------------------------------------------------------------------------
def q4_medidas(serie: pd.Series) -> dict:
    """Estatística descritiva completa de uma série numérica."""
    x = serie.astype(float).to_numpy()
    n = len(x)
    media = float(np.mean(x))
    desvio = float(np.std(x, ddof=1))            # desvio-padrão amostral
    q1, q2, q3 = np.percentile(x, [25, 50, 75])  # método linear (padrão pandas)
    modas = statistics.multimode(x.tolist())
    return {
        "n": n,
        "Média": media,
        "Mediana": float(q2),
        "Moda": modas if len(modas) < n else "Amodal",
        "Mínimo": float(np.min(x)),
        "Máximo": float(np.max(x)),
        "Amplitude": float(np.ptp(x)),
        "Variância (amostral)": float(np.var(x, ddof=1)),
        "Desvio-padrão (amostral)": desvio,
        "Coef. de variação (%)": desvio / media * 100,
        "Erro-padrão da média": desvio / math.sqrt(n),
        "Q1 (25%)": float(q1),
        "Q3 (75%)": float(q3),
        "Amplitude interquartil (IQR)": float(q3 - q1),
        "Assimetria": float(stats.skew(x, bias=False)),
        "Curtose (excesso)": float(stats.kurtosis(x, bias=False)),
    }


def medidas_por_grupo(df: pd.DataFrame, grupo: str, coluna: str = "Tempo_min") -> pd.DataFrame:
    tabela = df.groupby(grupo, observed=True)[coluna].agg(
        n="count", Média="mean", Mediana="median", Mínimo="min",
        Máximo="max", Desvio="std",
    )
    return tabela.round(2)


def perfil_por_grupo(df: pd.DataFrame, grupo: str) -> pd.DataFrame:
    """Médias de todas as variáveis quantitativas por grupo (para padrões)."""
    tabela = df.groupby(grupo, observed=True)[COLUNAS_QUANT].mean().round(2)
    tabela.insert(0, "n", df.groupby(grupo, observed=True).size())
    return tabela.rename(columns=NOMES_AMIGAVEIS)


# --------------------------------------------------------------------------
# Q5 – Distribuição do tempo
# --------------------------------------------------------------------------
def q5_distribuicao(serie: pd.Series) -> dict:
    x = serie.astype(float).to_numpy()
    n = len(x)
    # Número de classes pela regra de Sturges: k = 1 + 3,322·log10(n)
    k = math.ceil(1 + 3.322 * math.log10(n))
    sw_stat, sw_p = stats.shapiro(x)
    media, mediana = np.mean(x), np.median(x)
    assim = stats.skew(x, bias=False)
    # Coeficiente de assimetria de Pearson (2º): 3·(média − mediana)/s
    pearson_assim = 3 * (media - mediana) / np.std(x, ddof=1)

    lado = "à direita (positiva)" if assim > 0 else "à esquerda (negativa)"
    if abs(assim) < 0.15:
        forma = "aproximadamente simétrica"
    elif abs(assim) < 0.5:
        forma = f"levemente assimétrica {lado}"
    elif abs(assim) < 1:
        forma = f"moderadamente assimétrica {lado}"
    else:
        forma = f"fortemente assimétrica {lado}"

    return {
        "classes_sturges": k,
        "shapiro_W": float(sw_stat),
        "shapiro_p": float(sw_p),
        "normal_5pct": bool(sw_p > 0.05),
        "assimetria": float(assim),
        "assimetria_pearson": float(pearson_assim),
        "forma": forma,
    }


# --------------------------------------------------------------------------
# Q6 – Série temporal
# --------------------------------------------------------------------------
def q6_serie_temporal(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Retorna (série diária, série semanal) de quantidade e tempo médio."""
    diaria = (
        df.groupby("Data_Abertura")
        .agg(Chamados=("Chamado", "count"), Tempo_medio=("Tempo_min", "mean"))
    )
    # Completa os dias úteis sem chamados com zero
    dias = pd.bdate_range(diaria.index.min(), diaria.index.max())
    diaria = diaria.reindex(dias)
    diaria["Chamados"] = diaria["Chamados"].fillna(0).astype(int)
    diaria["Acumulado"] = diaria["Chamados"].cumsum()
    diaria.index.name = "Data"

    semanal = (
        df.set_index("Data_Abertura")
        .resample("W-SUN")
        .agg({"Chamado": "count", "Tempo_min": "mean", "Satisfacao": "mean",
              "Reaberturas": "sum"})
        .rename(columns={"Chamado": "Chamados", "Tempo_min": "Tempo médio (min)",
                         "Satisfacao": "Satisfação média",
                         "Reaberturas": "Total reaberturas"})
    )
    semanal.index = [f"Semana {i + 1}\n({d - pd.Timedelta(days=6):%d/%m}–{d:%d/%m})"
                     for i, d in enumerate(semanal.index)]
    return diaria, semanal.round(2)


# --------------------------------------------------------------------------
# Q11 – Correlações
# --------------------------------------------------------------------------
def classificar_correlacao(r: float) -> str:
    """Classificação usual (Callegari-Jacques / Dancey & Reidy adaptada)."""
    a = abs(r)
    if a >= 0.9:
        forca = "muito forte"
    elif a >= 0.7:
        forca = "forte"
    elif a >= 0.5:
        forca = "moderada"
    elif a >= 0.3:
        forca = "fraca"
    else:
        forca = "desprezível"
    sentido = "positiva" if r > 0 else "negativa"
    return f"{forca} {sentido}"


def q11_correlacoes(df: pd.DataFrame) -> dict:
    dados = df[COLUNAS_QUANT].astype(float)
    pearson = dados.corr(method="pearson")
    spearman = dados.corr(method="spearman")

    pares = []
    for i, a in enumerate(COLUNAS_QUANT):
        for b in COLUNAS_QUANT[i + 1:]:
            r, p = stats.pearsonr(dados[a], dados[b])
            rho, p_s = stats.spearmanr(dados[a], dados[b])
            pares.append({
                "Par": f"{NOMES_AMIGAVEIS[a]} × {NOMES_AMIGAVEIS[b]}",
                "Pearson r": round(float(r), 3),
                "p-valor (r)": float(p),
                "Spearman ρ": round(float(rho), 3),
                "R² (%)": round(float(r) ** 2 * 100, 1),
                "Interpretação": classificar_correlacao(r),
                "Significativa (5%)": "Sim" if p < 0.05 else "Não",
            })
    return {
        "pearson": pearson.rename(index=NOMES_AMIGAVEIS, columns=NOMES_AMIGAVEIS),
        "spearman": spearman.rename(index=NOMES_AMIGAVEIS, columns=NOMES_AMIGAVEIS),
        "pares": pd.DataFrame(pares),
    }


def regressao_linear(x: pd.Series, y: pd.Series) -> dict:
    res = stats.linregress(x.astype(float), y.astype(float))
    return {"inclinacao": res.slope, "intercepto": res.intercept,
            "r": res.rvalue, "r2": res.rvalue ** 2, "p": res.pvalue}


# --------------------------------------------------------------------------
# Q12 – Proporções de interesse
# --------------------------------------------------------------------------
def intervalo_confianca_proporcao(sucessos: int, n: int, conf: float = 0.95) -> tuple[float, float]:
    """IC de Wilson (mais adequado que o de Wald para amostras pequenas)."""
    if n == 0:
        return (0.0, 0.0)
    z = stats.norm.ppf(1 - (1 - conf) / 2)
    p = sucessos / n
    den = 1 + z ** 2 / n
    centro = (p + z ** 2 / (2 * n)) / den
    margem = z * math.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / den
    return (max(0.0, centro - margem), min(1.0, centro + margem))


def q12_proporcoes(df: pd.DataFrame, limite_tempo: float) -> pd.DataFrame:
    n = len(df)
    criterios = {
        "Prioridade Alta": df["Prioridade"] == "Alta",
        "Chamados reabertos (≥ 1 reabertura)": df["Reaberturas"] > 0,
        f"Tempo acima de {limite_tempo:g} min": df["Tempo_min"] > limite_tempo,
        "Satisfação baixa (≤ 2)": df["Satisfacao"] <= 2,
        f"Alta prioridade E tempo > {limite_tempo:g} min":
            (df["Prioridade"] == "Alta") & (df["Tempo_min"] > limite_tempo),
    }
    linhas = []
    for nome, mascara in criterios.items():
        k = int(mascara.sum())
        li, ls = intervalo_confianca_proporcao(k, n)
        linhas.append({
            "Indicador": nome, "Quantidade": k, "Total": n,
            "Proporção (%)": round(k / n * 100, 2),
            "IC 95% (Wilson)": f"{li * 100:.1f}% – {ls * 100:.1f}%",
        })
    return pd.DataFrame(linhas)


def satisfacao_reabertos(df: pd.DataFrame) -> pd.DataFrame:
    grupo = np.where(df["Reaberturas"] > 0, "Reaberto", "Não reaberto")
    return (df.groupby(grupo)[["Tempo_min", "Satisfacao", "Interacoes"]]
            .agg(["count", "mean"]).round(2))


# --------------------------------------------------------------------------
# Q13 – Amostragem
# --------------------------------------------------------------------------
def q13_amostragem(df: pd.DataFrame, tamanho: int = 6, semente: int = 42) -> dict:
    """Compara a população com uma amostra aleatória simples (AAS) e
    uma amostra estratificada proporcional por prioridade."""
    aas = df.sample(n=tamanho, random_state=semente).sort_values("Chamado")

    # Estratificada proporcional: n_h = round(n · N_h / N) (mín. 1 por estrato)
    fracao = tamanho / len(df)
    partes = []
    for i, (_, g) in enumerate(df.groupby("Prioridade", observed=True)):
        n_h = max(1, round(len(g) * fracao))
        partes.append(g.sample(n=min(n_h, len(g)), random_state=semente + i))
    estrat = pd.concat(partes).sort_values("Chamado")

    def resumo(d: pd.DataFrame) -> dict:
        return {
            "n": len(d),
            "Tempo médio (min)": round(d["Tempo_min"].mean(), 2),
            "Desvio tempo (min)": round(d["Tempo_min"].std(ddof=1), 2),
            "Satisfação média": round(d["Satisfacao"].mean(), 2),
            "% Alta prioridade": round((d["Prioridade"] == "Alta").mean() * 100, 1),
            "% Reabertos": round((d["Reaberturas"] > 0).mean() * 100, 1),
        }

    comparacao = pd.DataFrame({
        "População": resumo(df),
        "Amostra aleatória simples": resumo(aas),
        "Amostra estratificada": resumo(estrat),
    })

    # Teste t de uma amostra: a média da AAS difere da média populacional?
    t_stat, t_p = stats.ttest_1samp(aas["Tempo_min"], df["Tempo_min"].mean())
    # Erro amostral com correção para população finita (FPC)
    N, n = len(df), len(aas)
    s = aas["Tempo_min"].std(ddof=1)
    fpc = math.sqrt((N - n) / (N - 1))
    margem = stats.t.ppf(0.975, n - 1) * s / math.sqrt(n) * fpc

    return {
        "aas": aas, "estratificada": estrat, "comparacao": comparacao,
        "t_stat": float(t_stat), "t_p": float(t_p),
        "margem_erro_95": float(margem),
        "ic_media_aas": (float(aas["Tempo_min"].mean() - margem),
                         float(aas["Tempo_min"].mean() + margem)),
    }


# --------------------------------------------------------------------------
# Q14 – Valores atípicos
# --------------------------------------------------------------------------
def q14_outliers(df: pd.DataFrame) -> dict:
    """Critério de Tukey (IQR) e Z-score para todas as variáveis quantitativas,
    e IQR dentro de cada prioridade para o tempo."""
    linhas = []
    for col in COLUNAS_QUANT:
        x = df[col].astype(float)
        q1, q3 = x.quantile([0.25, 0.75])
        iqr = q3 - q1
        li, ls = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        z = (x - x.mean()) / x.std(ddof=1)
        out_iqr = df.loc[(x < li) | (x > ls), "Chamado"].tolist()
        out_z = df.loc[z.abs() > 2, "Chamado"].tolist()
        linhas.append({
            "Variável": NOMES_AMIGAVEIS[col],
            "Limite inferior": round(li, 2), "Limite superior": round(ls, 2),
            "Outliers IQR (chamados)": ", ".join(map(str, out_iqr)) or "Nenhum",
            "|Z| > 2 (chamados)": ", ".join(map(str, out_z)) or "Nenhum",
        })

    por_prioridade = []
    for prio, g in df.groupby("Prioridade", observed=True):
        x = g["Tempo_min"]
        q1, q3 = x.quantile([0.25, 0.75])
        iqr = q3 - q1
        li, ls = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        out = g.loc[(x < li) | (x > ls), "Chamado"].tolist()
        por_prioridade.append({
            "Prioridade": prio, "Limite inferior": round(li, 2),
            "Limite superior": round(ls, 2),
            "Outliers": ", ".join(map(str, out)) or "Nenhum",
        })
    return {"geral": pd.DataFrame(linhas), "por_prioridade": pd.DataFrame(por_prioridade)}


# --------------------------------------------------------------------------
# Testes de hipóteses (complementares – conhecimento 1.5)
# --------------------------------------------------------------------------
def testes_hipoteses(df: pd.DataFrame) -> pd.DataFrame:
    linhas = []

    # H1: o tempo difere entre as prioridades? (Kruskal-Wallis – não paramétrico)
    grupos = [g["Tempo_min"].values for _, g in df.groupby("Prioridade", observed=True)]
    h, p = stats.kruskal(*grupos)
    linhas.append(("Tempo de atendimento difere entre prioridades?",
                   "Kruskal-Wallis", h, p))

    # H2: tempo difere entre categorias?
    grupos = [g["Tempo_min"].values for _, g in df.groupby("Categoria")]
    h, p = stats.kruskal(*grupos)
    linhas.append(("Tempo de atendimento difere entre categorias?",
                   "Kruskal-Wallis", h, p))

    # H3: satisfação dos reabertos é menor? (Mann-Whitney unilateral)
    reab = df.loc[df["Reaberturas"] > 0, "Satisfacao"]
    nao = df.loc[df["Reaberturas"] == 0, "Satisfacao"]
    u, p = stats.mannwhitneyu(reab, nao, alternative="less")
    linhas.append(("Satisfação de chamados reabertos é menor?",
                   "Mann-Whitney (unilateral)", u, p))

    # H4: tempo dos reabertos é maior?
    reab_t = df.loc[df["Reaberturas"] > 0, "Tempo_min"]
    nao_t = df.loc[df["Reaberturas"] == 0, "Tempo_min"]
    u, p = stats.mannwhitneyu(reab_t, nao_t, alternative="greater")
    linhas.append(("Tempo de chamados reabertos é maior?",
                   "Mann-Whitney (unilateral)", u, p))

    tabela = pd.DataFrame(linhas, columns=["Hipótese (H1)", "Teste", "Estatística", "p-valor"])
    tabela["Conclusão (α = 5%)"] = np.where(
        tabela["p-valor"] < 0.05, "Rejeita H0 – diferença significativa",
        "Não rejeita H0")
    tabela["Estatística"] = tabela["Estatística"].round(3)
    return tabela


# --------------------------------------------------------------------------
# Execução completa
# --------------------------------------------------------------------------
def executar_analise(df: pd.DataFrame, limite_tempo: float = 120,
                     tamanho_amostra: int = 6, semente: int = 42) -> dict:
    """Roda todas as questões e devolve um dicionário com os resultados."""
    diaria, semanal = q6_serie_temporal(df)
    return {
        "df": df,
        "limite_tempo": limite_tempo,
        "q1": q1_tipos_variaveis(),
        "q2": tabela_frequencia(df, "Categoria"),
        "q3": tabela_frequencia(df, "Prioridade"),
        "canal": tabela_frequencia(df, "Canal"),
        "q4": q4_medidas(df["Tempo_min"]),
        "q4_prioridade": medidas_por_grupo(df, "Prioridade"),
        "q4_categoria": medidas_por_grupo(df, "Categoria"),
        "perfil_prioridade": perfil_por_grupo(df, "Prioridade"),
        "perfil_categoria": perfil_por_grupo(df, "Categoria"),
        "perfil_canal": perfil_por_grupo(df, "Canal"),
        "q5": q5_distribuicao(df["Tempo_min"]),
        "q6_diaria": diaria,
        "q6_semanal": semanal,
        "reg_interacoes_tempo": regressao_linear(df["Interacoes"], df["Tempo_min"]),
        "reg_reaberturas_satisf": regressao_linear(df["Reaberturas"], df["Satisfacao"]),
        "q11": q11_correlacoes(df),
        "q12": q12_proporcoes(df, limite_tempo),
        "reabertos": satisfacao_reabertos(df),
        "q13": q13_amostragem(df, tamanho_amostra, semente),
        "q14": q14_outliers(df),
        "testes": testes_hipoteses(df),
    }
