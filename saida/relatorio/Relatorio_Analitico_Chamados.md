# Relatório Analítico – Sistema de Chamados de Suporte

**Ciências de Dados – Atividade Integradora II**  
**Autor(a): [Nome do(a) aluno(a)]**  
**Data: 03/12/2026**  

## 1. Introdução

Uma empresa de tecnologia identificou que determinados tipos de chamados de suporte apresentam tempo de atendimento elevado e que usuários que precisam reabrir chamados tendem a apresentar menor satisfação. Este relatório analisa os dados históricos disponibilizados (15 chamados) para responder à pergunta da gestão:

> **Quais características dos chamados estão relacionadas ao aumento do tempo de atendimento e à redução da satisfação dos usuários?**

## 2. Metodologia

A análise foi desenvolvida em Python, utilizando as bibliotecas pandas (organização dos dados), numpy, math e statistics (cálculos matemáticos), scipy.stats (testes estatísticos, correlações e regressão) e matplotlib (gráficos). As etapas foram:

- classificação das variáveis e escalas de medição;
- estatística descritiva (frequências, proporções, tendência central e dispersão);
- análise da distribuição (histograma, assimetria e teste de normalidade de Shapiro-Wilk);
- série temporal com base na data de abertura;
- análise gráfica (linhas, histograma, boxplot e dispersão);
- correlação de Pearson e de Spearman e regressão linear simples;
- testes de hipóteses (Kruskal-Wallis e Mann-Whitney) com nível de significância de 5%;
- amostragem (aleatória simples e estratificada) e detecção de valores atípicos (IQR e Z-score).

> ⚠️ *Observação: a planilha original não possui a data de abertura, exigida na questão 6. Foi incluída a coluna Data_Abertura com datas de dias úteis de novembro/2026, seguindo a ordem numérica dos chamados. Essas datas são ilustrativas e devem ser substituídas pelas datas reais do sistema (arquivo dados/chamados.csv).*

### 2.1 Base de dados

**Tabela 1 – Base de dados dos chamados de suporte**

| Chamado | Abertura | Categoria | Prioridade | Canal | Interações | Reaberturas | Tempo (min) | Satisfação |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1001 | 03/11/2026 | Login | Baixa | Portal | 2 | 0 | 35 | 5 |
| 1002 | 04/11/2026 | Sistema | Média | E-mail | 4 | 1 | 90 | 4 |
| 1003 | 05/11/2026 | Pagamento | Alta | Telefone | 7 | 2 | 180 | 2 |
| 1004 | 06/11/2026 | Login | Baixa | Portal | 1 | 0 | 25 | 5 |
| 1005 | 10/11/2026 | Sistema | Alta | Chat | 6 | 2 | 210 | 2 |
| 1006 | 11/11/2026 | Relatório | Média | E-mail | 3 | 0 | 75 | 4 |
| 1007 | 12/11/2026 | Pagamento | Alta | Telefone | 8 | 3 | 250 | 1 |
| 1008 | 12/11/2026 | Login | Média | Chat | 3 | 0 | 60 | 4 |
| 1009 | 13/11/2026 | Sistema | Baixa | Portal | 2 | 0 | 40 | 5 |
| 1010 | 17/11/2026 | Relatório | Alta | Chat | 5 | 1 | 150 | 3 |
| 1011 | 18/11/2026 | Pagamento | Média | E-mail | 5 | 1 | 130 | 3 |
| 1012 | 18/11/2026 | Login | Baixa | Portal | 1 | 0 | 30 | 5 |
| 1013 | 19/11/2026 | Sistema | Alta | Telefone | 9 | 3 | 280 | 1 |
| 1014 | 20/11/2026 | Relatório | Média | Chat | 4 | 1 | 110 | 3 |
| 1015 | 20/11/2026 | Pagamento | Alta | Telefone | 7 | 2 | 220 | 2 |

*Fonte: Elaborado pelo autor (2026).*

## 3. Resultados

### 3.1 Identificação das variáveis (Questão 1)

**Tabela 2 – Classificação das variáveis**

