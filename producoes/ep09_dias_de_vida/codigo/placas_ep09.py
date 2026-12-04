#!/usr/bin/env python3
"""EP09 — PLACAS (cenários no Blender).
Novos (kit `cenografia/componentes/casa_ep09.py`):
- BAN_a / BAN_b / BAN_c: o banheiro com o espelho (por cima do ombro para o espelho; do ponto do espelho; de lado, a porta).
- QUA_a / QUA_b: o quarto do Lucas (a cama de lado; a beira da cama).
- JAN_a / JAN_b / JAN_c: a sala de jantar da família (mesa inteira; o lugar do Lucas; diagonal para o abraço).
- BANCO_a / BANCO_b: a rua aprovada da E6 com um banco de praça na calçada (lote depois do sobrado): o senhor sentado.
Reaproveitados do EP08 (mesmas receitas, já em cache): C1_geral, C2_sofa, C4_ombro (sala), GAB_a/GAB_b (empresa), RUA, CASA_a, CORRE.
Uso: placas_ep09.py [--previa] [--so=BAN_a,QUA_a]"""
import copy, sys, time
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "producoes/ep08_clone/codigo"))
for sub in ("producoes/ep02_presente_videogame/codigo", "producoes/ep04_presidente_economico/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402
import placas_ep08 as P8                                                   # noqa: E402

REC = RAIZ / "cenografia" / "receitas"
BANCO = (-5.5, 13.3, 0.15)     # banco de praça na calçada da quadra da esquerda (de frente para a rua)
CAMS = {
    "BAN_a": ("ep09_banheiro", {"pos": [0.42, -0.35, 1.62], "alvo": [0.0, 1.4, 1.45], "lente_mm": 24}),
    "BAN_b": ("ep09_banheiro", {"pos": [0.05, 1.3, 1.6], "alvo": [0.0, -1.4, 1.35], "lente_mm": 22}),
    "BAN_c": ("ep09_banheiro", {"pos": [1.0, 0.1, 1.45], "alvo": [-1.1, 0.0, 1.2], "lente_mm": 18}),
    "QUA_a": ("ep09_quarto", {"pos": [-1.3, 0.75, 1.25], "alvo": [1.0, 0.85, 0.7], "lente_mm": 22}),
    "QUA_b": ("ep09_quarto", {"pos": [-0.7, -1.0, 1.25], "alvo": [0.9, 1.0, 0.75], "lente_mm": 22}),
    "JAN_a": ("ep09_jantar", {"pos": [0.0, -1.45, 1.5], "alvo": [0.0, 0.9, 1.0], "lente_mm": 20}),
    "JAN_b": ("ep09_jantar", {"pos": [0.75, -0.55, 1.3], "alvo": [-0.6, 1.2, 1.05], "lente_mm": 26}),
    "JAN_c": ("ep09_jantar", {"pos": [1.9, -1.7, 1.5], "alvo": [-0.6, 0.2, 1.0], "lente_mm": 20}),
    "BANCO_a": (None, {"pos": [-1.5, 12.4, 1.25], "alvo": [-6.2, 13.4, 1.0], "lente_mm": 24}),
    "BANCO_b": (None, {"pos": [-3.0, 11.0, 1.3], "alvo": [-5.8, 13.6, 0.95], "lente_mm": 26}),
}
REUSO = ("C1_geral", "C2_sofa", "C4_ombro", "GAB_a", "GAB_b", "RUA", "CASA_a", "CORRE")


def _rua_banco():
    r = R.carregar(REC / "e6_rua.json")
    livre = [-6.9, 12.0, -4.9, 14.6]
    for c in r["componentes"]:
        if c["tipo"] in ("ambientacao", "mesas_bar", "arborizacao"):
            c["params"].setdefault("livres", []).append(livre)
        if c["tipo"] == "estacionamento" and c["params"].get("nome") == "est_e1":
            c["params"]["evitar"].append([11.0, 15.0])
    r["componentes"].append({"tipo": "mobiliario", "camada": "meio", "params": {"tipo": "banco", "nome": "banco_ep09", "x": BANCO[0], "y": BANCO[1], "z": BANCO[2], "rot_graus": 180}})
    r["nome"] = "ep09_rua_banco"
    return r


def specs(previa=False):
    S = {}
    s8 = P8.specs()
    for nome in REUSO:
        S[nome] = dict(receita=copy.deepcopy(s8[nome]["receita"]))
    base = {n: R.carregar(REC / f"{n}.json") for n in ("ep09_banheiro", "ep09_quarto", "ep09_jantar")}
    rb = _rua_banco()
    for nome, (rec, cam) in CAMS.items():
        r = copy.deepcopy(base[rec] if rec else rb); r["camera"] = copy.deepcopy(cam); r["nome"] = f"ep09_{nome.lower()}"
        S[nome] = dict(receita=r)
    if previa:
        for sp in S.values():
            r = sp["receita"]
            r["saida"].update(largura=270, altura=480, amostras=8, amostras_por_camada={k: 2 for k in r["saida"].get("amostras_por_camada", {"ceu": 1})})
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
        qa = m.get("qa_cena", {})
        print(nome, k[:12], "cache" if hit else f"{time.time() - t:.0f} s", "flutuando:", qa.get("nada_flutuando", {}).get("flutuando"),
              "textos:", qa.get("textos"), C.pasta(k), flush=True)
