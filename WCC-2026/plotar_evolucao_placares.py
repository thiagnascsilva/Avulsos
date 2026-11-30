"""
Gráfico da evolução dos placares finais mais prováveis do Mundial 2026.

Lê evolucao_placares.csv (uma linha por partida jogada, com os 3 placares
mais prováveis e o resto somado em "outros", preenchida à mão depois de cada
simulação) e salva evolucao_placares.png ao lado do script.

Cada linha do gráfico é uma barra de 100%. Cada placar mantém a mesma cor em
todas as linhas, na ordem em que aparece pela primeira vez no CSV.

Uso:
    python plotar_evolucao_placares.py

Requer matplotlib (pip install matplotlib).
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import MultipleLocator, PercentFormatter

PASTA = Path(__file__).parent
ARQUIVO_CSV = PASTA / "evolucao_placares.csv"
ARQUIVO_PNG = PASTA / "evolucao_placares.png"

N_PLACARES = 3

# (cor da barra, cor do texto dentro dela), na ordem de atribuição
CORES_PLACARES = [
    ("#257de0", "#ffffff"),
    ("#f47230", "#ffffff"),
    ("#00b894", "#ffffff"),
    ("#f2a600", "#0b0b0b"),
    ("#ee7fac", "#ffffff"),
    ("#008a17", "#ffffff"),
    ("#6a4ce2", "#ffffff"),
    ("#ec4647", "#ffffff"),
]
COR_OUTROS = ("#d9d9d9", "#191919")

COR_SUPERFICIE = "#ffffff"
COR_TEXTO = "#191919"
COR_TEXTO_SECUNDARIO = "#666666"
COR_GRADE = "#e6e6e6"

LARGURA_MINIMA_ROTULO = 9.0   # p.p.; segmentos mais estreitos ficam sem texto


# ---------------------------------------------------------------- dados

def carregar_evolucao() -> list[dict]:
    """Uma entrada por linha: partidas jogadas, [(placar, %)] e outros."""
    linhas = []
    with ARQUIVO_CSV.open(encoding="utf-8") as arquivo:
        for linha in csv.DictReader(arquivo):
            placares = [
                (linha[f"placar_{i}"], float(linha[f"prob_{i}"]))
                for i in range(1, N_PLACARES + 1)
            ]
            linhas.append({
                "partidas": int(linha["partidas_jogadas"]),
                "placares": placares,
                "outros": float(linha["outros"]),
            })
    return linhas


def atribuir_cores(linhas: list[dict]) -> dict[str, tuple[str, str]]:
    """Cor fixa por placar, na ordem da primeira aparição no CSV."""
    cores: dict[str, tuple[str, str]] = {}
    for linha in linhas:
        for placar, _ in linha["placares"]:
            if placar not in cores:
                if len(cores) == len(CORES_PLACARES):
                    raise SystemExit(
                        f"Mais de {len(CORES_PLACARES)} placares diferentes "
                        "no CSV: acrescente cores em CORES_PLACARES."
                    )
                cores[placar] = CORES_PLACARES[len(cores)]
    return cores


# ---------------------------------------------------------------- gráfico

def plotar(linhas: list[dict]) -> None:
    cores = atribuir_cores(linhas)
    altura = 1.9 + 0.5 * len(linhas)

    fig, eixo = plt.subplots(figsize=(10, altura), dpi=150)
    fig.patch.set_facecolor(COR_SUPERFICIE)
    eixo.set_facecolor(COR_SUPERFICIE)

    for linha in linhas:
        y = linha["partidas"]
        inicio = 0.0
        segmentos = [(placar, valor, cores[placar])
                     for placar, valor in linha["placares"]]
        segmentos.append(("Outros", linha["outros"], COR_OUTROS))
        for nome, valor, (cor, cor_texto) in segmentos:
            # borda na cor da superfície = espaço entre os segmentos
            eixo.barh(y, valor, left=inicio, height=0.7, color=cor,
                      edgecolor=COR_SUPERFICIE, linewidth=1.5, zorder=3)
            if valor >= LARGURA_MINIMA_ROTULO:
                eixo.text(inicio + 0.8, y, f"{nome}  {valor:.1f}%",
                          va="center", ha="left", fontsize=8.5,
                          color=cor_texto, zorder=4)
            inicio += valor

    eixo.set_xlim(0, 100)
    eixo.set_ylim(len(linhas) - 0.5, -0.5)   # partida 0 no topo
    eixo.set_yticks([linha["partidas"] for linha in linhas])
    eixo.xaxis.set_major_locator(MultipleLocator(20))
    eixo.xaxis.set_major_formatter(PercentFormatter(decimals=0))
    eixo.set_ylabel("Partidas jogadas", color=COR_TEXTO_SECUNDARIO)
    eixo.set_xlabel("Probabilidade do placar final (Sindarov x Gukesh)",
                    color=COR_TEXTO_SECUNDARIO)

    eixo.grid(axis="x", color=COR_GRADE, linewidth=0.8)
    eixo.set_axisbelow(True)
    for lado in ("top", "right", "left", "bottom"):
        eixo.spines[lado].set_visible(False)
    eixo.tick_params(colors=COR_TEXTO_SECUNDARIO, length=0)

    eixo.set_title("Mundial 2026: placares finais mais prováveis "
                   "após cada partida",
                   loc="left", fontsize=13, color=COR_TEXTO, pad=28)
    legenda = [Patch(color=cor, label=placar)
               for placar, (cor, _) in cores.items()]
    legenda.append(Patch(color=COR_OUTROS[0], label="Outros"))
    eixo.legend(handles=legenda, loc="lower left", bbox_to_anchor=(0, 1.0),
                ncol=len(legenda), frameon=False, fontsize=10,
                labelcolor=COR_TEXTO, borderaxespad=0.2, handlelength=1.2)

    fig.tight_layout()
    fig.savefig(ARQUIVO_PNG, facecolor=COR_SUPERFICIE)
    plt.close(fig)


# ---------------------------------------------------------------- main

def main() -> None:
    plotar(carregar_evolucao())
    print(f"Gráfico salvo em {ARQUIVO_PNG.name}")


if __name__ == "__main__":
    main()