| Variável | Tipo | Escala de medição |
| --- | --- | --- |
| Chamado | Identificação/Temporal | Identificador (sem valor analítico) |
| Data_Abertura | Identificação/Temporal | Temporal (data) – usada na série temporal |
| Categoria | Categórica (qualitativa) | Nominal |
| Prioridade | Categórica (qualitativa) | Ordinal (Baixa < Média < Alta) |
| Canal | Categórica (qualitativa) | Nominal |
| Interacoes | Quantitativa | Discreta (contagem) |
| Reaberturas | Quantitativa | Discreta (contagem) |
| Tempo_min | Quantitativa | Contínua (razão, em minutos) |
| Satisfacao | Quantitativa | Discreta ordinal (escala 1 a 5) – tratada como quantitativa |

*Fonte: Elaborado pelo autor (2026).*

As variáveis categóricas (Categoria, Prioridade e Canal) descrevem qualidades do chamado; Prioridade é ordinal, pois possui ordem natural. As quantitativas (Interações, Reaberturas, Tempo e Satisfação) são numéricas. A Satisfação é, a rigor, ordinal (escala de 1 a 5), mas foi tratada como quantitativa discreta para permitir médias e correlações – por isso também foi calculada a correlação de Spearman, adequada a dados ordinais.

### 3.2 Chamados por categoria (Questão 2)

**Tabela 3 – Quantidade e proporção de chamados por categoria**

| Categoria | Quantidade | Proporção (%) | % Acumulada |
| --- | --- | --- | --- |
| Login | 4 | 26,67 | 26,67 |
| Sistema | 4 | 26,67 | 53,33 |
| Pagamento | 4 | 26,67 | 80,00 |
| Relatório | 3 | 20,00 | 100,00 |

*Fonte: Elaborado pelo autor (2026).*

Login, Sistema e Pagamento concentram 4 chamados cada (26,67%), e Relatório possui 3 (20,00%). A demanda é bem distribuída entre as categorias, ou seja, o problema de tempo elevado não se explica pelo volume, mas pelas características de cada tipo de chamado.

**Figura 1 – Quantidade e proporção de chamados por categoria**

![Quantidade e proporção de chamados por categoria](../graficos/01_chamados_por_categoria.png)

*Fonte: Elaborado pelo autor (2026).*

### 3.3 Chamados por prioridade (Questão 3)

**Tabela 4 – Proporção de chamados por prioridade**

| Prioridade | Quantidade | Proporção (%) | % Acumulada |
| --- | --- | --- | --- |
| Baixa | 4 | 26,67 | 26,67 |
| Média | 5 | 33,33 | 60,00 |
| Alta | 6 | 40,00 | 100,00 |

*Fonte: Elaborado pelo autor (2026).*

A prioridade Alta é a mais frequente (40,00%), seguida de Média (33,33%) e Baixa (26,67%). Quase metade da demanda é crítica, o que exige atenção especial da equipe.

**Figura 2 – Proporção de chamados por prioridade**

![Proporção de chamados por prioridade](../graficos/02_proporcao_por_prioridade.png)

*Fonte: Elaborado pelo autor (2026).*

**Tabela 5 – Proporção de chamados por canal de atendimento**

| Canal | Quantidade | Proporção (%) | % Acumulada |
| --- | --- | --- | --- |
| Portal | 4 | 26,67 | 26,67 |
| Telefone | 4 | 26,67 | 53,33 |
| Chat | 4 | 26,67 | 80,00 |
| E-mail | 3 | 20,00 | 100,00 |

*Fonte: Elaborado pelo autor (2026).*

### 3.4 Medidas estatísticas do tempo de atendimento (Questão 4)

**Tabela 6 – Medidas de tendência central e dispersão do tempo de atendimento (min)**

| Medida | Valor |
| --- | --- |
| n | 15 |
| Média | 125,67 |
| Mediana | 110,00 |
| Moda | Amodal |
| Mínimo | 25,00 |
| Máximo | 280,00 |
| Amplitude | 255,00 |
| Variância (amostral) | 7.292,38 |
| Desvio-padrão (amostral) | 85,40 |
| Coef. de variação (%) | 67,95 |
| Erro-padrão da média | 22,05 |
| Q1 (25%) | 50,00 |
| Q3 (75%) | 195,00 |
| Amplitude interquartil (IQR) | 145,00 |
| Assimetria | 0,46 |
| Curtose (excesso) | -1,12 |

