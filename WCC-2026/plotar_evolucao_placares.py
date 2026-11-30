"""
Gráfico da evolução dos placares finais mais prováveis do Mundial 2026.

Lê evolucao_placares.csv (a distribuição de placares finais após cada partida
jogada, colada à mão a partir da saída da simulação) e salva
evolucao_placares.png ao lado do script, no mesmo modelo de
evolucao_probabilidades.png.

As linhas são os N_PLACARES placares mais prováveis na última partida
registrada, acompanhados desde a partida 0; todos os outros somam a linha
"Outros".

Uso:
    python plotar_evolucao_placares.py

Requer matplotlib (pip install matplotlib).
"""

import csv
import math
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, PercentFormatter

from config import PARTIDAS_MATCH
from plotar_evolucao_probabilidades import (COR_GRADE, COR_SUPERFICIE,
                                            COR_TEXTO, COR_TEXTO_SECUNDARIO,
                                            afastar_rotulos)

PASTA = Path(__file__).parent
ARQUIVO_CSV = PASTA / "evolucao_placares.csv"
ARQUIVO_PNG = PASTA / "evolucao_placares.png"

N_PLACARES = 3
OUTROS = "Outros"

# Cores dos placares em destaque, do melhor para o pior placar de Sindarov
CORES_PLACARES = ("#257de0", "#f47230", "#00b894")
COR_OUTROS = "#999999"


# ---------------------------------------------------------------- dados

def carregar_distribuicoes() -> dict[int, dict[str, float]]:
    """{partidas jogadas: {placar: %}}."""
    distribuicoes: dict[int, dict[str, float]] = defaultdict(dict)
    with ARQUIVO_CSV.open(encoding="utf-8") as arquivo:
        for linha in csv.DictReader(arquivo):
            partidas = int(linha["partidas_jogadas"])
            distribuicoes[partidas][linha["placar"]] = float(linha["prob"])
    return dict(sorted(distribuicoes.items()))


def pontos_sindarov(placar: str) -> float:
    """'7½ x 4½' -> 7.5"""
    texto = placar.split(" x ")[0]
    return float(texto.replace("½", ".5") if texto != "½" else 0.5)


def montar_series(
    distribuicoes: dict[int, dict[str, float]],
) -> tuple[list[int], dict[str, list[float]]]:
    """Partidas e a série de cada placar em destaque, mais Outros."""
    ultima = distribuicoes[max(distribuicoes)]
    destaque = sorted(ultima, key=ultima.get, reverse=True)[:N_PLACARES]
    destaque.sort(key=pontos_sindarov, reverse=True)

    partidas = list(distribuicoes)
    series: dict[str, list[float]] = {placar: [] for placar in destaque}
    series[OUTROS] = []
    for distribuicao in distribuicoes.values():
        soma = 0.0
        for placar in destaque:
            valor = distribuicao.get(placar, 0.0)
            series[placar].append(valor)
            soma += valor
        series[OUTROS].append(max(100.0 - soma, 0.0))
    return partidas, series


# ---------------------------------------------------------------- gráfico

def plotar(partidas: list[int], series: dict[str, list[float]]) -> None:
    cores = dict(zip(series, CORES_PLACARES))
    cores[OUTROS] = COR_OUTROS

    fig, eixo = plt.subplots(figsize=(10, 5.5), dpi=150)
    fig.patch.set_facecolor(COR_SUPERFICIE)
    eixo.set_facecolor(COR_SUPERFICIE)

    for nome, valores in series.items():
        eixo.plot(partidas, valores, color=cores[nome], linewidth=2,
                  label=nome, marker="o", markersize=6,
                  markeredgecolor=COR_SUPERFICIE, markeredgewidth=1.5,
                  solid_capstyle="round", zorder=3)

    topo = math.ceil(max(max(v) for v in series.values()) / 10 + 0.5) * 10

    # rótulo direto só no último ponto, afastando os que ficariam colados
    finais = {nome: valores[-1] for nome, valores in series.items()}
    posicoes = afastar_rotulos(finais, distancia_minima=topo * 0.05)
    for nome, valor in finais.items():
        # com o nome, para distinguir placares com chances quase iguais
        eixo.annotate(f"{nome}  {valor:.1f}%", (partidas[-1], valor),
                      xytext=(partidas[-1] + 0.15, posicoes[nome]),
                      textcoords="data", va="center", fontsize=10,
                      color=COR_TEXTO)

    eixo.set_xlim(-0.3, PARTIDAS_MATCH + 0.3)
    eixo.set_ylim(0, topo)
    eixo.xaxis.set_major_locator(MultipleLocator(1))
    eixo.yaxis.set_major_locator(MultipleLocator(10))
    eixo.yaxis.set_major_formatter(PercentFormatter(decimals=0))
    eixo.set_xlabel("Partidas jogadas", color=COR_TEXTO_SECUNDARIO)
    eixo.set_ylabel("Chance do placar final", color=COR_TEXTO_SECUNDARIO)

    eixo.grid(axis="y", color=COR_GRADE, linewidth=0.8)
    eixo.set_axisbelow(True)
    for lado in ("top", "right", "left"):
        eixo.spines[lado].set_visible(False)
    eixo.spines["bottom"].set_color(COR_GRADE)
    eixo.tick_params(colors=COR_TEXTO_SECUNDARIO, length=0)

    eixo.set_title("Mundial 2026: placares finais mais prováveis "
                   "(Sindarov x Gukesh) após cada partida",
                   loc="left", fontsize=13, color=COR_TEXTO, pad=28)
    eixo.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(series),
                frameon=False, fontsize=10, labelcolor=COR_TEXTO,
                borderaxespad=0.2, handlelength=1.5)

    fig.tight_layout()
    fig.savefig(ARQUIVO_PNG, facecolor=COR_SUPERFICIE)
    plt.close(fig)


# ---------------------------------------------------------------- main

def main() -> None:
    plotar(*montar_series(carregar_distribuicoes()))
    print(f"Gráfico salvo em {ARQUIVO_PNG.name}")


if __name__ == "__main__":
    main()
