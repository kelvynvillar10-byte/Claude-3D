#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro…", EP3 — PLACAS (cenários 3D no Blender).

Continuidade: o MESMO bairro dos EPs 1 e 2 (`placas_ms01.rua`, mesma semente e mesmos lotes). Todas as placas do EP2
(CEN_*, DES_*, QUA_cama, …) são as mesmas receitas → já estão no cache. Novas (planejamento aprovado em 12/12/2026):
- VAZ_*: o MESMO centro do bairro, INTEIRO e VAZIO (a visão "diferente"): sem carros estacionados, sem trânsito, sem
  ninguém; luz de meio-dia que o compositor deixa leitosa (quase sem sol, céu forte) e a grade da hora "vazio" deixa
  branca e parada. VAZ_rua tem a MESMA câmera do DES_rua: a fusão "os prédios voltaram ao normal" é no mesmo quadro.
Uso: placas_ms03.py [--previa] [--so=A,B] [--lista]"""
import copy, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
for sub in ("producoes/ms_futuro_ep02/codigo", "producoes/ms_futuro_ep01/codigo", "producoes/ep02_presente_videogame/codigo",
            "producoes/ep04_presidente_economico/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402
import placas_ms01 as P1                                                    # noqa: E402
import placas_ms02 as P2                                                    # noqa: E402


def vazio():
    """O centro inteiro e vazio da visão: mesmo bairro, sem veículos (estacionados ou em trânsito) e sem gente."""
    r = P1.rua("meio_dia"); r["nome"] = "ms03_centro_vazio"
    r["componentes"] = [c for c in r["componentes"] if c["tipo"] not in ("estacionamento", "veiculo")]
    for c in r["componentes"]:
        if c["tipo"] == "fachada_quadra":
            for l in c["params"].get("lotes", []) or []:
                l["acesas"] = 0.0
    return r


DES_RUA = P2.CAMS["DES_rua"][1]
CAMS = {   # nome: câmera (todas na receita "vazio")
    "VAZ_rua":   copy.deepcopy(DES_RUA),                                                   # a MESMA câmera do DES_rua (fusão)
    "VAZ_lado":  {"pos": [-4.6, 17.2, 1.3], "alvo": [3.0, 19.6, 1.15], "lente_mm": 24},     # de lado: a figura atravessa de perfil
    "VAZ_ots":   {"pos": [0.95, 15.9, 1.55], "alvo": [-0.1, 21.5, 1.35], "lente_mm": 30},   # por cima do ombro do jovem: o velho à frente
    "VAZ_rev":   {"pos": [-0.55, 23.3, 1.5], "alvo": [0.25, 17.0, 1.3], "lente_mm": 30},    # o contraplano: o jovem, a rua atrás dele
    "VAZ_medio": {"pos": [-3.6, 19.2, 1.25], "alvo": [0.0, 19.4, 1.1], "lente_mm": 28},     # os dois de perfil, frente a frente
}
_BASE = {}


def specs(previa=False):
    S = P2.specs(previa=False)
    if "vazio" not in _BASE:
        _BASE["vazio"] = vazio()
    for nome, cam in CAMS.items():
        r = copy.deepcopy(_BASE["vazio"]); r["camera"] = copy.deepcopy(cam); r["nome"] = f"ms03_{nome.lower()}"
        S[nome] = dict(receita=r)
    if previa:
        for sp in S.values():
            r = sp["receita"] = copy.deepcopy(sp["receita"])
            r["saida"].update(largura=270, altura=480 if r["saida"]["altura"] > r["saida"]["largura"] else 270, amostras=8,
                              amostras_por_camada={k: 2 for k in r["saida"].get("amostras_por_camada", {"ceu": 1})})
    return S


def pasta(nome, S):
    return C.pasta(R.chave(S[nome]["receita"]))


NOVAS = list(CAMS)

if __name__ == "__main__":
    previa = "--previa" in sys.argv
    so = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--so=")), None)
    S = specs(previa)
    if "--lista" in sys.argv:
        for nome in S:
            print(nome, C.valido(R.chave(S[nome]["receita"])))
        sys.exit()
    for nome, sp in S.items():
        if so and not any(nome == s or (s.endswith("*") and nome.startswith(s[:-1])) for s in so):
            continue
        t = time.time(); k, m, hit = CO.construir(sp["receita"])
        qa = m.get("qa_cena", {})
        print(nome, k[:12], "cache" if hit else f"{time.time() - t:.0f} s", "flutuando:", len(qa.get("nada_flutuando", {}).get("flutuando") or []),
              "textos:", qa.get("textos"), C.pasta(k), flush=True)
