"""
main.py – Programa principal
============================
Análise do Sistema de Chamados de Suporte (Atividade Integradora II).

Uso (a partir da raiz do repositório):

    python src/main.py                      # análise + gráficos + relatórios
    python src/main.py --sem-relatorio      # só análise no terminal + gráficos
    python src/main.py --limite-tempo 180   # muda o limite de "tempo elevado"
    python src/main.py --autor "Seu Nome"   # nome que aparece na capa
    python src/main.py --dados outro.csv    # usa outra base (mesmas colunas)
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys

import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)

from analise import carregar_dados, executar_analise  # noqa: E402
from graficos import gerar_todos  # noqa: E402
from relatorio import gerar_relatorios  # noqa: E402

pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 20)


def titulo(txt: str):
    print("\n" + "=" * 78)
    print(f" {txt}")
    print("=" * 78)


def imprimir_resultados(r: dict):
    titulo("Q1 – Tipos de variáveis")
    print(r["q1"].to_string(index=False))

    titulo("Q2 – Chamados por categoria")
    print(r["q2"])

    titulo("Q3 – Chamados por prioridade")
    print(r["q3"])

    titulo("Q4 – Medidas do tempo de atendimento (min)")
    for k, v in r["q4"].items():
        print(f"  {k:<30} {v:>10.2f}" if isinstance(v, float) else f"  {k:<30} {v!s:>10}")
    print("\nPor prioridade:\n", r["q4_prioridade"], sep="")
    print("\nPor categoria:\n", r["q4_categoria"], sep="")

    titulo("Q5 – Distribuição do tempo")
    q5 = r["q5"]
    print(f"  Classes (Sturges): {q5['classes_sturges']}")
    print(f"  Assimetria: {q5['assimetria']:.3f} -> {q5['forma']}")
    print(f"  Shapiro-Wilk: W = {q5['shapiro_W']:.4f}, p = {q5['shapiro_p']:.4f} "
          f"-> {'compatível com normal' if q5['normal_5pct'] else 'não normal'} (5%)")

    titulo("Q6 – Série temporal (semanal)")
    print(r["q6_semanal"].rename(index=lambda s: s.replace("\n", " ")))

    titulo("Q9/Q10 – Regressões lineares")
    for nome, chave in [("Interações -> Tempo", "reg_interacoes_tempo"),
                        ("Reaberturas -> Satisfação", "reg_reaberturas_satisf")]:
        g = r[chave]
        print(f"  {nome:<27} y = {g['inclinacao']:.3f}x + {g['intercepto']:.3f} | "
              f"r = {g['r']:.3f} | R² = {g['r2']:.3f} | p = {g['p']:.2e}")

    titulo("Q11 – Correlações")
    print(r["q11"]["pearson"].round(3))
    print()
    print(r["q11"]["pares"].to_string(index=False))

    titulo(f"Q12 – Proporções (limite = {r['limite_tempo']:g} min)")
    print(r["q12"].to_string(index=False))
    print("\nReabertos x não reabertos:\n", r["reabertos"], sep="")

    titulo("Testes de hipóteses")
    print(r["testes"].to_string(index=False))

    titulo("Q13 – Amostragem")
    print(r["q13"]["comparacao"])
    print(f"\n  Teste t (média AAS = média populacional?): p = {r['q13']['t_p']:.4f}")

    titulo("Q14 – Valores atípicos")
    print(r["q14"]["geral"].to_string(index=False))
    print()
    print(r["q14"]["por_prioridade"].to_string(index=False))


def main():
    ap = argparse.ArgumentParser(description="Análise do sistema de chamados de suporte")
    ap.add_argument("--dados", default=os.path.join(RAIZ, "dados", "chamados.csv"),
                    help="caminho do CSV de chamados")
    ap.add_argument("--saida", default=os.path.join(RAIZ, "saida"),
                    help="pasta onde serão salvos gráficos e relatórios")
    ap.add_argument("--limite-tempo", type=float, default=120,
                    help="limite (min) para considerar tempo elevado – padrão 120")
    ap.add_argument("--amostra", type=int, default=6, help="tamanho da amostra (Q13)")
    ap.add_argument("--semente", type=int, default=42, help="semente aleatória da amostra")
    ap.add_argument("--autor", default="[Nome do(a) aluno(a)]", help="nome do autor na capa")
    ap.add_argument("--sem-relatorio", action="store_true", help="não gera os relatórios")
    ap.add_argument("--pdf", action="store_true",
                    help="também converte o relatório para PDF (requer LibreOffice)")
    ap.add_argument("--silencioso", action="store_true", help="não imprime resultados")
    args = ap.parse_args()

    df = carregar_dados(args.dados)
    r = executar_analise(df, args.limite_tempo, args.amostra, args.semente)
    if not args.silencioso:
        imprimir_resultados(r)

    pasta_graf = os.path.join(args.saida, "graficos")
    figs = gerar_todos(r, pasta_graf)
    titulo("Arquivos gerados")
    print(f"  {len(figs)} gráficos em: {os.path.relpath(pasta_graf, RAIZ)}/")

    if not args.sem_relatorio:
        arqs = gerar_relatorios(r, figs, os.path.join(args.saida, "relatorio"), args.autor)
        for nome, caminho in arqs.items():
            print(f"  {nome:<14} {os.path.relpath(caminho, RAIZ)}")
        if args.pdf:
            soffice = shutil.which("soffice") or shutil.which("libreoffice")
            if soffice:
                subprocess.run([soffice, "--headless", "--convert-to", "pdf",
                                arqs["docx_completo"], "--outdir",
                                os.path.dirname(arqs["docx_completo"])],
                               check=False, capture_output=True)
                print(f"  {'pdf':<14} {os.path.relpath(arqs['docx_completo'][:-5] + '.pdf', RAIZ)}")
            else:
                print("  PDF não gerado: LibreOffice não encontrado "
                      "(abra o .docx no Word e use 'Salvar como PDF').")


if __name__ == "__main__":
    main()
