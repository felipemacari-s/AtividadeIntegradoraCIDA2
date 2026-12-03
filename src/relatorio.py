"""
relatorio.py
============
Monta o relatório analítico a partir dos resultados da análise.

O conteúdo é descrito uma única vez como uma lista de "blocos"
(título, parágrafo, tabela, figura, lista) e depois renderizado em:

  * DOCX completo   – com os gráficos já inseridos;
  * DOCX modelo     – com ESPAÇOS reservados para o autor inserir os gráficos;
  * Markdown (.md)  – versão leve para leitura no GitHub.

Biblioteca: python-docx
"""

from __future__ import annotations

import os
from datetime import date

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from graficos import FIGURAS

ANO = date.today().year
FONTE_FIG = f"Fonte: Elaborado pelo autor ({ANO})."


# --------------------------------------------------------------------------
# Formatação de números no padrão brasileiro
# --------------------------------------------------------------------------
def br(valor, casas: int = 2) -> str:
    if isinstance(valor, (list, tuple)):
        return ", ".join(br(v, casas) for v in valor)
    if isinstance(valor, str):
        return valor
    txt = f"{valor:,.{casas}f}"
    return txt.replace(",", "X").replace(".", ",").replace("X", ".")


def pval(p: float) -> str:
    return "< 0,001" if p < 0.001 else br(p, 3)


def _df_formatado(df: pd.DataFrame, casas: int = 2, indice: bool = True) -> pd.DataFrame:
    d = df.reset_index() if indice else df.copy()
    d.columns = [str(c).replace("\n", " ") for c in d.columns]
    for c in d.columns:
        d[c] = [br(v, casas) if isinstance(v, float) else str(v).replace("\n", " ")
                for v in d[c]]
    return d


