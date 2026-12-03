# Atividade Integradora II – Análise de um Sistema de Chamados de Suporte

Programa em Python que responde às 16 questões da atividade (enunciado em
[`docs/Avaliacao_Integradora_II.docx`](docs/Avaliacao_Integradora_II.docx)),
gera **13 gráficos separados** (com título, subtítulo, legenda e fonte) e
**relatórios analíticos** automáticos.

**Pergunta da gestão:** *quais características dos chamados estão relacionadas ao aumento
do tempo de atendimento e à redução da satisfação dos usuários?*

## Como executar

```bash
pip install -r requirements.txt
```

```bash
python src/main.py --autor "Seu Nome" --pdf
```

Opções:

| Opção | O que faz | Padrão |
|---|---|---|
| `--autor "Nome"` | nome na capa do relatório | `[Nome do(a) aluno(a)]` |
| `--limite-tempo 120` | limite (min) de "tempo elevado" da Q12 e linha de SLA | 120 |
| `--amostra 6` / `--semente 42` | tamanho e semente da amostra da Q13 | 6 / 42 |
| `--dados arquivo.csv` | usa outra base com as mesmas colunas | `dados/chamados.csv` |
| `--sem-relatorio` | gera só os resultados no terminal e os gráficos | – |
| `--pdf` | converte o relatório para PDF (requer LibreOffice) | – |

No **Google Colab**: envie a pasta do projeto, rode `!pip install python-docx` e depois `!python src/main.py`.

## Estrutura

```
dados/chamados.csv            base de dados (15 chamados + data de abertura)
docs/                         enunciado original da atividade
src/analise.py                cálculos estatísticos (Q1–Q5, Q6, Q11–Q14, testes de hipóteses)
src/graficos.py               gráficos (matplotlib), um PNG por gráfico + dashboard
src/relatorio.py              geração do relatório (DOCX completo, DOCX modelo e Markdown)
src/main.py                   programa principal (linha de comando)
saida/graficos/               gráficos gerados (00_dashboard.png … 12_*.png)
saida/relatorio/              relatórios gerados
saida/resultados_terminal.txt todos os resultados numéricos em texto
```

## Relatórios gerados

| Arquivo | Conteúdo |
|---|---|
| `Relatorio_Analitico_Chamados.docx` / `.pdf` | relatório completo, com gráficos, tabelas numeradas e "Fonte: Elaborado pelo autor" |
| `Relatorio_Modelo_Espacos_Graficos.docx` | mesmo texto, com **quadros reservados** para o autor inserir cada figura (título e nome do arquivo sugerido em cada quadro) |
| `Relatorio_Analitico_Chamados.md` | versão para leitura direta no GitHub |

## Mapa questão → resultado

| Questão | Onde está |
|---|---|
| 1 Variáveis | Tabela 2 |
| 2 Categoria | Tabela 3, `01_chamados_por_categoria.png` |
| 3 Prioridade | Tabela 4, `02_proporcao_por_prioridade.png` |
| 4 Medidas | Tabelas 6–8 |
| 5 Distribuição | seção 3.5 (assimetria, curtose, Shapiro-Wilk) |
| 6 Linhas | `03_…diaria`, `04_…semanal`, `05_…tempo_por_chamado` |
| 7 Histograma | `06_histograma_tempo.png` |
| 8 Boxplot | `07_boxplot_tempo_prioridade.png` |
| 9 / 10 Dispersão | `08_…`, `09_…` (com reta de regressão, r e R²) |
| 11 Correlação | Tabelas 10–11, `10_matriz_correlacao.png` |
| 12 Proporções | Tabela 12 (com IC 95% de Wilson), `12_reabertos_vs_nao_reabertos.png` |
| 13 Amostragem | seção 3.13 (aleatória simples × estratificada) |
| 14 Outliers | Tabelas 15–16 (IQR e Z-score) |
| 15 Relatório | pasta `saida/relatorio/` |
| 16 Melhorias | seção 6 do relatório |

## Premissas adotadas

1. **Data de abertura (Q6):** a planilha original não tem datas. Foram incluídas datas
   **ilustrativas** (dias úteis de 03/11 a 20/11/2026, em ordem de chamado). Substitua
   pelas datas reais em `dados/chamados.csv` e rode novamente.
2. **Tempo elevado (Q12):** 120 min (2 h), ajustável por `--limite-tempo`.
3. **Satisfação** (escala 1–5) é ordinal; foi tratada como quantitativa e
   também analisada com correlação de Spearman.