*Fonte: Elaborado pelo autor (2026).*

O tempo médio de atendimento é de 125,67 min e a mediana de 110,00 min. Os tempos variam de 25 a 280 min (amplitude de 255 min). O desvio-padrão de 85,40 min e o coeficiente de variação de 68,0% indicam ALTA dispersão (CV > 30%): o tempo depende fortemente do tipo de chamado, e a média isolada não representa bem o grupo.

**Tabela 7 – Tempo de atendimento (min) por prioridade**

| Prioridade | n | Média | Mediana | Mínimo | Máximo | Desvio |
| --- | --- | --- | --- | --- | --- | --- |
| Baixa | 4 | 32,50 | 32,50 | 25 | 40 | 6,45 |
| Média | 5 | 93,00 | 90,00 | 60 | 130 | 27,75 |
| Alta | 6 | 215,00 | 215,00 | 150 | 280 | 46,80 |

*Fonte: Elaborado pelo autor (2026).*

Chamados de prioridade Alta levam, em média, 215 min – cerca de 6,6 vezes o tempo dos de prioridade Baixa (32,5 min).

**Tabela 8 – Tempo de atendimento (min) por categoria**

| Categoria | n | Média | Mediana | Mínimo | Máximo | Desvio |
| --- | --- | --- | --- | --- | --- | --- |
| Login | 4 | 37,50 | 32,50 | 25 | 60 | 15,55 |
| Pagamento | 4 | 195,00 | 200,00 | 130 | 250 | 51,96 |
| Relatório | 3 | 111,67 | 110,00 | 75 | 150 | 37,53 |
| Sistema | 4 | 155,00 | 150,00 | 40 | 280 | 109,70 |

*Fonte: Elaborado pelo autor (2026).*

### 3.5 Distribuição do tempo de atendimento (Questões 5 e 7)

A média (125,67) é maior que a mediana (110,00), e o coeficiente de assimetria é 0,46: a distribuição é levemente assimétrica à direita (positiva), com cauda formada pelos chamados longos de prioridade Alta. A curtose negativa (-1,12) indica distribuição achatada (platicúrtica), sem concentração em torno de um valor central. O histograma (construído com 5 classes, regra de Sturges) mostra concentração de chamados curtos na primeira classe e um segundo grupo de chamados longos nas classes finais – comportamento típico de dados formados por grupos diferentes (prioridades).

No teste de Shapiro-Wilk obteve-se W = 0,922 e p = 0,203. Como p > 0,05, não se rejeita a hipótese de normalidade; porém, com apenas 15 observações o teste tem baixo poder, e por isso foram priorizados testes não paramétricos.

**Figura 3 – Histograma do tempo de atendimento**

![Histograma do tempo de atendimento](../graficos/06_histograma_tempo.png)

*Fonte: Elaborado pelo autor (2026).*

### 3.6 Evolução dos chamados no período (Questão 6)

**Tabela 9 – Resumo semanal dos chamados**

| index | Chamados | Tempo médio (min) | Satisfação média | Total reaberturas |
| --- | --- | --- | --- | --- |
| Semana 1 (02/11–08/11) | 4 | 82,50 | 4,00 | 3 |
| Semana 2 (09/11–15/11) | 5 | 127,00 | 3,20 | 5 |
| Semana 3 (16/11–22/11) | 6 | 153,33 | 2,83 | 8 |

*Fonte: Elaborado pelo autor (2026).*

O volume semanal passou de 4 para 6 chamados e o tempo médio subiu de 82,5 para 153,3 min, enquanto a satisfação média caiu de 4,00 para 2,83. Há tendência de crescimento da demanda e de piora do serviço ao longo do período (lembrando que as datas são ilustrativas).

**Figura 4 – Evolução diária dos chamados abertos (gráfico de linhas)**

![Evolução diária dos chamados abertos (gráfico de linhas)](../graficos/03_linha_evolucao_diaria.png)

*Fonte: Elaborado pelo autor (2026).*

**Figura 5 – Evolução semanal do volume de chamados e do tempo médio**

![Evolução semanal do volume de chamados e do tempo médio](../graficos/04_linha_evolucao_semanal.png)

*Fonte: Elaborado pelo autor (2026).*

