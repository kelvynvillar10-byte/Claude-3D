#!/usr/bin/env python3
"""EP08 — PLACAS (cenários no Blender), reaproveitando cenários já aprovados:
- SALA: a sala do EP02 (sofá, TV, mesa de centro, porta, relógio), as 7 câmeras do EP02.
- GAB_a / GAB_b: o gabinete do EP04, que aqui é a sala do chefe na empresa.
- RUA: a rua aprovada da E6 com a câmera do EP04 (o José correndo até a empresa).
- CASA_a / CASA_b: a mesma rua da E6, com um SOBRADO fixo (lote de y 4 a 12 na quadra da esquerda): muro, portão,
  porta e janela no 2º andar. É a casa do José (malas na calçada, esposa no portão, clone na janela).
Uso: placas_ep08.py [--previa] [--so=CASA_a,SALA]"""
import copy, sys, time
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
for sub in ("producoes/ep02_presente_videogame/codigo", "producoes/ep04_presidente_economico/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402
import placas_ep02 as P2, placas_ep04 as P4                                 # noqa: E402

REC = RAIZ / "cenografia" / "receitas"
CASA_Y = (4.0, 12.0)          # lote do sobrado (mundo, y)
CASA_X = -6.85                # plano do muro (fachada da quadra)
CASA_RECUO = 2.6              # a casa fica 2,6 m atrás do muro
CAMS_CASA = {
    "CASA_a": {"pos": [-0.9, 7.8, 1.5], "alvo": [-9.0, 8.0, 2.7], "lente_mm": 20},         # de frente, da rua: calçada, muro, portão, varanda
    "CASA_b": {"pos": [-4.9, 7.3, 1.0], "alvo": [-9.0, 9.4, 4.3], "lente_mm": 22},         # da calçada, de baixo: a varanda do 2º andar
    "CORRE": {"pos": [-1.0, 17.6, 1.4], "alvo": [-7.5, 17.9, 2.0], "lente_mm": 20},          # outra parte da calçada: o José correndo de perfil
}


def _rua_casa():
    r = R.carregar(REC / "e6_rua.json")
    for c in r["componentes"]:
        if c["tipo"] == "fachada_quadra" and c["params"].get("nome") == "qe1":
            y0, y1 = c["params"]["y0"], c["params"]["y1"]
            c["params"]["lotes"] = [{"estilo": "residencial", "largura": CASA_Y[0] - y0},
                                    {"estilo": "sobrado", "largura": CASA_Y[1] - CASA_Y[0], "recuo": CASA_RECUO},
                                    {"estilo": "residencial", "largura": y1 - CASA_Y[1]}]
    r["nome"] = "ep08_rua_casa"
    return r


def specs(previa=False):
    S = {}
    s2 = P2.specs()
    for nome in ("C1_geral", "C2_sofa", "C3_lado", "C4_ombro", "C5_porta", "C6_mesa", "C7_tv"):
        S[nome] = dict(receita=copy.deepcopy(s2[nome]["receita"]))
    r4 = P4.receitas()
    for nome in ("GAB_a", "GAB_b", "RUA"):
        S[nome] = dict(receita=copy.deepcopy(r4[nome]))
    base = _rua_casa()
    for nome, cam in CAMS_CASA.items():
        r = copy.deepcopy(base); r["camera"] = cam; r["nome"] = f"ep08_{nome.lower()}"; S[nome] = dict(receita=r)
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