# --------------------------------------------------------------------------
# Construção do conteúdo
# --------------------------------------------------------------------------
def montar_conteudo(r: dict, autor: str) -> list[tuple]:
    df = r["df"]
    m = r["q4"]
    q5 = r["q5"]
    lim = r["limite_tempo"]
    q12 = r["q12"].set_index("Indicador")
    pares = r["q11"]["pares"].set_index("Par")
    prio = r["q4_prioridade"]
    cat = r["perfil_categoria"]
    canal = r["perfil_canal"]
    reg_it = r["reg_interacoes_tempo"]
    reg_rs = r["reg_reaberturas_satisf"]
    q13 = r["q13"]
    comp = q13["comparacao"]
    semanal = r["q6_semanal"]
    testes = r["testes"]
    reab = df[df["Reaberturas"] > 0]
    nao_reab = df[df["Reaberturas"] == 0]

    cat_lenta = cat["Tempo (min)"].idxmax()
    cat_rapida = cat["Tempo (min)"].idxmin()
    canal_lento = canal["Tempo (min)"].idxmax()
    canal_rapido = canal["Tempo (min)"].idxmin()
    razao_alta_baixa = prio.loc["Alta", "Média"] / prio.loc["Baixa", "Média"]

    B: list[tuple] = []
    add = B.append

    # ---------------- Capa ----------------
    add(("capa", "Relatório Analítico – Sistema de Chamados de Suporte",
         ["Ciências de Dados – Atividade Integradora II",
          f"Autor(a): {autor}",
          f"Data: {date.today():%d/%m/%Y}"]))

    # ---------------- 1. Introdução ----------------
    add(("h1", "1. Introdução"))
    add(("p", "Uma empresa de tecnologia identificou que determinados tipos de chamados de suporte "
              "apresentam tempo de atendimento elevado e que usuários que precisam reabrir chamados "
              "tendem a apresentar menor satisfação. Este relatório analisa os dados históricos "
              f"disponibilizados ({len(df)} chamados) para responder à pergunta da gestão:"))
    add(("destaque", "Quais características dos chamados estão relacionadas ao aumento do tempo de "
                     "atendimento e à redução da satisfação dos usuários?"))

    add(("h1", "2. Metodologia"))
    add(("p", "A análise foi desenvolvida em Python, utilizando as bibliotecas pandas (organização "
              "dos dados), numpy, math e statistics (cálculos matemáticos), scipy.stats (testes "
              "estatísticos, correlações e regressão) e matplotlib (gráficos). As etapas foram:"))
    add(("lista", [
        "classificação das variáveis e escalas de medição;",
        "estatística descritiva (frequências, proporções, tendência central e dispersão);",
        "análise da distribuição (histograma, assimetria e teste de normalidade de Shapiro-Wilk);",
        "série temporal com base na data de abertura;",
        "análise gráfica (linhas, histograma, boxplot e dispersão);",
        "correlação de Pearson e de Spearman e regressão linear simples;",
        "testes de hipóteses (Kruskal-Wallis e Mann-Whitney) com nível de significância de 5%;",
        "amostragem (aleatória simples e estratificada) e detecção de valores atípicos (IQR e Z-score).",
    ]))
    add(("nota", "Observação: a planilha original não possui a data de abertura, exigida na questão 6. "
                 "Foi incluída a coluna Data_Abertura com datas de dias úteis de novembro/2026, "
                 "seguindo a ordem numérica dos chamados. Essas datas são ilustrativas e devem ser "
                 "substituídas pelas datas reais do sistema (arquivo dados/chamados.csv)."))

    add(("h2", "2.1 Base de dados"))
    base = df.copy()
    base["Data_Abertura"] = base["Data_Abertura"].dt.strftime("%d/%m/%Y")
    base = base.rename(columns={"Data_Abertura": "Abertura", "Interacoes": "Interações",
                                "Tempo_min": "Tempo (min)", "Satisfacao": "Satisfação"})
    add(("tabela", "Base de dados dos chamados de suporte", base, False))

    # ---------------- 3. Resultados ----------------
    add(("h1", "3. Resultados"))

    # Q1
    add(("h2", "3.1 Identificação das variáveis (Questão 1)"))
    add(("tabela", "Classificação das variáveis", r["q1"], False))
    add(("p", "As variáveis categóricas (Categoria, Prioridade e Canal) descrevem qualidades do "
              "chamado; Prioridade é ordinal, pois possui ordem natural. As quantitativas "
              "(Interações, Reaberturas, Tempo e Satisfação) são numéricas. A Satisfação é, a rigor, "
              "ordinal (escala de 1 a 5), mas foi tratada como quantitativa discreta para permitir "
              "médias e correlações – por isso também foi calculada a correlação de Spearman, "
              "adequada a dados ordinais."))

    # Q2
    add(("h2", "3.2 Chamados por categoria (Questão 2)"))
    add(("tabela", "Quantidade e proporção de chamados por categoria", r["q2"], True))
    q2 = r["q2"]
    add(("p", f"Login, Sistema e Pagamento concentram {q2.loc['Login', 'Quantidade']} chamados cada "
              f"({br(q2.loc['Login', 'Proporção (%)'], 2)}%), e Relatório possui "
              f"{q2.loc['Relatório', 'Quantidade']} ({br(q2.loc['Relatório', 'Proporção (%)'], 2)}%). "
              "A demanda é bem distribuída entre as categorias, ou seja, o problema de tempo "
              "elevado não se explica pelo volume, mas pelas características de cada tipo de chamado."))
    add(("fig", "categoria"))

    # Q3
    add(("h2", "3.3 Chamados por prioridade (Questão 3)"))
    add(("tabela", "Proporção de chamados por prioridade", r["q3"], True))
    add(("p", f"A prioridade Alta é a mais frequente ({br(r['q3'].loc['Alta', 'Proporção (%)'], 2)}%), "
              f"seguida de Média ({br(r['q3'].loc['Média', 'Proporção (%)'], 2)}%) e Baixa "
              f"({br(r['q3'].loc['Baixa', 'Proporção (%)'], 2)}%). Quase metade da demanda é crítica, "
              "o que exige atenção especial da equipe."))
    add(("fig", "prioridade"))
    add(("tabela", "Proporção de chamados por canal de atendimento", r["canal"], True))

    # Q4
    add(("h2", "3.4 Medidas estatísticas do tempo de atendimento (Questão 4)"))
    medidas = pd.DataFrame({"Medida": list(m.keys()),
                            "Valor": [br(v) if not isinstance(v, int) else str(v) for v in m.values()]})
    add(("tabela", "Medidas de tendência central e dispersão do tempo de atendimento (min)",
         medidas, False))
    add(("p", f"O tempo médio de atendimento é de {br(m['Média'])} min e a mediana de "
              f"{br(m['Mediana'])} min. Os tempos variam de {br(m['Mínimo'], 0)} a "
              f"{br(m['Máximo'], 0)} min (amplitude de {br(m['Amplitude'], 0)} min). O desvio-padrão "
              f"de {br(m['Desvio-padrão (amostral)'])} min e o coeficiente de variação de "
              f"{br(m['Coef. de variação (%)'], 1)}% indicam ALTA dispersão (CV > 30%): o tempo "
              "depende fortemente do tipo de chamado, e a média isolada não representa bem o grupo."))
    add(("tabela", "Tempo de atendimento (min) por prioridade", prio, True))
    add(("p", f"Chamados de prioridade Alta levam, em média, {br(prio.loc['Alta', 'Média'], 0)} min – "
              f"cerca de {br(razao_alta_baixa, 1)} vezes o tempo dos de prioridade Baixa "
              f"({br(prio.loc['Baixa', 'Média'], 1)} min)."))
    add(("tabela", "Tempo de atendimento (min) por categoria", r["q4_categoria"], True))

    # Q5
    add(("h2", "3.5 Distribuição do tempo de atendimento (Questões 5 e 7)"))
    add(("p", f"A média ({br(m['Média'])}) é maior que a mediana ({br(m['Mediana'])}), e o coeficiente "
              f"de assimetria é {br(q5['assimetria'])}: a distribuição é {q5['forma']}, com cauda "
              "formada pelos chamados longos de prioridade Alta. A curtose negativa "
              f"({br(m['Curtose (excesso)'])}) indica distribuição achatada (platicúrtica), "
              "sem concentração em torno de um valor central. O histograma (construído com "
              f"{q5['classes_sturges']} classes, regra de Sturges) mostra concentração de chamados "
              "curtos na primeira classe e um segundo grupo de chamados longos nas classes finais – "
              "comportamento típico de dados formados por grupos diferentes (prioridades)."))
    add(("p", f"No teste de Shapiro-Wilk obteve-se W = {br(q5['shapiro_W'], 3)} e "
              f"p = {pval(q5['shapiro_p'])}. "
              + ("Como p > 0,05, não se rejeita a hipótese de normalidade; porém, com apenas "
                 f"{m['n']} observações o teste tem baixo poder, e por isso foram priorizados "
                 "testes não paramétricos."
                 if q5["normal_5pct"] else
                 "Como p < 0,05, rejeita-se a normalidade; por isso foram usados testes não paramétricos.")))
    add(("fig", "histograma"))

    # Q6
    add(("h2", "3.6 Evolução dos chamados no período (Questão 6)"))
    add(("tabela", "Resumo semanal dos chamados", semanal, True))
    s_ch = semanal["Chamados"].tolist()
    s_t = semanal["Tempo médio (min)"].tolist()
    add(("p", f"O volume semanal passou de {s_ch[0]} para {s_ch[-1]} chamados e o tempo médio subiu "
              f"de {br(s_t[0], 1)} para {br(s_t[-1], 1)} min, enquanto a satisfação média caiu de "
              f"{br(semanal['Satisfação média'].iloc[0])} para {br(semanal['Satisfação média'].iloc[-1])}. "
              "Há tendência de crescimento da demanda e de piora do serviço ao longo do período "
              "(lembrando que as datas são ilustrativas)."))
    add(("fig", "linha_diaria"))
    add(("fig", "linha_semanal"))
    add(("fig", "linha_tempo"))

    # Q8
    add(("h2", "3.7 Boxplot por prioridade (Questão 8)"))
    kw = testes.iloc[0]
    add(("p", "O boxplot evidencia que as três caixas não se sobrepõem: os tempos de prioridade Baixa "
              f"ficam entre {br(prio.loc['Baixa', 'Mínimo'], 0)} e {br(prio.loc['Baixa', 'Máximo'], 0)} min, "
              f"os de Média entre {br(prio.loc['Média', 'Mínimo'], 0)} e {br(prio.loc['Média', 'Máximo'], 0)} min "
              f"e os de Alta entre {br(prio.loc['Alta', 'Mínimo'], 0)} e {br(prio.loc['Alta', 'Máximo'], 0)} min. "
              "A prioridade Alta também apresenta a maior variabilidade "
              f"(desvio de {br(prio.loc['Alta', 'Desvio'])} min). O teste de Kruskal-Wallis "
              f"(H = {br(kw['Estatística'])}; p = {pval(kw['p-valor'])}) confirma que a diferença entre "
              "prioridades é estatisticamente significativa."))
    add(("fig", "boxplot"))

    # Q9 / Q10
    add(("h2", "3.8 Dispersão: interações × tempo (Questão 9)"))
    add(("p", f"Há relação linear positiva muito forte (r = {br(reg_it['r'], 3)}). A reta ajustada é "
              f"Tempo ≈ {br(reg_it['inclinacao'], 2)} × Interações {'+' if reg_it['intercepto'] >= 0 else '−'} "
              f"{br(abs(reg_it['intercepto']), 2)}: cada interação adicional acrescenta cerca de "
              f"{br(reg_it['inclinacao'], 1)} min ao atendimento. O número de interações explica "
              f"{br(reg_it['r2'] * 100, 1)}% (R²) da variação do tempo."))
    add(("fig", "disp_int_tempo"))

    add(("h2", "3.9 Dispersão: reaberturas × satisfação (Questão 10)"))
    add(("p", f"Há relação linear negativa muito forte (r = {br(reg_rs['r'], 3)}). Cada reabertura "
              f"reduz a satisfação em aproximadamente {br(abs(reg_rs['inclinacao']), 2)} ponto. "
              "Chamados sem reabertura têm satisfação 4 ou 5, enquanto os com 3 reaberturas "
              "recebem nota 1 – confirmando a percepção da gestão."))
    add(("fig", "disp_reab_sat"))

    # Q11
    add(("h2", "3.10 Correlações entre as variáveis quantitativas (Questão 11)"))
    add(("tabela", "Matriz de correlação de Pearson", r["q11"]["pearson"].round(3), True))
    pares_fmt = r["q11"]["pares"].copy()
    pares_fmt["p-valor (r)"] = [pval(p) for p in pares_fmt["p-valor (r)"]]
    add(("tabela", "Correlações por par de variáveis", pares_fmt, False))
    r_abs = r["q11"]["pares"]["Pearson r"].abs()
    add(("p", f"Os coeficientes variam de |r| = {br(r_abs.min(), 2)} a {br(r_abs.max(), 2)}; "
              f"{(r['q11']['pares']['Significativa (5%)'] == 'Sim').sum()} de {len(r_abs)} pares são "
              "significativos a 5%. "
              "Interações, Reaberturas e Tempo crescem juntos (correlação positiva) e todos se "
              "relacionam negativamente com a Satisfação. A correlação mais forte é entre Tempo e "
              f"Satisfação (r = {br(pares.loc['Tempo (min) × Satisfação', 'Pearson r'], 3)}). "
              "Os valores de Spearman, muito próximos aos de Pearson, confirmam o resultado "
              "mesmo considerando a Satisfação como ordinal."))
    add(("nota", "Atenção: correlação não implica causalidade. As variáveis estão interligadas – "
                 "um chamado complexo gera mais interações, mais reaberturas e mais tempo, e tudo isso "
                 "reduz a satisfação. Além disso, com n = 15 os coeficientes podem estar "
                 "superestimados; recomenda-se repetir a análise com a base completa."))
    add(("fig", "correlacao"))

    # Q12
    add(("h2", "3.11 Proporções de interesse (Questão 12)"))
    add(("p", f"Foi adotado o limite de {lim:g} min (2 horas) como referência de tempo elevado "
              "(parâmetro configurável no programa). O intervalo de confiança de 95% foi calculado "
              "pelo método de Wilson, adequado para amostras pequenas."))
    add(("tabela", "Proporções de chamados críticos", r["q12"], False))
    add(("p", f"{br(q12.iloc[1]['Proporção (%)'], 0)}% dos chamados foram reabertos ao menos uma vez e "
              f"{br(q12.iloc[2]['Proporção (%)'], 2)}% ultrapassaram {lim:g} min. Todos os chamados de "
              "prioridade Alta excederam esse limite. Os reabertos levaram em média "
              f"{br(reab['Tempo_min'].mean(), 1)} min e tiveram satisfação média de "
              f"{br(reab['Satisfacao'].mean())}, contra {br(nao_reab['Tempo_min'].mean(), 1)} min e "
              f"{br(nao_reab['Satisfacao'].mean())} dos não reabertos."))
    add(("fig", "reabertos"))

    # Testes
    add(("h2", "3.12 Testes de hipóteses complementares"))
    t = testes.copy()
    t["p-valor"] = [pval(p) for p in t["p-valor"]]
    add(("tabela", "Testes de hipóteses (α = 5%)", t, False))
    add(("p", "Foram usados testes não paramétricos, mais seguros para amostras pequenas. Todos os "
              "testes rejeitaram H0: o tempo difere entre prioridades e entre categorias, e chamados "
              "reabertos têm tempo maior e satisfação menor de forma estatisticamente significativa."))

    # Q13
    add(("h2", "3.13 Amostragem e representatividade (Questão 13)"))
    add(("p", f"Foram selecionadas duas amostras de {q13['aas'].shape[0]} chamados "
              f"({br(q13['aas'].shape[0] / len(df) * 100, 0)}% da base), "
              "com semente fixa (42) para reprodutibilidade: (a) amostra aleatória simples (AAS) e "
              "(b) amostra estratificada proporcional por prioridade."))
    add(("tabela", "Comparação entre população e amostras", comp, True))
    add(("p", "Chamados da AAS: " + ", ".join(map(str, q13["aas"]["Chamado"])) +
              ". Chamados da estratificada: " + ", ".join(map(str, q13["estratificada"]["Chamado"])) + "."))
    li, ls = q13["ic_media_aas"]
    dif_alta = (comp.loc['% Alta prioridade', 'Amostra aleatória simples']
                - comp.loc['% Alta prioridade', 'População'])
    representa = abs(dif_alta) <= 10
    add(("p", ("A AAS representou razoavelmente a população quanto à prioridade "
               if representa else
               "A AAS NÃO representou bem a população: sorteou "
               + ("poucos" if dif_alta < 0 else "muitos") + " chamados de prioridade Alta ")
              + f"({br(comp.loc['% Alta prioridade', 'Amostra aleatória simples'], 1)}% contra "
              f"{br(comp.loc['% Alta prioridade', 'População'], 1)}%); o tempo médio da amostra foi "
              f"{br(comp.loc['Tempo médio (min)', 'Amostra aleatória simples'])} min contra "
              f"{br(comp.loc['Tempo médio (min)', 'População'])} min na população, e a satisfação média "
              f"{br(comp.loc['Satisfação média', 'Amostra aleatória simples'])} contra "
              f"{br(comp.loc['Satisfação média', 'População'])}. "
              f"O teste t de uma amostra resultou em p = {pval(q13['t_p'])}"
              + (" (< 0,05), indicando diferença significativa em relação à média populacional. "
                 if q13["t_p"] < 0.05 else ". ")
              + f"O IC 95% da média pela AAS foi de {br(li, 1)} a {br(ls, 1)} min (com correção para "
              "população finita). Já a amostra estratificada manteve a proporção de prioridades e "
              "tende a ficar mais próxima dos valores reais. Conclusão: como o tempo depende "
              "fortemente da prioridade e a base é pequena, a amostragem estratificada é a mais "
              "indicada; em amostras pequenas, a AAS pode, por acaso, distorcer os resultados."))

    # Q14
    add(("h2", "3.14 Valores atípicos (Questão 14)"))
    add(("tabela", "Detecção de outliers – critério de Tukey (IQR) e Z-score", r["q14"]["geral"], False))
    add(("tabela", "Outliers do tempo dentro de cada prioridade", r["q14"]["por_prioridade"], False))
    g14 = r["q14"]["geral"]
    sem_out = ((g14["Outliers IQR (chamados)"] == "Nenhum").all()
               and (r["q14"]["por_prioridade"]["Outliers"] == "Nenhum").all())
    ext = df.loc[df["Tempo_min"].idxmax()]
    add(("p", ("Nenhum valor atípico foi encontrado pelo critério de Tukey (1,5 × IQR), nem na base "
               "geral, nem dentro de cada prioridade. " if sem_out else
               "Foram encontrados valores atípicos (ver tabelas acima), que devem ser verificados "
               "quanto a erro de registro antes de qualquer exclusão. ")
              + f"O caso mais extremo é o chamado {ext['Chamado']} ({ext['Tempo_min']} min, "
              f"{ext['Interacoes']} interações, {ext['Reaberturas']} reaberturas e satisfação "
              f"{ext['Satisfacao']}). Esses tempos altos não são erros, mas casos críticos coerentes "
              "com o perfil (prioridade Alta, muitas interações e reaberturas); por isso devem ser "
              "mantidos na análise e tratados como alvo de melhoria, não descartados."))

    # ---------------- 4. Padrões ----------------
    add(("h1", "4. Identificação de padrões"))
    add(("tabela", "Perfil médio por categoria", cat, True))
    add(("tabela", "Perfil médio por canal", canal, True))
    add(("fig", "perfil_categoria"))
    add(("lista", [
        f"Prioridade: é o fator que mais separa os tempos – Alta ({br(prio.loc['Alta', 'Média'], 0)} min) "
        f"> Média ({br(prio.loc['Média', 'Média'], 0)} min) > Baixa ({br(prio.loc['Baixa', 'Média'], 1)} min).",
        f"Categoria: {cat_lenta} é a mais crítica (tempo médio de {br(cat.loc[cat_lenta, 'Tempo (min)'], 0)} min "
        f"e satisfação {br(cat.loc[cat_lenta, 'Satisfação'])}); {cat_rapida} é a mais simples "
        f"({br(cat.loc[cat_rapida, 'Tempo (min)'], 1)} min e satisfação {br(cat.loc[cat_rapida, 'Satisfação'])}).",
        f"Canal: {canal_lento} concentra os chamados mais longos ({br(canal.loc[canal_lento, 'Tempo (min)'], 1)} min, "
        f"satisfação {br(canal.loc[canal_lento, 'Satisfação'])}) e {canal_rapido} os mais rápidos "
        f"({br(canal.loc[canal_rapido, 'Tempo (min)'], 1)} min, satisfação {br(canal.loc[canal_rapido, 'Satisfação'])}). "
        "O canal reflete a gravidade do problema (casos graves são levados ao telefone), "
        "não sendo necessariamente a causa da demora.",
        "Interações e reaberturas: quanto mais interações e reaberturas, maior o tempo e menor a "
        "satisfação – indicam que o problema não foi resolvido no primeiro contato.",
        "Ciclo identificado: chamado complexo → mais interações → reabertura → mais tempo → menor satisfação.",
    ]))

    # ---------------- 5. Conclusões ----------------
    add(("h1", "5. Conclusões"))
    add(("p", "Respondendo à pergunta da gestão, as características relacionadas ao aumento do tempo de "
              "atendimento e à redução da satisfação são:"))
    add(("lista", [
        "prioridade Alta;",
        f"categorias {cat_lenta} e Sistema;",
        "canal Telefone (associado aos casos mais graves);",
        "maior número de interações;",
        "ocorrência de reaberturas – o fator que o usuário mais percebe.",
    ]))
    add(("p", "Chamados de Login, prioridade Baixa e abertos pelo Portal são resolvidos rapidamente e "
              "com satisfação máxima. Reduzir reaberturas (resolver no primeiro contato) e priorizar "
              "chamados de Pagamento/Sistema de prioridade Alta são as ações com maior potencial de "
              "melhorar a satisfação dos usuários."))
    add(("nota", "Limitações: base pequena (n = 15), datas de abertura ilustrativas e satisfação em escala "
                 "ordinal. Recomenda-se validar as conclusões com a base histórica completa."))

    # ---------------- 6. Propostas ----------------
    add(("h1", "6. Propostas de melhoria para o sistema (Questão 16)"))
    propostas = [
        ("6.1 Novos indicadores",
         ["Taxa de reabertura (% de chamados reabertos) – meta inicial: < 20%;",
          "FCR – resolução no primeiro contato;",
          "Tempo médio e mediano de atendimento por prioridade, categoria e canal;",
          "Média de interações por chamado;",
          "CSAT – satisfação média e % de notas ≤ 2;",
          "Backlog (chamados em aberto) e volume diário/semanal."]),
        ("6.2 Alertas para chamados críticos",
         [f"Alerta quando um chamado de prioridade Alta ultrapassar {lim:g} min ou 80% do SLA;",
          "Alerta na 1ª reabertura, encaminhando o chamado para um analista sênior;",
          "Alerta quando o número de interações passar de 5 (risco de tempo elevado);",
          "Pesquisa ativa com o usuário que avaliou o atendimento com nota ≤ 2."]),
        ("6.3 Filtros",
         ["Filtros por categoria, prioridade, canal, período, status e analista responsável;",
          "Filtro rápido de \"chamados reabertos\" e \"fora do SLA\";",
          "Filtro por faixa de satisfação e por número de interações."]),
        ("6.4 Dashboards",
         ["Painel operacional em tempo real: fila, chamados em risco de SLA, reabertos;",
          "Painel gerencial: indicadores de KPI, série temporal, boxplot por prioridade e "
          "correlações (modelo apresentado na Figura do Dashboard);",
          "Atualização automática a partir do banco de dados do sistema."]),
        ("6.5 Classificação automática de chamados",
         ["Classificar categoria e prioridade automaticamente pelo texto do chamado "
          "(processamento de linguagem natural / aprendizado de máquina);",
          "Prever o risco de reabertura e de tempo elevado no momento da abertura, usando "
          "categoria, canal e prioridade como variáveis de entrada;",
          "Encaminhar automaticamente chamados de Pagamento/Sistema de prioridade Alta à equipe especializada."]),
        ("6.6 Indicadores de SLA",
         ["SLA sugerido (com base nos dados): Baixa ≤ 60 min, Média ≤ 120 min, Alta ≤ 240 min;",
          "% de chamados atendidos dentro do SLA por prioridade (meta ≥ 90%);",
          "Tempo restante de SLA visível na tela do analista;",
          "Relatório mensal de violações de SLA com análise de causa."]),
    ]
    for titulo, itens in propostas:
        add(("h2", titulo))
        add(("lista", itens))

    # Dashboard
    add(("h1", "7. Dashboard-resumo"))
    add(("p", "O painel abaixo reúne os principais indicadores e gráficos da análise, servindo como "
              "protótipo do dashboard gerencial proposto."))
    add(("fig", "dashboard"))

    add(("h1", "Referências"))
    add(("lista", [
        "BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 9. ed. São Paulo: Saraiva, 2017.",
        "MONTGOMERY, D. C.; RUNGER, G. C. Estatística aplicada e probabilidade para engenheiros. "
        "6. ed. Rio de Janeiro: LTC, 2016.",
        "Documentação oficial: pandas, numpy, scipy e matplotlib (Python).",
    ]))
    return B