**Figura 6 – Tempo de atendimento ao longo do período**

![Tempo de atendimento ao longo do período](../graficos/05_linha_tempo_por_chamado.png)

*Fonte: Elaborado pelo autor (2026).*

### 3.7 Boxplot por prioridade (Questão 8)

O boxplot evidencia que as três caixas não se sobrepõem: os tempos de prioridade Baixa ficam entre 25 e 40 min, os de Média entre 60 e 130 min e os de Alta entre 150 e 280 min. A prioridade Alta também apresenta a maior variabilidade (desvio de 46,80 min). O teste de Kruskal-Wallis (H = 12,38; p = 0,002) confirma que a diferença entre prioridades é estatisticamente significativa.

**Figura 7 – Boxplot do tempo de atendimento por prioridade**

![Boxplot do tempo de atendimento por prioridade](../graficos/07_boxplot_tempo_prioridade.png)

*Fonte: Elaborado pelo autor (2026).*

### 3.8 Dispersão: interações × tempo (Questão 9)

Há relação linear positiva muito forte (r = 0,981). A reta ajustada é Tempo ≈ 33,10 × Interações − 22,19: cada interação adicional acrescenta cerca de 33,1 min ao atendimento. O número de interações explica 96,3% (R²) da variação do tempo.

**Figura 8 – Dispersão entre número de interações e tempo de atendimento**

![Dispersão entre número de interações e tempo de atendimento](../graficos/08_dispersao_interacoes_tempo.png)

*Fonte: Elaborado pelo autor (2026).*

### 3.9 Dispersão: reaberturas × satisfação (Questão 10)

Há relação linear negativa muito forte (r = -0,961). Cada reabertura reduz a satisfação em aproximadamente 1,26 ponto. Chamados sem reabertura têm satisfação 4 ou 5, enquanto os com 3 reaberturas recebem nota 1 – confirmando a percepção da gestão.

**Figura 9 – Dispersão entre reaberturas e satisfação**

![Dispersão entre reaberturas e satisfação](../graficos/09_dispersao_reaberturas_satisfacao.png)

*Fonte: Elaborado pelo autor (2026).*

### 3.10 Correlações entre as variáveis quantitativas (Questão 11)

**Tabela 10 – Matriz de correlação de Pearson**

| index | Interações | Reaberturas | Tempo (min) | Satisfação |
| --- | --- | --- | --- | --- |
| Interações | 1,00 | 0,96 | 0,98 | -0,98 |
| Reaberturas | 0,96 | 1,00 | 0,97 | -0,96 |
| Tempo (min) | 0,98 | 0,97 | 1,00 | -0,98 |
| Satisfação | -0,98 | -0,96 | -0,98 | 1,00 |

*Fonte: Elaborado pelo autor (2026).*

**Tabela 11 – Correlações por par de variáveis**

| Par | Pearson r | p-valor (r) | Spearman ρ | R² (%) | Interpretação | Significativa (5%) |
| --- | --- | --- | --- | --- | --- | --- |
| Interações × Reaberturas | 0,96 | < 0,001 | 0,96 | 92,70 | muito forte positiva | Sim |
| Interações × Tempo (min) | 0,98 | < 0,001 | 0,99 | 96,30 | muito forte positiva | Sim |
| Interações × Satisfação | -0,98 | < 0,001 | -0,98 | 95,80 | muito forte negativa | Sim |
| Reaberturas × Tempo (min) | 0,97 | < 0,001 | 0,95 | 94,70 | muito forte positiva | Sim |
| Reaberturas × Satisfação | -0,96 | < 0,001 | -0,95 | 92,30 | muito forte negativa | Sim |
| Tempo (min) × Satisfação | -0,98 | < 0,001 | -0,98 | 96,40 | muito forte negativa | Sim |

*Fonte: Elaborado pelo autor (2026).*

Os coeficientes variam de |r| = 0,96 a 0,98; 6 de 6 pares são significativos a 5%. Interações, Reaberturas e Tempo crescem juntos (correlação positiva) e todos se relacionam negativamente com a Satisfação. A correlação mais forte é entre Tempo e Satisfação (r = -0,982). Os valores de Spearman, muito próximos aos de Pearson, confirmam o resultado mesmo considerando a Satisfação como ordinal.

