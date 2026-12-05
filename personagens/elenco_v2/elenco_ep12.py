#!/usr/bin/env python3
"""EP12 (muro, Parte 2): MORADORES da multidão (PROPOSTA, 05/12/2026).

A narração pede "centenas de moradores". Como na referência v22 (multidões de 30–60 pessoas do MESMO modelo com roupas e
cabelos diferentes), a multidão sai de poucos corpos já existentes do elenco v2.1 (José, esposa, mãe, pai, Lucas, senhor)
com PALETAS NOVAS de roupa, pele e cabelo. Nenhum rig aprovado é alterado: cada morador é uma cópia da especificação com
outra paleta, registrada com o nome "morador_N".

Uso:
    import elenco_ep12 as E12
    MORADORES = E12.moradores()        # lista de personagens prontos
"""
import copy, random, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import elenco as EL           # noqa: E402
import elenco_ep08 as E8      # noqa: E402
import elenco_ep09 as E9      # noqa: E402
import elenco_ep10 as E10     # noqa: E402  (registra dudu e sebastiao)
RA = EL.RA

BASES = ["jose_casa", "esposa", "mae", "pai", "lucas", "senhor", "esposa", "jose_casa", "pai", "mae", "lucas", "jose_casa"]
ROUPAS = [("#c8463a", "#9e3329", "#7a2620"), ("#e3a12f", "#b97f1f", "#8f6116"), ("#3f7fbf", "#2f6296", "#244c75"),
          ("#7a4fa0", "#5e3b7d", "#47295f"), ("#4f9a5a", "#3b7745", "#2c5a34"), ("#e8e2d6", "#c9c2b4", "#a8a193"),
          ("#d9688a", "#b44f6e", "#8c3b55"), ("#2e3440", "#20252e", "#161a20"), ("#f2c94c", "#d2a92f", "#a8851f"),
          ("#5fa8a0", "#47857e", "#356660"), ("#a0522d", "#7f3f21", "#5f2f18"), ("#8aa1b1", "#6c8293", "#526473")]
CALCAS = [("#41608f", "#2e486f", "#5a78a8"), ("#3a3f4a", "#2a2e37", "#3a3f4a"), ("#8d7b62", "#6e5f4b", "#8d7b62"),
          ("#5a4a3c", "#43372c", "#5a4a3c"), ("#24324d", "#18223a", "#33466a")]
PELES = [("#f0b07a", "#d79361"), ("#dc9f78", "#bf825c"), ("#b9784f", "#985b38"), ("#8a5536", "#6c3f25"), ("#f3c39b", "#d9a37a"),
         ("#a86a44", "#87502f")]
CABELOS = [("#1a1210", "#0e0907", "#3a2a24"), ("#3a2c27", "#261c19", "#5e4c45"), ("#6b4a2e", "#4f361f", "#8c6a4a"),
           ("#a9a6a2", "#85827e", "#d4d2ce"), ("#2b1a12", "#1a0f0a", "#4a3226")]
_CACHE = {}


def _registrar(n=12, semente=1212):
    rng = random.Random(semente); nomes = []
    for i in range(n):
        base = BASES[i % len(BASES)]; e = copy.deepcopy(RA.ESPECS[base])
        r = ROUPAS[i % len(ROUPAS)]; c = CALCAS[rng.randrange(len(CALCAS))]; p = PELES[rng.randrange(len(PELES))]
        cb = CABELOS[rng.randrange(len(CABELOS))] if e.get("cabelo") not in ("calvo",) else CABELOS[3]
        pal = dict(e["paleta"]); pal.update(camisa=r[0], camisa_s=r[1], gola=r[2], jeans=c[0], jeans_s=c[1], barra=c[2],
                                            pele=p[0], pele_s=p[1], cabelo=cb[0], cabelo_s=cb[1], cabelo_b=cb[2])
        if "barba" in pal:
            pal["barba"] = cb[0]
        e["paleta"] = pal; e["nome"] = f"Morador {i + 1}"; e["versao"] = "EP12 morador (paleta nova sobre o elenco v2.1) — PROPOSTA"
        nome = f"morador_{i + 1}"; RA.ESPECS[nome] = e; EL.NOMES.setdefault(nome, nome); nomes.append(nome)
    return nomes


NOMES = _registrar()


def carregar(nome):
    if nome in _CACHE:
        return _CACHE[nome]
    P = EL.carregar(nome); E9._expressoes(P)
    _CACHE[nome] = P
    return P


def moradores():
    return [carregar(n) for n in NOMES]


if __name__ == "__main__":
    for P in moradores():
        print(P.nome, P.altura_H, P.altura_m)