# --------------------------------------------------------------------------
# Renderização DOCX
# --------------------------------------------------------------------------
INFO_FIG = {chave: (titulo, questao) for chave, _, titulo, questao in FIGURAS}


def _sombrear(celula, cor_hex: str):
    tcPr = celula._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), cor_hex)
    tcPr.append(shd)


def _legenda(doc, texto: str, antes: bool = True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(texto)
    run.font.size = Pt(10)
    run.bold = antes
    p.paragraph_format.space_after = Pt(2 if antes else 10)
    p.paragraph_format.keep_with_next = antes  # título não fica separado da figura/tabela
    return p


def _tabela_docx(doc, df: pd.DataFrame):
    t = doc.add_table(rows=1, cols=len(df.columns))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    tam = Pt(8) if len(df.columns) > 6 else Pt(9)
    for i, c in enumerate(df.columns):
        cel = t.rows[0].cells[i]
        cel.text = ""
        run = cel.paragraphs[0].add_run(str(c))
        run.bold = True
        run.font.size = tam
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        _sombrear(cel, "2F5D8C")
    for _, linha in df.iterrows():
        cells = t.add_row().cells
        for i, v in enumerate(linha):
            cells[i].text = ""
            cells[i].paragraphs[0].add_run(str(v)).font.size = tam


def _espaco_figura(doc, numero: int, titulo: str, arquivo: str):
    """Quadro reservado para o autor colar o gráfico."""
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cel = t.rows[0].cells[0]
    cel.width = Cm(15)
    _sombrear(cel, "F2F2F2")
    p = cel.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for _ in range(5):
        p.add_run().add_break()
    run = p.add_run(f"[ ESPAÇO RESERVADO PARA A FIGURA {numero} ]")
    run.bold = True
    run.font.color.rgb = RGBColor(0x7A, 0x7A, 0x7A)
    p.add_run().add_break()
    r2 = p.add_run(f"Inserir: {titulo}\nArquivo sugerido: {arquivo}")
    r2.font.size = Pt(9)
    r2.italic = True
    r2.font.color.rgb = RGBColor(0x7A, 0x7A, 0x7A)
    for _ in range(5):
        p.add_run().add_break()


def gerar_docx(blocos, figs: dict, caminho: str, com_graficos: bool = True):
    doc = Document()
    estilo = doc.styles["Normal"]
    estilo.font.name = "Arial"
    estilo.font.size = Pt(11)
    for sec in doc.sections:
        sec.top_margin = sec.left_margin = Cm(3)
        sec.bottom_margin = sec.right_margin = Cm(2)

    n_fig = n_tab = 0
    for bloco in blocos:
        tipo = bloco[0]
        if tipo == "capa":
            for _ in range(6):
                doc.add_paragraph()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(bloco[1])
            run.bold = True
            run.font.size = Pt(20)
            run.font.color.rgb = RGBColor(0x2F, 0x5D, 0x8C)
            for linha in bloco[2]:
                q = doc.add_paragraph(linha)
                q.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if not com_graficos:
                q = doc.add_paragraph()
                q.alignment = WD_ALIGN_PARAGRAPH.CENTER
                rr = q.add_run("Versão modelo: os quadros cinza indicam onde inserir cada gráfico "
                               "(arquivos PNG na pasta 'saida/graficos').")
                rr.italic = True
                rr.font.size = Pt(9)
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        elif tipo == "h1":
            doc.add_heading(bloco[1], level=1)
        elif tipo == "h2":
            doc.add_heading(bloco[1], level=2)
        elif tipo == "p":
            p = doc.add_paragraph(bloco[1])
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        elif tipo == "destaque":
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(f"“{bloco[1]}”")
            run.italic = True
            run.bold = True
        elif tipo == "nota":
            p = doc.add_paragraph()
            run = p.add_run(bloco[1])
            run.italic = True
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(0x8A, 0x3B, 0x12)
        elif tipo == "lista":
            for item in bloco[1]:
                doc.add_paragraph(item, style="List Bullet")
        elif tipo == "tabela":
            n_tab += 1
            _, titulo, df, indice = bloco
            _legenda(doc, f"Tabela {n_tab} – {titulo}")
            _tabela_docx(doc, _df_formatado(df, indice=indice))
            _legenda(doc, FONTE_FIG, antes=False)
        elif tipo == "fig":
            n_fig += 1
            chave = bloco[1]
            titulo, _ = INFO_FIG[chave]
            _legenda(doc, f"Figura {n_fig} – {titulo}")
            if com_graficos:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.keep_with_next = True
                p.add_run().add_picture(figs[chave], width=Cm(15.5))
            else:
                _espaco_figura(doc, n_fig, titulo, os.path.basename(figs[chave]))
            _legenda(doc, FONTE_FIG, antes=False)
    doc.save(caminho)
    return caminho


# --------------------------------------------------------------------------
# Renderização Markdown
# --------------------------------------------------------------------------
def _tabela_md(df: pd.DataFrame) -> str:
    cab = "| " + " | ".join(df.columns) + " |"
    sep = "| " + " | ".join("---" for _ in df.columns) + " |"
    linhas = ["| " + " | ".join(str(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join([cab, sep, *linhas])


def gerar_markdown(blocos, figs: dict, caminho: str):
    base = os.path.dirname(os.path.abspath(caminho))
    out = []
    n_fig = n_tab = 0
    for bloco in blocos:
        tipo = bloco[0]
        if tipo == "capa":
            out += [f"# {bloco[1]}", "", *[f"**{l}**  " for l in bloco[2]], ""]
        elif tipo == "h1":
            out += [f"## {bloco[1]}", ""]
        elif tipo == "h2":
            out += [f"### {bloco[1]}", ""]
        elif tipo == "p":
            out += [bloco[1], ""]
        elif tipo == "destaque":
            out += [f"> **{bloco[1]}**", ""]
        elif tipo == "nota":
            out += [f"> ⚠️ *{bloco[1]}*", ""]
        elif tipo == "lista":
            out += [f"- {i}" for i in bloco[1]] + [""]
        elif tipo == "tabela":
            n_tab += 1
            _, titulo, df, indice = bloco
            out += [f"**Tabela {n_tab} – {titulo}**", "",
                    _tabela_md(_df_formatado(df, indice=indice)), "", f"*{FONTE_FIG}*", ""]
        elif tipo == "fig":
            n_fig += 1
            titulo, _ = INFO_FIG[bloco[1]]
            rel = os.path.relpath(figs[bloco[1]], base).replace(os.sep, "/")
            out += [f"**Figura {n_fig} – {titulo}**", "", f"![{titulo}]({rel})", "",
                    f"*{FONTE_FIG}*", ""]
    with open(caminho, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return caminho


def gerar_relatorios(r: dict, figs: dict, pasta: str, autor: str) -> dict:
    os.makedirs(pasta, exist_ok=True)
    blocos = montar_conteudo(r, autor)
    return {
        "docx_completo": gerar_docx(blocos, figs, os.path.join(pasta, "Relatorio_Analitico_Chamados.docx"), True),
        "docx_modelo": gerar_docx(blocos, figs, os.path.join(pasta, "Relatorio_Modelo_Espacos_Graficos.docx"), False),
        "markdown": gerar_markdown(blocos, figs, os.path.join(pasta, "Relatorio_Analitico_Chamados.md")),
    }