> ⚠️ *Atenção: correlação não implica causalidade. As variáveis estão interligadas – um chamado complexo gera mais interações, mais reaberturas e mais tempo, e tudo isso reduz a satisfação. Além disso, com n = 15 os coeficientes podem estar superestimados; recomenda-se repetir a análise com a base completa.*

**Figura 10 – Matriz de correlação de Pearson**

![Matriz de correlação de Pearson](../graficos/10_matriz_correlacao.png)

*Fonte: Elaborado pelo autor (2026).*

### 3.11 Proporções de interesse (Questão 12)

Foi adotado o limite de 120 min (2 horas) como referência de tempo elevado (parâmetro configurável no programa). O intervalo de confiança de 95% foi calculado pelo método de Wilson, adequado para amostras pequenas.

**Tabela 12 – Proporções de chamados críticos**

| Indicador | Quantidade | Total | Proporção (%) | IC 95% (Wilson) |
| --- | --- | --- | --- | --- |
| Prioridade Alta | 6 | 15 | 40,00 | 19.8% – 64.3% |
| Chamados reabertos (≥ 1 reabertura) | 9 | 15 | 60,00 | 35.7% – 80.2% |
| Tempo acima de 120 min | 7 | 15 | 46,67 | 24.8% – 69.9% |
| Satisfação baixa (≤ 2) | 5 | 15 | 33,33 | 15.2% – 58.3% |
| Alta prioridade E tempo > 120 min | 6 | 15 | 40,00 | 19.8% – 64.3% |

*Fonte: Elaborado pelo autor (2026).*

60% dos chamados foram reabertos ao menos uma vez e 46,67% ultrapassaram 120 min. Todos os chamados de prioridade Alta excederam esse limite. Os reabertos levaram em média 180,0 min e tiveram satisfação média de 2,33, contra 44,2 min e 4,67 dos não reabertos.

**Figura 11 – Comparação entre chamados reabertos e não reabertos**

![Comparação entre chamados reabertos e não reabertos](../graficos/12_reabertos_vs_nao_reabertos.png)

*Fonte: Elaborado pelo autor (2026).*

### 3.12 Testes de hipóteses complementares

**Tabela 13 – Testes de hipóteses (α = 5%)**

| Hipótese (H1) | Teste | Estatística | p-valor | Conclusão (α = 5%) |
| --- | --- | --- | --- | --- |
| Tempo de atendimento difere entre prioridades? | Kruskal-Wallis | 12,38 | 0,002 | Rejeita H0 – diferença significativa |
| Tempo de atendimento difere entre categorias? | Kruskal-Wallis | 8,78 | 0,032 | Rejeita H0 – diferença significativa |
| Satisfação de chamados reabertos é menor? | Mann-Whitney (unilateral) | 1,00 | 0,001 | Rejeita H0 – diferença significativa |
| Tempo de chamados reabertos é maior? | Mann-Whitney (unilateral) | 54,00 | < 0,001 | Rejeita H0 – diferença significativa |

*Fonte: Elaborado pelo autor (2026).*

Foram usados testes não paramétricos, mais seguros para amostras pequenas. Todos os testes rejeitaram H0: o tempo difere entre prioridades e entre categorias, e chamados reabertos têm tempo maior e satisfação menor de forma estatisticamente significativa.

### 3.13 Amostragem e representatividade (Questão 13)

Foram selecionadas duas amostras de 6 chamados (40% da base), com semente fixa (42) para reprodutibilidade: (a) amostra aleatória simples (AAS) e (b) amostra estratificada proporcional por prioridade.

**Tabela 14 – Comparação entre população e amostras**

| index | População | Amostra aleatória simples | Amostra estratificada |
| --- | --- | --- | --- |
| n | 15,00 | 6,00 | 6,00 |
| Tempo médio (min) | 125,67 | 73,33 | 112,50 |
| Desvio tempo (min) | 85,40 | 48,34 | 90,54 |
| Satisfação média | 3,27 | 4,17 | 3,33 |
| % Alta prioridade | 40,00 | 16,70 | 33,30 |
| % Reabertos | 60,00 | 33,30 | 50,00 |

*Fonte: Elaborado pelo autor (2026).*

