#!/usr/bin/env python3
"""EP06 (Parte 2) — PLACAS: reaproveita o centro da cidade do EP05 (CEN_a, CEN_b, CEN_longe, já em cache) e acrescenta
duas câmeras: CEN_ceu (baixa, olhando o céu entre os prédios: o portal) e CEN_alto (de cima, a luta inteira).
Uso: placas_ep06.py [--previa] [--so=CEN_ceu]"""
import copy, sys, time
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(RAIZ / "producoes/ep05_superpoderes/codigo"))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402
import placas_ep05 as P5                                                   # noqa: E402


def receitas():
    base = P5.receitas(); out = {k: base[k] for k in ("CEN_a", "CEN_b", "CEN_longe")}
    for nome, cam in (("CEN_ceu", {"pos": [0.2, 6.0, 0.35], "alvo": [0.6, 40.0, 24.0], "lente_mm": 18}),
                      ("CEN_alto", {"pos": [-2.4, 3.0, 6.5], "alvo": [0.3, 14.0, 0.0], "lente_mm": 22})):
        r = copy.deepcopy(base["CEN_a"]); r["camera"] = cam; r["nome"] = f"ep06_{nome.lower()}"; out[nome] = r
    return out


def specs(previa=False):
    S = {}
    for nome, r in receitas().items():
        r = copy.deepcopy(r)
        if previa:
            r["saida"].update(largura=270, altura=480, amostras=8, amostras_por_camada={k: 2 for k in r["saida"].get("amostras_por_camada", {"ceu": 1})})
        S[nome] = dict(receita=r)
    return S


def pasta(nome, S):
    return C.pasta(R.chave(S[nome]["receita"]))


if __name__ == "__main__":
    previa = "--previa" in sys.argv
    so = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--so=")), None)
    for nome, sp in specs(previa).items():
        if so and nome not in so:
            continue
        t = time.time(); k, m, hit = CO.construir(sp["receita"])
        print(nome, k[:12], "cache" if hit else f"{time.time() - t:.0f} s", "flutuando", flush=True)