Chamados da AAS: 1001, 1006, 1009, 1010, 1012, 1014. Chamados da estratificada: 1003, 1004, 1007, 1008, 1011, 1012.

A AAS NÃO representou bem a população: sorteou poucos chamados de prioridade Alta (16,7% contra 40,0%); o tempo médio da amostra foi 73,33 min contra 125,67 min na população, e a satisfação média 4,17 contra 3,27. O teste t de uma amostra resultou em p = 0,045 (< 0,05), indicando diferença significativa em relação à média populacional. O IC 95% da média pela AAS foi de 32,7 a 114,0 min (com correção para população finita). Já a amostra estratificada manteve a proporção de prioridades e tende a ficar mais próxima dos valores reais. Conclusão: como o tempo depende fortemente da prioridade e a base é pequena, a amostragem estratificada é a mais indicada; em amostras pequenas, a AAS pode, por acaso, distorcer os resultados.

### 3.14 Valores atípicos (Questão 14)

**Tabela 15 – Detecção de outliers – critério de Tukey (IQR) e Z-score**

| Variável | Limite inferior | Limite superior | Outliers IQR (chamados) | |Z| > 2 (chamados) |
| --- | --- | --- | --- | --- |
| Interações | -3,50 | 12,50 | Nenhum | Nenhum |
| Reaberturas | -3,00 | 5,00 | Nenhum | Nenhum |
| Tempo (min) | -167,50 | 412,50 | Nenhum | Nenhum |
| Satisfação | -1,75 | 8,25 | Nenhum | Nenhum |

*Fonte: Elaborado pelo autor (2026).*

**Tabela 16 – Outliers do tempo dentro de cada prioridade**

| Prioridade | Limite inferior | Limite superior | Outliers |
| --- | --- | --- | --- |
| Baixa | 17,50 | 47,50 | Nenhum |
| Média | 22,50 | 162,50 | Nenhum |
| Alta | 105,00 | 325,00 | Nenhum |

*Fonte: Elaborado pelo autor (2026).*

Nenhum valor atípico foi encontrado pelo critério de Tukey (1,5 × IQR), nem na base geral, nem dentro de cada prioridade. O caso mais extremo é o chamado 1013 (280 min, 9 interações, 3 reaberturas e satisfação 1). Esses tempos altos não são erros, mas casos críticos coerentes com o perfil (prioridade Alta, muitas interações e reaberturas); por isso devem ser mantidos na análise e tratados como alvo de melhoria, não descartados.

## 4. Identificação de padrões

**Tabela 17 – Perfil médio por categoria**

| Categoria | n | Interações | Reaberturas | Tempo (min) | Satisfação |
| --- | --- | --- | --- | --- | --- |
| Login | 4 | 1,75 | 0,00 | 37,50 | 4,75 |
| Pagamento | 4 | 6,75 | 2,00 | 195,00 | 2,00 |
| Relatório | 3 | 4,00 | 0,67 | 111,67 | 3,33 |
| Sistema | 4 | 5,25 | 1,50 | 155,00 | 3,00 |

*Fonte: Elaborado pelo autor (2026).*

**Tabela 18 – Perfil médio por canal**

| Canal | n | Interações | Reaberturas | Tempo (min) | Satisfação |
| --- | --- | --- | --- | --- | --- |
| Chat | 4 | 4,50 | 1,00 | 132,50 | 3,00 |
| E-mail | 3 | 4,00 | 0,67 | 98,33 | 3,67 |
| Portal | 4 | 1,50 | 0,00 | 32,50 | 5,00 |
| Telefone | 4 | 7,75 | 2,50 | 232,50 | 1,50 |

*Fonte: Elaborado pelo autor (2026).*

**Figura 12 – Tempo médio e satisfação média por categoria**

![Tempo médio e satisfação média por categoria](../graficos/11_perfil_por_categoria.png)

*Fonte: Elaborado pelo autor (2026).*

- Prioridade: é o fator que mais separa os tempos – Alta (215 min) > Média (93 min) > Baixa (32,5 min).
- Categoria: Pagamento é a mais crítica (tempo médio de 195 min e satisfação 2,00); Login é a mais simples (37,5 min e satisfação 4,75).
- Canal: Telefone concentra os chamados mais longos (232,5 min, satisfação 1,50) e Portal os mais rápidos (32,5 min, satisfação 5,00). O canal reflete a gravidade do problema (casos graves são levados ao telefone), não sendo necessariamente a causa da demora.
- Interações e reaberturas: quanto mais interações e reaberturas, maior o tempo e menor a satisfação – indicam que o problema não foi resolvido no primeiro contato.
- Ciclo identificado: chamado complexo → mais interações → reabertura → mais tempo → menor satisfação.

## 5. Conclusões

Respondendo à pergunta da gestão, as características relacionadas ao aumento do tempo de atendimento e à redução da satisfação são:

- prioridade Alta;
- categorias Pagamento e Sistema;
- canal Telefone (associado aos casos mais graves);
- maior número de interações;
- ocorrência de reaberturas – o fator que o usuário mais percebe.

Chamados de Login, prioridade Baixa e abertos pelo Portal são resolvidos rapidamente e com satisfação máxima. Reduzir reaberturas (resolver no primeiro contato) e priorizar chamados de Pagamento/Sistema de prioridade Alta são as ações com maior potencial de melhorar a satisfação dos usuários.

> ⚠️ *Limitações: base pequena (n = 15), datas de abertura ilustrativas e satisfação em escala ordinal. Recomenda-se validar as conclusões com a base histórica completa.*

## 6. Propostas de melhoria para o sistema (Questão 16)

### 6.1 Novos indicadores

- Taxa de reabertura (% de chamados reabertos) – meta inicial: < 20%;
- FCR – resolução no primeiro contato;
- Tempo médio e mediano de atendimento por prioridade, categoria e canal;
- Média de interações por chamado;
- CSAT – satisfação média e % de notas ≤ 2;
- Backlog (chamados em aberto) e volume diário/semanal.

### 6.2 Alertas para chamados críticos

- Alerta quando um chamado de prioridade Alta ultrapassar 120 min ou 80% do SLA;
- Alerta na 1ª reabertura, encaminhando o chamado para um analista sênior;
- Alerta quando o número de interações passar de 5 (risco de tempo elevado);
- Pesquisa ativa com o usuário que avaliou o atendimento com nota ≤ 2.

### 6.3 Filtros

- Filtros por categoria, prioridade, canal, período, status e analista responsável;
- Filtro rápido de "chamados reabertos" e "fora do SLA";
- Filtro por faixa de satisfação e por número de interações.

### 6.4 Dashboards

- Painel operacional em tempo real: fila, chamados em risco de SLA, reabertos;
- Painel gerencial: indicadores de KPI, série temporal, boxplot por prioridade e correlações (modelo apresentado na Figura do Dashboard);
- Atualização automática a partir do banco de dados do sistema.

### 6.5 Classificação automática de chamados

- Classificar categoria e prioridade automaticamente pelo texto do chamado (processamento de linguagem natural / aprendizado de máquina);
- Prever o risco de reabertura e de tempo elevado no momento da abertura, usando categoria, canal e prioridade como variáveis de entrada;
- Encaminhar automaticamente chamados de Pagamento/Sistema de prioridade Alta à equipe especializada.

### 6.6 Indicadores de SLA

- SLA sugerido (com base nos dados): Baixa ≤ 60 min, Média ≤ 120 min, Alta ≤ 240 min;
- % de chamados atendidos dentro do SLA por prioridade (meta ≥ 90%);
- Tempo restante de SLA visível na tela do analista;
- Relatório mensal de violações de SLA com análise de causa.

## 7. Dashboard-resumo

O painel abaixo reúne os principais indicadores e gráficos da análise, servindo como protótipo do dashboard gerencial proposto.

**Figura 13 – Dashboard-resumo do sistema de chamados**

![Dashboard-resumo do sistema de chamados](../graficos/00_dashboard.png)

*Fonte: Elaborado pelo autor (2026).*

## Referências

- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 9. ed. São Paulo: Saraiva, 2017.
- MONTGOMERY, D. C.; RUNGER, G. C. Estatística aplicada e probabilidade para engenheiros. 6. ed. Rio de Janeiro: LTC, 2016.
- Documentação oficial: pandas, numpy, scipy e matplotlib (Python).
